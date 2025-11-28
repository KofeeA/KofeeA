#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Анимированный системный монитор
Показывает использование ЦП, памяти и диска в реальном времени
"""

import psutil
import time
import os
import sys
from colorama import init, Fore, Style, Back
from datetime import datetime

# Инициализация colorama для работы с цветами в консоли
init()

def draw_bar(usage, width=30):
    """Рисует цветную полосу загрузки"""
    filled = int(width * usage / 100)
    bar = ""
    
    # Определяем цвет в зависимости от уровня загрузки
    if usage < 50:
        color = Fore.GREEN
    elif usage < 80:
        color = Fore.YELLOW
    else:
        color = Fore.RED
    
    bar += color
    bar += "█" * filled
    bar += Fore.WHITE + "░" * (width - filled)
    bar += Style.RESET_ALL
    
    return bar

def get_system_info():
    """Получает информацию о системе"""
    cpu_percent = psutil.cpu_percent(interval=1)
    memory_percent = psutil.virtual_memory().percent
    disk_percent = psutil.disk_usage('/').percent
    cpu_freq = psutil.cpu_freq()
    cpu_count = psutil.cpu_count()
    
    # Получаем информацию о температуре (если доступна)
    try:
        temps = psutil.sensors_temperatures()
        cpu_temp = "N/A"
        if temps:
            for name, entries in temps.items():
                if name.startswith('coretemp') or name.startswith('cpu_thermal'):
                    if entries:
                        cpu_temp = f"{entries[0].current}°C"
                        break
                elif name.startswith('acpi') or name.startswith('cpu'):
                    if entries:
                        cpu_temp = f"{entries[0].current}°C"
                        break
    except:
        cpu_temp = "N/A"
    
    return {
        'cpu': cpu_percent,
        'memory': memory_percent,
        'disk': disk_percent,
        'cpu_freq': cpu_freq.current if cpu_freq else 0,
        'cpu_count': cpu_count,
        'cpu_temp': cpu_temp
    }

def print_header():
    """Выводит заголовок с ASCII-артом"""
    print(Fore.CYAN + Style.BRIGHT)
    print("╔══════════════════════════════════════════════════════════════════════════════╗")
    print("║                           АНИМИРОВАННЫЙ СИСТЕМНЫЙ МОНИТОР                   ║")
    print("╚══════════════════════════════════════════════════════════════════════════════╝")
    print(Style.RESET_ALL)

def main():
    """Основная функция"""
    try:
        print("Устанавливаю зависимости...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "psutil", "colorama"])
    except:
        # Если установка не удалась, продолжаем работу
        pass
    
    try:
        import psutil
    except ImportError:
        print("Ошибка: Установите psutil с помощью 'pip install psutil'")
        sys.exit(1)
    
    try:
        while True:
            # Очистка экрана
            os.system('cls' if os.name == 'nt' else 'clear')
            print_header()
            
            info = get_system_info()
            
            print(f"Дата и время: {time.strftime('%Y-%m-%d %H:%M:%S')}")
            print()
            
            # Отображение использования ЦП
            print(f"ЦП (всего {info['cpu_count']} ядер): {info['cpu']:>6.2f}%")
            print(f"[{draw_bar(info['cpu'])}] {info['cpu']:>6.2f}%")
            print()
            
            # Отображение использования памяти
            print(f"Память: {info['memory']:>6.2f}%")
            print(f"[{draw_bar(info['memory'])}] {info['memory']:>6.2f}%")
            print()
            
            # Отображение использования диска
            print(f"Диск: {info['disk']:>6.2f}%")
            print(f"[{draw_bar(info['disk'])}] {info['disk']:>6.2f}%")
            print()
            
            # Дополнительная информация
            print(f"Частота ЦП: {info['cpu_freq']:.0f} MHz")
            print(f"Температура ЦП: {info['cpu_temp']}")
            
            print()
            print(Fore.YELLOW + "Нажмите Ctrl+C для выхода" + Style.RESET_ALL)
            
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n" + Fore.GREEN + "Программа завершена пользователем." + Style.RESET_ALL)
        sys.exit(0)
    except Exception as e:
        print(Fore.RED + f"Ошибка: {e}" + Style.RESET_ALL)
        sys.exit(1)

if __name__ == "__main__":
    main()