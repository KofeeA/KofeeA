#!/usr/bin/env python3
"""
Пример использования Spotify Account Creator Bot
"""

import json
from main import SpotifyAccountCreator

def example_usage():
    # Создаем конфигурацию для примера
    config = {
        "proxy_rotation_interval": 5,
        "headless_mode": True,  # Установите False для отладки
        "delay_between_registrations": [10, 20],
        "min_age": 18,
        "max_age": 65,
        "captcha_api_key": "",  # Добавьте ваш API ключ для решения капчи
        "check_proxy_before_use": False,  # Установите True для проверки прокси
        "filter_dead_proxies": False,
        "max_registration_attempts": 3,
        "test_mode": True  # Режим тестирования (без прокси и капчи)
    }
    
    # Сохраняем конфигурацию
    with open('example_config.json', 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2)
    
    print("Создание экземпляра Spotify Account Creator...")
    bot = SpotifyAccountCreator('example_config.json')
    
    print(f"Загружено {len(bot.emails)} email адресов")
    print(f"Загружено {len(bot.proxies)} прокси")
    
    # Проверяем режим тестирования
    if bot.config.get('test_mode', False):
        print("Режим: Тестирование (без прокси и капчи)")
    else:
        print("Режим: Полнофункциональный (с прокси и капчей, если указаны)")
    
    # Показываем пример сгенерированных данных
    print("\nПримеры сгенерированных данных:")
    print(f"Пароль: {bot.generate_password()}")
    print(f"Имя пользователя: {bot.generate_username()}")
    print(f"Возраст: {bot.get_random_age()}")
    
    print("\nДля запуска полной регистрации используйте:")
    print("bot.run()")
    print("\nПосле регистрации результаты будут сохранены в:")
    print("- results.txt (в формате email:SpotifyUserID:password)")
    print("- results.xlsx (Excel таблица)")
    
    # Удаляем временный файл конфигурации
    import os
    os.remove('example_config.json')

if __name__ == "__main__":
    example_usage()