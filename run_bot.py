#!/usr/bin/env python3
"""
Скрипт для запуска бота Авито
"""
import os
import sys
from dotenv import load_dotenv

def check_environment():
    """Проверка наличия необходимых переменных окружения"""
    load_dotenv()
    
    required_vars = ['TELEGRAM_TOKEN', 'ADMIN_ID', 'CLIENT_ID', 'CLIENT_SECRET', 'ACCOUNT_ID']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Отсутствуют обязательные переменные окружения:")
        for var in missing_vars:
            print(f"  - {var}")
        print("\n👉 Создайте файл .env с необходимыми переменными:")
        print("   cp .env.example .env")
        print("   # Затем отредактируйте .env файл с вашими данными")
        return False
    
    try:
        admin_id = int(os.getenv('ADMIN_ID'))
    except ValueError:
        print("❌ ADMIN_ID должен быть числом")
        return False
    
    return True

def main():
    print("🚀 Запуск бота уведомлений Авито...")
    
    if not check_environment():
        sys.exit(1)
    
    print("✅ Проверка окружения пройдена")
    print("🤖 Запуск бота...")
    
    try:
        # Импортируем и запускаем основной модуль
        import avito_telegram_bot
        # Запуск будет происходить в основном модуле
    except KeyboardInterrupt:
        print("\n👋 Бот остановлен пользователем")
    except Exception as e:
        print(f"❌ Ошибка при запуске бота: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()