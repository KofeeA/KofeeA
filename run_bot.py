#!/usr/bin/env python3
"""
Запуск Spotify Account Creator Bot
"""

import os
import sys
from spotify_bot.main import SpotifyAccountCreator

def main():
    print("Запуск Spotify Account Creator Bot...")
    print("Проверьте, что вы настроили файлы конфигурации, email и прокси.")
    print()
    
    # Создаем экземпляр бота
    bot = SpotifyAccountCreator()
    
    print(f"Будет использовано {len(bot.emails)} email адресов")
    print(f"Доступно {len(bot.proxies)} прокси")
    
    # Проверяем режим тестирования
    if bot.config.get('test_mode', False):
        print("Режим: Тестирование (без прокси и капчи)")
    else:
        print("Режим: Полнофункциональный (с прокси и капчей, если указаны)")
    print()
    
    if not bot.emails:
        print("Ошибка: Не найдены email адреса для регистрации.")
        print("Пожалуйста, добавьте их в файл: /workspace/spotify_bot/data/emails.txt")
        return
    
    response = input("Начать регистрацию аккаунтов? (y/n): ")
    if response.lower() in ['y', 'yes', 'да']:
        print("Начинаем процесс регистрации...")
        bot.run()
        print("Процесс завершен!")
    else:
        print("Регистрация отменена.")

if __name__ == "__main__":
    main()