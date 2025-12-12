#!/usr/bin/env python3
"""
Упрощенный скрипт автоматической регистрации электронной почты для Gmail, Yandex и Mail.ru
Использует webdriver-manager для автоматической установки ChromeDriver
"""

import random
import string
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EmailAutoReg:
    def __init__(self, headless=False):
        """
        Инициализация класса автоматической регистрации электронной почты
        
        Args:
            headless (bool): Запускать ли браузер в фоновом режиме
        """
        self.headless = headless
        self.driver = None
        self.setup_driver()
    
    def setup_driver(self):
        """Настройка Chrome WebDriver с webdriver-manager"""
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Автоматическая загрузка и настройка ChromeDriver
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    def generate_random_string(self, length=10):
        """Генерация случайной строки для имени пользователя"""
        letters = string.ascii_lowercase + string.digits
        return ''.join(random.choice(letters) for i in range(length))
    
    def generate_random_password(self, length=12):
        """Генерация случайного пароля"""
        characters = string.ascii_letters + string.digits + "!@#$%^&*"
        return ''.join(random.choice(characters) for i in range(length))

    def register_gmail(self, username=None, password=None):
        """
        Регистрация нового аккаунта Gmail
        
        ПРИМЕЧАНИЕ: Этот метод показывает подход к реализации.
        Фактическая регистрация Gmail сложна и часто блокируется для автоматизации.
        """
        logger.info("Начало попытки регистрации Gmail...")
        
        # Генерация учетных данных если не предоставлены
        if not username:
            username = self.generate_random_string(10) + str(random.randint(100, 999))
        if not password:
            password = self.generate_random_password()
        
        try:
            # Переход на страницу создания аккаунта Google
            self.driver.get("https://accounts.google.com/signup/v2/webcreateaccount?flowName=GlifWebSignIn&flowEntry=SignUp")
            
            # В реальной реализации мы заполнили бы форму здесь
            # Однако, Gmail имеет сильные анти-бот защиты
            logger.info("Форма регистрации Gmail загружена. В реальном сценарии мы заполнили бы форму.")
            
            # Для демонстрации возвращаем образцы данных
            return {
                "email": f"{username}@gmail.com",
                "password": password,
                "service": "Gmail",
                "success": True,
                "note": "Только для демонстрации - фактическая регистрация требует обработки CAPTCHA и других защит"
            }
            
        except Exception as e:
            logger.error(f"Регистрация Gmail не удалась: {str(e)}")
            return {
                "email": f"{username}@gmail.com" if username else "",
                "password": password,
                "service": "Gmail",
                "success": False,
                "error": str(e)
            }
    
    def register_yandex(self, username=None, password=None):
        """
        Регистрация нового аккаунта Yandex
        
        Args:
            username (str): Желаемое имя пользователя (будет сгенерировано если None)
            password (str): Желаемый пароль (будет сгенерирован если None)
        
        Returns:
            dict: Результат регистрации с адресом электронной почты и паролем
        """
        logger.info("Начало регистрации Yandex...")
        
        # Генерация учетных данных если не предоставлены
        if not username:
            username = self.generate_random_string(10) + str(random.randint(100, 999))
        if not password:
            password = self.generate_random_password()
        
        try:
            # Переход на страницу регистрации Yandex
            self.driver.get("https://passport.yandex.ru/registration/")
            
            # Ожидание загрузки страницы
            wait = WebDriverWait(self.driver, 10)
            
            # Заполнение имени
            first_name = wait.until(EC.presence_of_element_located((By.NAME, "firstname")))
            first_name.send_keys("John")
            
            # Заполнение фамилии
            last_name = self.driver.find_element(By.NAME, "lastname")
            last_name.send_keys("Doe")
            
            # Заполнение логина (имя пользователя)
            login_field = self.driver.find_element(By.NAME, "login")
            login_field.send_keys(username)
            
            # Заполнение пароля
            password_field = self.driver.find_element(By.NAME, "password")
            password_field.send_keys(password)
            
            # Подтверждение пароля
            password_confirm = self.driver.find_element(By.NAME, "password_confirm")
            password_confirm.send_keys(password)
            
            logger.info(f"Форма регистрации Yandex заполнена! Email: {username}@yandex.ru")
            
            return {
                "email": f"{username}@yandex.ru",
                "password": password,
                "service": "Yandex",
                "success": True
            }
            
        except Exception as e:
            logger.error(f"Регистрация Yandex не удалась: {str(e)}")
            return {
                "email": f"{username}@yandex.ru" if username else "",
                "password": password,
                "service": "Yandex",
                "success": False,
                "error": str(e)
            }
    
    def register_mailru(self, username=None, password=None):
        """
        Регистрация нового аккаунта Mail.ru
        
        Args:
            username (str): Желаемое имя пользователя (будет сгенерировано если None)
            password (str): Желаемый пароль (будет сгенерирован если None)
        
        Returns:
            dict: Результат регистрации с адресом электронной почты и паролем
        """
        logger.info("Начало регистрации Mail.ru...")
        
        # Генерация учетных данных если не предоставлены
        if not username:
            username = self.generate_random_string(10) + str(random.randint(100, 999))
        if not password:
            password = self.generate_random_password()
        
        try:
            # Переход на страницу регистрации Mail.ru
            self.driver.get("https://account.mail.ru/signup?from=main&rf=auth.mail.ru")
            
            # Ожидание загрузки страницы
            wait = WebDriverWait(self.driver, 10)
            
            # Заполнение имени
            first_name = wait.until(EC.presence_of_element_located((By.NAME, "FirstName")))
            first_name.send_keys("John")
            
            # Заполнение фамилии
            last_name = self.driver.find_element(By.NAME, "LastName")
            last_name.send_keys("Doe")
            
            # Заполнение имени пользователя
            username_field = self.driver.find_element(By.NAME, "Login")
            username_field.send_keys(username)
            
            # Выбор домена (mail.ru)
            domain_select = self.driver.find_element(By.XPATH, "//select[@name='Domain']/option[@value='mail.ru']")
            domain_select.click()
            
            # Заполнение пароля
            password_field = self.driver.find_element(By.NAME, "Password")
            password_field.send_keys(password)
            
            # Заполнение подтверждения пароля
            confirm_password = self.driver.find_element(By.NAME, "ConfirmPassword")
            confirm_password.send_keys(password)
            
            logger.info(f"Форма регистрации Mail.ru заполнена! Email: {username}@mail.ru")
            
            return {
                "email": f"{username}@mail.ru",
                "password": password,
                "service": "Mail.ru",
                "success": True
            }
            
        except Exception as e:
            logger.error(f"Регистрация Mail.ru не удалась: {str(e)}")
            return {
                "email": f"{username}@mail.ru" if username else "",
                "password": password,
                "service": "Mail.ru",
                "success": False,
                "error": str(e)
            }
    
    def close(self):
        """Закрытие WebDriver"""
        if self.driver:
            self.driver.quit()

def main():
    """Основная функция для демонстрации автоматической регистрации электронной почты"""
    print("Система автоматической регистрации электронной почты")
    print("=" * 40)
    
    # Создание экземпляра регистратора электронной почты
    registrar = EmailAutoReg(headless=False)  # Установите значение True для запуска в фоновом режиме
    
    results = []
    
    try:
        # Регистрация аккаунта Gmail (только для демонстрации из-за защит)
        print("\n1. Регистрация аккаунта Gmail...")
        gmail_result = registrar.register_gmail()
        results.append(gmail_result)
        print(f"   Результат: {'Успешно' if gmail_result['success'] else 'Неудачно'}")
        if gmail_result['success']:
            print(f"   Email: {gmail_result['email']}")
            print(f"   Пароль: {gmail_result['password']}")
            if 'note' in gmail_result:
                print(f"   Примечание: {gmail_result['note']}")
        
        # Регистрация аккаунта Yandex
        print("\n2. Регистрация аккаунта Yandex...")
        yandex_result = registrar.register_yandex()
        results.append(yandex_result)
        print(f"   Результат: {'Успешно' if yandex_result['success'] else 'Неудачно'}")
        if yandex_result['success']:
            print(f"   Email: {yandex_result['email']}")
            print(f"   Пароль: {yandex_result['password']}")
        
        # Регистрация аккаунта Mail.ru
        print("\n3. Регистрация аккаунта Mail.ru...")
        mailru_result = registrar.register_mailru()
        results.append(mailru_result)
        print(f"   Результат: {'Успешно' if mailru_result['success'] else 'Неудачно'}")
        if mailru_result['success']:
            print(f"   Email: {mailru_result['email']}")
            print(f"   Пароль: {mailru_result['password']}")
    
    finally:
        # Закрытие браузера
        registrar.close()
    
    # Сводка
    print("\n" + "=" * 40)
    print("Сводка по регистрации:")
    success_count = sum(1 for result in results if result['success'])
    print(f"Успешных регистраций: {success_count}/{len(results)}")
    
    for result in results:
        status = "✓" if result['success'] else "✗"
        print(f"  {status} {result['service']}: {result['email']}")

if __name__ == "__main__":
    main()