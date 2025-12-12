#!/usr/bin/env python3
"""
Spotify Account Creator Bot
Автоматический инструмент для массовой регистрации аккаунтов Spotify
"""

import os
import sys
import random
import string
import time
import json
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import pandas as pd
from faker import Faker
import names
import threading
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from proxy_checker import check_proxy
from captcha_solver import CaptchaSolver, integrate_with_spotify

class SpotifyAccountCreator:
    def __init__(self, config_file='config.json'):
        """Инициализация бота с конфигурацией"""
        self.config = self.load_config(config_file)
        self.emails = self.load_emails()
        self.proxies = self.load_proxies()
        
        # Проверяем прокси перед использованием, если указано в конфиге
        if self.config.get('check_proxy_before_use', False) and self.proxies:
            print("Проверка прокси перед использованием...")
            from proxy_checker import filter_working_proxies
            self.proxies = filter_working_proxies(self.proxies, 
                                                check_spotify=self.config.get('filter_dead_proxies', True),
                                                timeout=10)
            print(f"После проверки осталось {len(self.proxies)} рабочих прокси")
        else:
            if not self.proxies:
                print("Прокси не найдены. Работа будет выполняться без прокси.")
        
        self.current_proxy_index = 0
        self.driver = None
        
    def load_config(self, config_file):
        """Загрузка конфигурационных параметров"""
        default_config = {
            "proxy_rotation_interval": 5,
            "headless_mode": False,
            "delay_between_registrations": [30, 60],
            "min_age": 18,
            "max_age": 65
        }
        
        # Определяем путь к файлу конфигурации относительно текущего файла
        current_dir = os.path.dirname(os.path.abspath(__file__))
        filepath = os.path.join(current_dir, config_file)
        
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        elif os.path.exists(config_file):
            # Если файл не найден в директории текущего файла, проверяем текущую директорию
            with open(config_file, 'r', encoding='utf-8') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def load_emails(self, filename='data/emails.txt'):
        """Загрузка email адресов из файла"""
        # Определяем путь к файлу относительно текущего файла
        current_dir = os.path.dirname(os.path.abspath(__file__))
        filepath = os.path.join(current_dir, filename)
        
        emails = []
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                emails = [line.strip() for line in f if line.strip()]
        return emails
    
    def load_proxies(self, filename='data/proxies.txt'):
        """Загрузка прокси из файла"""
        # Определяем путь к файлу относительно текущего файла
        current_dir = os.path.dirname(os.path.abspath(__file__))
        filepath = os.path.join(current_dir, filename)
        
        proxies = []
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        # Поддержка разных форматов прокси: ip:port, user:pass@ip:port и т.д.
                        if '@' in line:
                            # Формат: user:pass@ip:port
                            proxy_parts = line.split('@')
                            auth = proxy_parts[0].split(':')
                            ip_port = proxy_parts[1].split(':')
                            proxies.append({
                                'http': f'http://{auth[0]}:{auth[1]}@{ip_port[0]}:{ip_port[1]}',
                                'https': f'https://{auth[0]}:{auth[1]}@{ip_port[0]}:{ip_port[1]}'
                            })
                        else:
                            # Простой формат: ip:port
                            ip_port = line.split(':')
                            if len(ip_port) == 2:
                                proxies.append({
                                    'http': f'http://{line}',
                                    'https': f'https://{line}'
                                })
        return proxies
    
    def generate_password(self, min_length=12, max_length=18):
        """Генерация случайного пароля"""
        length = random.randint(min_length, max_length)
        characters = string.ascii_letters + string.digits
        password = ''.join(random.choice(characters) for _ in range(length))
        return password
    
    def generate_username(self):
        """Генерация случайного имени пользователя"""
        fake = Faker('en_US')
        username = fake.user_name()
        # Убедимся, что имя пользователя уникальное и соответствует требованиям Spotify
        return username.replace('.', '').replace('_', '') + str(random.randint(1000, 9999))
    
    def get_random_age(self):
        """Генерация случайного возраста в заданном диапазоне"""
        return random.randint(self.config['min_age'], self.config['max_age'])
    
    def setup_driver_with_proxy(self, proxy=None):
        """Настройка веб-драйвера с прокси"""
        chrome_options = Options()
        
        if self.config['headless_mode']:
            chrome_options.add_argument('--headless')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        if proxy:
            # Преобразуем прокси в нужный формат для Selenium
            if isinstance(proxy, dict):
                proxy_str = proxy.get('http', '').replace('http://', '')
            else:
                proxy_str = proxy
            chrome_options.add_argument(f'--proxy-server={proxy_str}')
        
        # Создаем экземпляр драйвера
        driver = webdriver.Chrome(options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        return driver
    
    def solve_captcha(self):
        """Метод для решения капчи"""
        # Используем API ключ из конфига, если он есть
        api_key = self.config.get('captcha_api_key')
        if not api_key or api_key.strip() == "":
            print("API ключ для решения капчи не найден в конфиге")
            return False
        
        try:
            success = integrate_with_spotify(self.driver, api_key)
            return success
        except Exception as e:
            print(f"Ошибка при решении капчи: {str(e)}")
            return False
    
    def register_account(self, email):
        """Регистрация одного аккаунта Spotify"""
        max_attempts = self.config.get('max_registration_attempts', 3)
        attempt = 0
        
        while attempt < max_attempts:
            try:
                attempt += 1
                print(f"Попытка регистрации для {email} (попытка {attempt}/{max_attempts})")
                
                # Выбор прокси (если используется чередование)
                if self.proxies:
                    proxy = self.proxies[self.current_proxy_index % len(self.proxies)]
                    self.current_proxy_index += 1
                    # Преобразуем прокси в нужный формат для Selenium
                    if isinstance(proxy, dict):
                        proxy_str = proxy.get('http', '').replace('http://', '')
                    else:
                        proxy_str = proxy
                    self.driver = self.setup_driver_with_proxy(proxy_str)
                else:
                    self.driver = self.setup_driver_with_proxy()
                
                # Открываем страницу регистрации Spotify
                self.driver.get('https://www.spotify.com/signup/')
                
                # Ждем появления формы регистрации
                wait = WebDriverWait(self.driver, 10)
                
                # Ввод email
                email_field = wait.until(EC.presence_of_element_located((By.ID, 'email')))
                email_field.send_keys(email)
                
                # Повтор email
                confirm_email_field = self.driver.find_element(By.ID, 'confirm')
                confirm_email_field.send_keys(email)
                
                # Генерируем и вводим пароль
                password = self.generate_password()
                password_field = self.driver.find_element(By.ID, 'password')
                password_field.send_keys(password)
                
                # Генерируем и вводим имя пользователя
                username = self.generate_username()
                username_field = self.driver.find_element(By.ID, 'displayname')
                username_field.send_keys(username)
                
                # Ввод случайного возраста
                age = self.get_random_age()
                age_field = self.driver.find_element(By.ID, 'age')
                age_field.send_keys(str(age))
                
                # Случайный выбор пола
                gender_options = ['male', 'female', 'non-binary', 'prefer-not-to-say']
                selected_gender = random.choice(gender_options)
                try:
                    gender_radio = self.driver.find_element(By.CSS_SELECTOR, f'input[value="{selected_gender}"]')
                    gender_radio.click()
                except:
                    pass  # Если пол не требуется, пропускаем
                
                # Прокручиваем страницу вниз для лучшего взаимодействия
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                
                # Проверяем наличие капчи и решаем ее
                # Находим элементы капчи (это пример - нужно адаптировать под реальный сайт)
                captcha_present = False
                try:
                    # Проверяем наличие типичных элементов капчи
                    captcha_frame = self.driver.find_elements(By.CSS_SELECTOR, 'iframe[src*="captcha"], div.g-recaptcha, div.h-captcha')
                    if captcha_frame:
                        captcha_present = True
                        print("Обнаружена капча, пытаемся решить...")
                        
                        # Проверяем, есть ли API ключ для решения капчи
                        api_key = self.config.get('captcha_api_key')
                        if not api_key or api_key.strip() == "":
                            print("API ключ для решения капчи не указан. Работа без решения капчи.")
                            # В тестовом режиме можем просто пропустить капчу или использовать альтернативный подход
                            if self.config.get('test_mode', False):
                                print("Работа в тестовом режиме - пропускаем капчу")
                            else:
                                print("Капча обнаружена, но API ключ не указан. Регистрация может не увенчаться успехом.")
                        else:
                            if not self.solve_captcha():
                                print("Не удалось решить капчу")
                                continue  # Переходим к следующей попытке
                except:
                    pass  # Если нет капчи, продолжаем
                
                # Принятие условий использования
                try:
                    terms_checkbox = self.driver.find_element(By.CSS_SELECTOR, 'input[type="checkbox"][required]')
                    if not terms_checkbox.is_selected():
                        terms_checkbox.click()
                except:
                    pass  # Если чекбокс не найден, продолжаем
                
                # Клик по кнопке регистрации
                signup_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[type="submit"]')))
                signup_button.click()
                
                # Ждем завершения регистрации
                time.sleep(random.uniform(5, 10))
                
                # Проверяем успешность регистрации
                success_indicators = [
                    'dashboard', 'home', 'account', 'welcome',
                    'success', 'confirmation', 'verify'
                ]
                
                current_url = self.driver.current_url
                page_title = self.driver.title.lower()
                
                # Проверяем, не произошла ли ошибка, связанная с прокси
                error_indicators = [
                    'error', 'blocked', 'forbidden', '403', '429', 'unavailable'
                ]
                
                has_error = any(indicator in current_url.lower() or indicator in page_title.lower()
                               for indicator in error_indicators)
                
                if has_error:
                    print(f"Обнаружена ошибка, возможно проблема с прокси для {email}")
                    # Помечаем текущую прокси как potentially bad, если используем прокси
                    if self.proxies and len(self.proxies) > 1:
                        # Удаляем текущую прокси из списка (предполагаем, что это была последняя использованная)
                        current_proxy_idx = (self.current_proxy_index - 1) % len(self.proxies)
                        bad_proxy = self.proxies.pop(current_proxy_idx)
                        print(f"Прокси {bad_proxy} удалена из-за ошибки")
                    
                    if attempt < max_attempts:
                        print(f"Повторная попытка регистрации для {email}")
                        continue
                    else:
                        print(f"Все попытки регистрации для {email} не увенчались успехом")
                        return None
                
                is_success = any(indicator in current_url.lower() or indicator in page_title 
                               for indicator in success_indicators)
                
                if is_success:
                    print(f"Успешная регистрация для {email}")
                    return {
                        'email': email,
                        'username': username,
                        'password': password,
                        'age': age,
                        'gender': selected_gender
                    }
                else:
                    print(f"Ошибка регистрации для {email}")
                    if attempt < max_attempts:
                        continue
                    else:
                        return None
                        
            except Exception as e:
                print(f"Ошибка при регистрации аккаунта {email} (попытка {attempt}): {str(e)}")
                if "proxy" in str(e).lower() or "connection" in str(e).lower():
                    # Помечаем текущую прокси как bad
                    if self.proxies and len(self.proxies) > 1:
                        current_proxy_idx = (self.current_proxy_index - 1) % len(self.proxies)
                        bad_proxy = self.proxies.pop(current_proxy_idx)
                        print(f"Прокси {bad_proxy} удалена из-за ошибки подключения")
                
                if attempt >= max_attempts:
                    return None
                # Перед следующей попыткой закрываем драйвер
                if self.driver:
                    self.driver.quit()
                    self.driver = None
        return None
    
    def save_results(self, results, txt_filename='results.txt', excel_filename='results.xlsx'):
        """Сохранение результатов в файлы"""
        # Сохраняем в TXT в формате email:SpotifyUserID:password
        with open(txt_filename, 'w', encoding='utf-8') as f:
            for result in results:
                f.write(f"{result['email']}:{result['username']}:{result['password']}\n")
        
        # Для Excel создаем DataFrame с нужными колонками
        excel_data = []
        for result in results:
            excel_data.append({
                'email': result['email'],
                'SpotifyUserID': result['username'],  # Используем username как SpotifyUserID
                'password': result['password'],
                'age': result['age'],
                'gender': result['gender']
            })
        
        df = pd.DataFrame(excel_data)
        df.to_excel(excel_filename, index=False, engine='openpyxl')
        
        print(f"Результаты сохранены в {txt_filename} и {excel_filename}")
    
    def run(self):
        """Основной метод запуска процесса регистрации"""
        if not self.emails:
            print("Нет email адресов для регистрации. Пожалуйста, добавьте их в data/emails.txt")
            return
        
        successful_registrations = []
        
        for i, email in enumerate(self.emails):
            print(f"Регистрация аккаунта {i+1}/{len(self.emails)}: {email}")
            
            result = self.register_account(email)
            
            if result:
                successful_registrations.append(result)
            
            # Задержка между регистрациями
            delay = random.uniform(
                self.config['delay_between_registrations'][0], 
                self.config['delay_between_registrations'][1]
            )
            print(f"Ожидание {delay:.2f} секунд перед следующей регистрацией...")
            time.sleep(delay)
        
        # Сохраняем результаты
        if successful_registrations:
            self.save_results(successful_registrations)
            print(f"Успешно зарегистрировано {len(successful_registrations)} аккаунтов")
        else:
            print("Не удалось зарегистрировать ни одного аккаунта")


def main():
    bot = SpotifyAccountCreator()
    bot.run()


if __name__ == "__main__":
    main()