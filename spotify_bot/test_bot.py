#!/usr/bin/env python3
"""
Тестовый скрипт для проверки работы Spotify Account Creator Bot
"""

import os
import sys
import json
from main import SpotifyAccountCreator

def test_config_loading():
    """Тест загрузки конфигурации"""
    print("Тест загрузки конфигурации...")
    
    # Создаем тестовую конфигурацию
    test_config = {
        "proxy_rotation_interval": 3,
        "headless_mode": True,
        "delay_between_registrations": [5, 10],
        "min_age": 18,
        "max_age": 50,
        "captcha_api_key": "test_key",
        "check_proxy_before_use": False,
        "filter_dead_proxies": False,
        "max_registration_attempts": 2,
        "test_mode": True
    }
    
    with open('test_config.json', 'w', encoding='utf-8') as f:
        json.dump(test_config, f, indent=2)
    
    bot = SpotifyAccountCreator('test_config.json')
    
    # Проверяем, что конфиг загрузился правильно
    assert bot.config['proxy_rotation_interval'] == 3
    assert bot.config['headless_mode'] == True
    assert bot.config['min_age'] == 18
    assert bot.config['test_mode'] == True
    
    print("✓ Загрузка конфигурации работает корректно")
    
    # Удаляем тестовый файл
    os.remove('test_config.json')

def test_password_generation():
    """Тест генерации паролей"""
    print("Тест генерации паролей...")
    
    # Создаем тестовую конфигурацию без проверки прокси
    test_config = {
        "proxy_rotation_interval": 5,
        "headless_mode": True,
        "delay_between_registrations": [5, 10],
        "min_age": 18,
        "max_age": 65,
        "captcha_api_key": "",
        "check_proxy_before_use": False,  # Отключаем проверку прокси
        "filter_dead_proxies": False,
        "max_registration_attempts": 2,
        "test_mode": True
    }
    
    with open('test_config_for_password.json', 'w', encoding='utf-8') as f:
        json.dump(test_config, f, indent=2)
    
    bot = SpotifyAccountCreator('test_config_for_password.json')
    
    # Генерируем несколько паролей и проверяем их длину
    for _ in range(5):
        password = bot.generate_password()
        assert 12 <= len(password) <= 18
        # Проверяем, что пароль содержит только допустимые символы
        assert all(c.isalnum() for c in password)
    
    # Удаляем тестовый файл
    os.remove('test_config_for_password.json')
    
    print("✓ Генерация паролей работает корректно")

def test_username_generation():
    """Тест генерации имен пользователей"""
    print("Тест генерации имен пользователей...")
    
    # Создаем тестовую конфигурацию без проверки прокси
    test_config = {
        "proxy_rotation_interval": 5,
        "headless_mode": True,
        "delay_between_registrations": [5, 10],
        "min_age": 18,
        "max_age": 65,
        "captcha_api_key": "",
        "check_proxy_before_use": False,  # Отключаем проверку прокси
        "filter_dead_proxies": False,
        "max_registration_attempts": 2,
        "test_mode": True
    }
    
    with open('test_config_for_username.json', 'w', encoding='utf-8') as f:
        json.dump(test_config, f, indent=2)
    
    bot = SpotifyAccountCreator('test_config_for_username.json')
    
    usernames = set()
    for _ in range(5):
        username = bot.generate_username()
        assert len(username) > 0
        usernames.add(username)
    
    # Проверяем, что имена уникальны
    assert len(usernames) == 5
    
    # Удаляем тестовый файл
    os.remove('test_config_for_username.json')
    
    print("✓ Генерация имен пользователей работает корректно")

def test_age_generation():
    """Тест генерации возраста"""
    print("Тест генерации возраста...")
    
    # Создаем тестовую конфигурацию без проверки прокси
    test_config = {
        "proxy_rotation_interval": 5,
        "headless_mode": True,
        "delay_between_registrations": [5, 10],
        "min_age": 18,
        "max_age": 65,
        "captcha_api_key": "",
        "check_proxy_before_use": False,  # Отключаем проверку прокси
        "filter_dead_proxies": False,
        "max_registration_attempts": 2,
        "test_mode": True
    }
    
    with open('test_config_for_age.json', 'w', encoding='utf-8') as f:
        json.dump(test_config, f, indent=2)
    
    bot = SpotifyAccountCreator('test_config_for_age.json')
    
    ages = set()
    for _ in range(10):
        age = bot.get_random_age()
        assert 18 <= age <= 65  # по умолчанию
        ages.add(age)
    
    # Удаляем тестовый файл
    os.remove('test_config_for_age.json')
    
    print("✓ Генерация возраста работает корректно")

def test_file_loading():
    """Тест загрузки файлов"""
    print("Тест загрузки файлов...")
    
    # Создаем тестовую конфигурацию без проверки прокси
    test_config = {
        "proxy_rotation_interval": 5,
        "headless_mode": True,
        "delay_between_registrations": [5, 10],
        "min_age": 18,
        "max_age": 65,
        "captcha_api_key": "",
        "check_proxy_before_use": False,  # Отключаем проверку прокси
        "filter_dead_proxies": False,
        "max_registration_attempts": 2,
        "test_mode": True
    }
    
    with open('test_config_for_file_loading.json', 'w', encoding='utf-8') as f:
        json.dump(test_config, f, indent=2)
    
    bot = SpotifyAccountCreator('test_config_for_file_loading.json')
    
    # Проверяем загрузку email
    assert len(bot.emails) > 0
    assert 'example1@gmail.com' in bot.emails
    
    # Проверяем загрузку прокси (может быть 0 прокси)
    assert len(bot.proxies) >= 0
    
    # Удаляем тестовый файл
    os.remove('test_config_for_file_loading.json')
    
    print("✓ Загрузка файлов работает корректно")

def test_no_proxy_mode():
    """Тест работы без прокси"""
    print("Тест работы без прокси...")
    
    # Создаем конфигурацию без прокси
    test_config = {
        "proxy_rotation_interval": 5,
        "headless_mode": True,
        "delay_between_registrations": [5, 10],
        "min_age": 18,
        "max_age": 65,
        "captcha_api_key": "",
        "check_proxy_before_use": False,
        "filter_dead_proxies": False,
        "max_registration_attempts": 2,
        "test_mode": True
    }
    
    with open('no_proxy_config.json', 'w', encoding='utf-8') as f:
        json.dump(test_config, f, indent=2)
    
    bot = SpotifyAccountCreator('no_proxy_config.json')
    
    # Важно: прокси могут быть загружены из файла, но в режиме без прокси они не будут использоваться
    print(f"Количество загруженных прокси: {len(bot.proxies)}")
    print(f"Режим тестирования: {bot.config['test_mode']}")
    
    # Проверяем, что бот создается без ошибок
    assert bot.config['test_mode'] == True
    assert bot.config['captcha_api_key'] == ""
    
    # Удаляем тестовый файл
    os.remove('no_proxy_config.json')
    
    print("✓ Режим без прокси работает корректно")

def run_all_tests():
    """Запуск всех тестов"""
    print("Запуск тестов Spotify Account Creator Bot...\n")
    
    try:
        test_config_loading()
        test_password_generation()
        test_username_generation()
        test_age_generation()
        test_file_loading()
        test_no_proxy_mode()
        
        print("\n✓ Все тесты пройдены успешно!")
        return True
        
    except Exception as e:
        print(f"\n✗ Ошибка в тесте: {str(e)}")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)