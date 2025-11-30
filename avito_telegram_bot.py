import requests
import time
import telebot
import logging
import threading
from datetime import datetime
from telebot import types
from dotenv import load_dotenv
import os
import json
from typing import Dict, List, Optional

# Загрузка переменных окружения
load_dotenv()

# --- Настройки ---
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))
CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
ACCOUNT_ID = os.getenv("ACCOUNT_ID")

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot_errors.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

bot = telebot.TeleBot(TELEGRAM_TOKEN)

# Глобальные переменные
avito_token = None
token_expire_time = 0
errors_log = []
seen_ids = set()
last_message = None
message_count = 0
token_lock = threading.Lock()

# --- Работа с токеном ---
def get_avito_token():
    global avito_token, token_expire_time
    try:
        url = "https://api.avito.ru/token/"
        data = {
            "grant_type": "client_credentials",
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET
        }
        response = requests.post(url, data=data, timeout=10)
        response.raise_for_status()
        result = response.json()
        with token_lock:
            avito_token = result["access_token"]
            token_expire_time = time.time() + result["expires_in"] - 60
        logging.info("Токен Авито успешно обновлён")
        return True
    except Exception as e:
        error_msg = f"Ошибка при получении токена: {str(e)}"
        logging.error(error_msg)
        errors_log.append(f"{datetime.now().strftime('%d.%m.%Y %H:%M:%S')} - {error_msg}")
        if ADMIN_ID:
            try:
                bot.send_message(ADMIN_ID, f"❌ Ошибка при получении токена Авито:\n`{e}`", parse_mode="Markdown")
            except:
                pass  # Не критично, если не удастся отправить в телеграм
        return False

def get_valid_token():
    global avito_token
    with token_lock:
        if avito_token is None or time.time() >= token_expire_time:
            if not get_avito_token():
                return None
    return avito_token

# --- Получение сообщений ---
def get_avito_messages():
    try:
        token = get_valid_token()
        if not token:
            return []
        
        url = f"https://api.avito.ru/messenger/v1/accounts/{ACCOUNT_ID}/messages"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/json"
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        return response.json().get("messages", [])
    except requests.exceptions.RequestException as e:
        error_msg = f"Ошибка при запросе сообщений: {str(e)}"
        logging.error(error_msg)
        errors_log.append(f"{datetime.now().strftime('%d.%m.%Y %H:%M:%S')} - {error_msg}")
        if ADMIN_ID:
            try:
                bot.send_message(ADMIN_ID, f"❌ Ошибка при запросе сообщений с Авито:\n`{e}`", parse_mode="Markdown")
            except:
                pass
        return []
    except Exception as e:
        error_msg = f"Неожиданная ошибка: {str(e)}"
        logging.error(error_msg)
        errors_log.append(f"{datetime.now().strftime('%d.%m.%Y %H:%M:%S')} - {error_msg}")
        if ADMIN_ID:
            try:
                bot.send_message(ADMIN_ID, f"❌ Неожиданная ошибка:\n`{e}`", parse_mode="Markdown")
            except:
                pass
        return []

# --- Получение объявлений ---
def get_avito_items():
    try:
        token = get_valid_token()
        if not token:
            return []
        
        url = f"https://api.avito.ru/core/v1/items"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/json"
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        return response.json().get("items", [])
    except requests.exceptions.RequestException as e:
        error_msg = f"Ошибка при запросе объявлений: {str(e)}"
        logging.error(error_msg)
        errors_log.append(f"{datetime.now().strftime('%d.%m.%Y %H:%M:%S')} - {error_msg}")
        if ADMIN_ID:
            try:
                bot.send_message(ADMIN_ID, f"❌ Ошибка при запросе объявлений с Авито:\n`{e}`", parse_mode="Markdown")
            except:
                pass
        return []
    except Exception as e:
        error_msg = f"Неожиданная ошибка при запросе объявлений: {str(e)}"
        logging.error(error_msg)
        errors_log.append(f"{datetime.now().strftime('%d.%m.%Y %H:%M:%S')} - {error_msg}")
        if ADMIN_ID:
            try:
                bot.send_message(ADMIN_ID, f"❌ Неожиданная ошибка при запросе объявлений:\n`{e}`", parse_mode="Markdown")
            except:
                pass
        return []

def parse_stats():
    items = get_avito_items()
    if not items:
        return 0, 0, 0
    
    active_items = [i for i in items if i.get("status") == "active"]
    active_count = len(active_items)
    active_sum = sum(int(i["price"]["value"]) for i in active_items if "price" in i and i["price"].get("value"))

    sold_items = [i for i in items if i.get("status") == "sold"]
    sold_sum = sum(int(i["price"]["value"]) for i in sold_items if "price" in i and i["price"].get("value"))

    return active_count, active_sum, sold_sum

# --- Уведомления ---
def notify_telegram(user: str, timestamp: str, text: str):
    global last_message, message_count
    last_message = f"{user}\n{timestamp}\n{text}"
    message_count += 1
    
    formatted_message = (
        f"💬 *Новое сообщение с Авито*\n\n"
        f"👤 *От:* {user}\n"
        f"⏰ *Время:* `{timestamp}`\n"
        f"📝 *Текст:* _{text}_"
    )
    
    try:
        bot.send_message(ADMIN_ID, formatted_message, parse_mode="Markdown")
    except Exception as e:
        error_msg = f"Ошибка при отправке уведомления в Telegram: {str(e)}"
        logging.error(error_msg)
        errors_log.append(f"{datetime.now().strftime('%d.%m.%Y %H:%M:%S')} - {error_msg}")

# --- Проверка доступа ---
def check_admin_access(message):
    if message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "❌ У вас нет доступа к этому боту")
        return False
    return True

# --- Админ-панель ---
@bot.message_handler(commands=['start'])
def send_welcome(message):
    if not check_admin_access(message):
        return
    
    welcome_text = (
        "🤖 *Добро пожаловать в бота уведомлений Авито!*\n\n"
        "Доступные команды:\n"
        "/admin - Админ панель\n"
        "/help - Справка"
    )
    bot.reply_to(message, welcome_text, parse_mode="Markdown")

@bot.message_handler(commands=['help'])
def send_help(message):
    if not check_admin_access(message):
        return
    
    help_text = (
        "ℹ️ *Справка по боту уведомлений Авито*\n\n"
        "Бот автоматически получает и уведомляет о новых сообщениях с Авито.\n\n"
        "Доступные функции:\n"
        "• Автоматическое обновление токена Авито\n"
        "• Уведомления о новых сообщениях\n"
        "• Админ-панель с кнопками\n"
        "• Статистика сообщений и объявлений\n"
        "• Логирование ошибок\n\n"
        "Для доступа к админ-панели используйте команду /admin"
    )
    bot.reply_to(message, help_text, parse_mode="Markdown")

@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if not check_admin_access(message):
        return

    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(types.InlineKeyboardButton("📊 Статистика сообщений", callback_data="stats"))
    keyboard.add(types.InlineKeyboardButton("❌ Ошибки", callback_data="errors"))
    keyboard.add(types.InlineKeyboardButton("📩 Последнее сообщение", callback_data="last"))
    keyboard.add(types.InlineKeyboardButton("📈 Объявления", callback_data="ads_stats"))
    keyboard.add(types.InlineKeyboardButton("🔄 Обновить токен", callback_data="refresh_token"))
    
    bot.send_message(message.chat.id, "🔧 *Админ панель*\n\nВыберите действие:", 
                     reply_markup=keyboard, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    if call.from_user.id != ADMIN_ID:
        bot.answer_callback_query(call.id, "❌ Нет доступа")
        return

    try:
        if call.data == "stats":
            stats_text = (
                f"📊 *Статистика сообщений*\n\n"
                f"📈 Всего сообщений: `{message_count}`\n"
                f"📩 Новых: `{len(seen_ids)}`"
            )
            bot.edit_message_text(chat_id=call.message.chat.id, 
                                 message_id=call.message.message_id, 
                                 text=stats_text, 
                                 parse_mode="Markdown")

        elif call.data == "errors":
            if errors_log:
                recent_errors = "\n".join(errors_log[-5:])
                errors_text = f"❌ *Последние ошибки:*\n\n```\n{recent_errors}\n```"
            else:
                errors_text = "✅ Ошибок нет"
            bot.edit_message_text(chat_id=call.message.chat.id, 
                                 message_id=call.message.message_id, 
                                 text=errors_text, 
                                 parse_mode="Markdown")

        elif call.data == "last":
            if last_message:
                last_msg_text = f"📩 *Последнее сообщение:*\n\n```\n{last_message}\n```"
            else:
                last_msg_text = "📭 Сообщений пока нет"
            bot.edit_message_text(chat_id=call.message.chat.id, 
                                 message_id=call.message.message_id, 
                                 text=last_msg_text, 
                                 parse_mode="Markdown")

        elif call.data == "ads_stats":
            active_count, active_sum, sold_sum = parse_stats()
            ads_text = (
                f"📈 *Статистика объявлений*\n\n"
                f"✅ Активных: `{active_count}`\n"
                f"💰 На сумму: `{active_sum:,} ₽`\n"
                f"📦 Продано на сумму: `{sold_sum:,} ₽`"
            )
            bot.edit_message_text(chat_id=call.message.chat.id, 
                                 message_id=call.message.message_id, 
                                 text=ads_text, 
                                 parse_mode="Markdown")

        elif call.data == "refresh_token":
            success = get_avito_token()
            if success:
                bot.answer_callback_query(call.id, "✅ Токен успешно обновлён!")
            else:
                bot.answer_callback_query(call.id, "❌ Ошибка при обновлении токена")
                
    except Exception as e:
        error_msg = f"Ошибка при обработке кнопки: {str(e)}"
        logging.error(error_msg)
        errors_log.append(f"{datetime.now().strftime('%d.%m.%Y %H:%M:%S')} - {error_msg}")
        bot.answer_callback_query(call.id, "❌ Произошла ошибка")

# --- Основной цикл получения сообщений ---
def main():
    global last_message
    logging.info("Запуск основного цикла получения сообщений с Авито")
    
    # Получаем начальный токен
    if not get_avito_token():
        logging.error("Не удалось получить начальный токен, завершение работы")
        return
    
    while True:
        try:
            messages = get_avito_messages()
            if messages:
                for msg in messages:
                    msg_id = msg.get("id")
                    if msg_id and msg_id not in seen_ids:
                        # Извлекаем данные сообщения
                        author = msg.get("author", {})
                        user = author.get("name", "Неизвестный")
                        
                        # Конвертируем время
                        created_str = msg.get("created", "")
                        if created_str:
                            try:
                                # Преобразуем ISO формат в читаемый
                                created_dt = datetime.fromisoformat(created_str.replace('Z', '+00:00'))
                                timestamp = created_dt.strftime("%d.%m.%Y %H:%M")
                            except:
                                timestamp = created_str
                        else:
                            timestamp = datetime.now().strftime("%d.%m.%Y %H:%M")
                        
                        content = msg.get("content", {})
                        text = content.get("text", "Без текста")
                        
                        # Отправляем уведомление
                        notify_telegram(user, timestamp, text)
                        seen_ids.add(msg_id)
                        logging.info(f"Новое сообщение от {user}: {text[:50]}...")
            
            # Пауза между проверками (30 секунд)
            time.sleep(30)
            
        except KeyboardInterrupt:
            logging.info("Получен сигнал остановки")
            break
        except Exception as e:
            error_msg = f"Ошибка в основном цикле: {str(e)}"
            logging.error(error_msg)
            errors_log.append(f"{datetime.now().strftime('%d.%m.%Y %H:%M:%S')} - {error_msg}")
            
            if ADMIN_ID:
                try:
                    bot.send_message(ADMIN_ID, f"❌ Ошибка в основном цикле:\n`{e}`", parse_mode="Markdown")
                except:
                    pass
            
            # Пауза перед повторной попыткой
            time.sleep(60)

if __name__ == "__main__":
    print("Запуск бота уведомлений Авито...")
    
    # Запускаем основной цикл в отдельном потоке
    main_thread = threading.Thread(target=main, daemon=True)
    main_thread.start()
    
    # Запускаем бота
    while True:
        try:
            bot.polling(none_stop=True)
        except Exception as e:
            error_msg = f"Ошибка в polling: {str(e)}"
            logging.error(error_msg)
            errors_log.append(f"{datetime.now().strftime('%d.%m.%Y %H:%M:%S')} - {error_msg}")
            time.sleep(10)  # Пауза перед перезапуском