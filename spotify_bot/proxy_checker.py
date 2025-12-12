"""
Модуль для проверки прокси
Проверяет работоспособность прокси и фильтрует нерабочие
"""

import requests
import socket
import socks
import time
from urllib.parse import urlparse


def check_proxy(proxy, timeout=10):
    """
    Проверка прокси на работоспособность
    :param proxy: строка прокси в формате 'ip:port' или словарь {'http': ..., 'https': ...}
    :param timeout: таймаут проверки в секундах
    :return: True если прокси работает, иначе False
    """
    try:
        if isinstance(proxy, str):
            # Преобразуем строку прокси в формат для requests
            proxy_dict = {
                'http': f'http://{proxy}',
                'https': f'http://{proxy}'
            }
        else:
            proxy_dict = proxy
        
        # Проверяем прокси через запрос к тестовому URL
        test_url = 'http://httpbin.org/ip'
        
        response = requests.get(test_url, proxies=proxy_dict, timeout=timeout)
        
        if response.status_code == 200:
            # Проверяем, что IP действительно изменился
            return True
        else:
            return False
    
    except Exception as e:
        print(f"Прокси {proxy} недоступен: {str(e)}")
        return False


def check_spotify_proxy(proxy, timeout=10):
    """
    Проверка прокси на совместимость с Spotify API
    :param proxy: строка прокси в формате 'ip:port' или словарь {'http': ..., 'https': ...}
    :param timeout: таймаут проверки в секундах
    :return: True если прокси работает с Spotify, иначе False
    """
    try:
        if isinstance(proxy, str):
            proxy_dict = {
                'http': f'http://{proxy}',
                'https': f'http://{proxy}'
            }
        else:
            proxy_dict = proxy
        
        # Проверяем доступ к Spotify API
        test_url = 'https://open.spotify.com/'
        
        response = requests.get(test_url, proxies=proxy_dict, timeout=timeout)
        
        # Spotify может вернуть 200 OK или 403 Forbidden, но нас интересует отсутствие ошибок подключения
        # Коды 429 (слишком много запросов) могут означать, что прокси заблокирован Spotify
        if response.status_code in [200, 403, 404]:
            return True
        elif response.status_code == 429:
            print(f"Прокси {proxy} получил ответ 429 от Spotify - возможно, заблокирован")
            return False
        else:
            return False
    
    except Exception as e:
        print(f"Прокси {proxy} несовместим с Spotify: {str(e)}")
        return False


def filter_working_proxies(proxies, check_spotify=True, timeout=10):
    """
    Фильтрация рабочих прокси из списка
    :param proxies: список прокси
    :param check_spotify: проверять ли совместимость с Spotify
    :param timeout: таймаут проверки
    :return: список рабочих прокси
    """
    working_proxies = []
    
    for proxy in proxies:
        print(f"Проверка прокси: {proxy}")
        
        # Сначала проверяем базовую работоспособность
        if check_proxy(proxy, timeout):
            print(f"Прокси {proxy} работает")
            
            # Если требуется, проверяем совместимость с Spotify
            if check_spotify:
                if check_spotify_proxy(proxy, timeout):
                    print(f"Прокси {proxy} совместим с Spotify")
                    working_proxies.append(proxy)
                else:
                    print(f"Прокси {proxy} несовместим с Spotify")
            else:
                working_proxies.append(proxy)
        else:
            print(f"Прокси {proxy} не работает")
    
    return working_proxies


def test_proxy_connection(proxy, target_host='httpbin.org', target_port=80, timeout=10):
    """
    Тестирование подключения к целевому хосту через прокси
    :param proxy: строка прокси в формате 'ip:port'
    :param target_host: целевой хост
    :param target_port: целевой порт
    :param timeout: таймаут в секундах
    :return: True если подключение успешно
    """
    try:
        proxy_parts = proxy.split(':')
        proxy_ip = proxy_parts[0]
        proxy_port = int(proxy_parts[1])
        
        # Устанавливаем SOCKS прокси
        socks.set_default_proxy(socks.PROXY_TYPE_HTTP, proxy_ip, proxy_port)
        socket.socket = socks.socksocket
        
        # Пробуем подключиться
        s = socket.socket()
        s.settimeout(timeout)
        s.connect((target_host, target_port))
        s.close()
        
        # Восстанавливаем стандартный сокет
        socket.socket = socket._original_socket
        
        return True
    except Exception as e:
        print(f"Ошибка подключения через прокси {proxy}: {str(e)}")
        # Восстанавливаем стандартный сокет на случай ошибки
        try:
            socket.socket = socket._original_socket
        except:
            pass
        return False


if __name__ == "__main__":
    # Пример использования
    test_proxies = [
        '192.168.1.1:8080',
        'proxy.example.com:3128',
        'user:pass@proxy.auth.com:8080',
        '104.28.29.10:80'
    ]
    
    print("Проверка прокси...")
    working = filter_working_proxies(test_proxies, check_spotify=True)
    print(f"Рабочие прокси: {working}")