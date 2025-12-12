"""
Модуль для решения капчи
Поддерживает интеграцию с различными сервисами решения капчи
"""

import requests
import time
from selenium.webdriver.common.by import By


class CaptchaSolver:
    def __init__(self, api_key=None, service='2captcha'):
        """
        Инициализация решателя капчи
        :param api_key: API ключ сервиса решения капчи
        :param service: сервис ('2captcha', 'anticaptcha', 'capsolver')
        """
        self.api_key = api_key
        self.service = service
        self.base_url = self._get_base_url()
    
    def _get_base_url(self):
        """Получение базового URL сервиса решения капчи"""
        urls = {
            '2captcha': 'https://2captcha.com',
            'anticaptcha': 'https://api.anti-captcha.com',
            'capsolver': 'https://api.capsolver.com'
        }
        return urls.get(self.service, 'https://2captcha.com')
    
    def solve_recaptcha_v2(self, site_key, page_url, driver):
        """
        Решение ReCAPTCHA v2
        :param site_key: ключ сайта
        :param page_url: URL страницы
        :param driver: веб-драйвер
        :return: решение капчи или None
        """
        if self.service == '2captcha':
            return self._solve_recaptcha_2captcha(site_key, page_url)
        elif self.service == 'anticaptcha':
            return self._solve_recaptcha_anticaptcha(site_key, page_url)
        elif self.service == 'capsolver':
            return self._solve_recaptcha_capsolver(site_key, page_url)
        else:
            raise ValueError(f"Unsupported captcha service: {self.service}")
    
    def _solve_recaptcha_2captcha(self, site_key, page_url):
        """Решение ReCAPTCHA через 2captcha"""
        # Отправляем задачу на решение
        submit_url = f"{self.base_url}/in.php"
        data = {
            'key': self.api_key,
            'method': 'userrecaptcha',
            'googlekey': site_key,
            'pageurl': page_url,
            'json': 1
        }
        
        response = requests.post(submit_url, data=data)
        result = response.json()
        
        if result['status'] != 1:
            print(f"Ошибка отправки задачи: {result['request']}")
            return None
        
        task_id = result['request']
        
        # Ждем решение
        time.sleep(10)  # Начальная задержка
        
        while True:
            check_url = f"{self.base_url}/res.php"
            check_data = {
                'key': self.api_key,
                'action': 'get',
                'id': task_id,
                'json': 1
            }
            
            check_response = requests.get(check_url, params=check_data)
            check_result = check_response.json()
            
            if check_result['status'] == 1:
                return check_result['request']
            elif check_result['request'] == 'CAPCHA_NOT_READY':
                time.sleep(5)
            else:
                print(f"Ошибка получения решения: {check_result['request']}")
                return None
    
    def _solve_hcaptcha(self, site_key, page_url):
        """Решение hCaptcha"""
        # Реализация аналогична ReCAPTCHA, но с использованием соответствующего метода
        submit_url = f"{self.base_url}/in.php"
        data = {
            'key': self.api_key,
            'method': 'hcaptcha',
            'sitekey': site_key,
            'pageurl': page_url,
            'json': 1
        }
        
        response = requests.post(submit_url, data=data)
        result = response.json()
        
        if result['status'] != 1:
            print(f"Ошибка отправки задачи: {result['request']}")
            return None
        
        task_id = result['request']
        
        # Ждем решение
        time.sleep(10)  # Начальная задержка
        
        while True:
            check_url = f"{self.base_url}/res.php"
            check_data = {
                'key': self.api_key,
                'action': 'get',
                'id': task_id,
                'json': 1
            }
            
            check_response = requests.get(check_url, params=check_data)
            check_result = check_response.json()
            
            if check_result['status'] == 1:
                return check_result['request']
            elif check_result['request'] == 'CAPCHA_NOT_READY':
                time.sleep(5)
            else:
                print(f"Ошибка получения решения: {check_result['request']}")
                return None
    
    def solve_image_captcha(self, image_url):
        """Решение обычной текстовой капчи по изображению"""
        # Загружаем изображение
        img_response = requests.get(image_url)
        
        submit_url = f"{self.base_url}/in.php"
        files = {'file': ('captcha.jpg', img_response.content)}
        data = {
            'key': self.api_key,
            'method': 'post',
            'json': 1
        }
        
        response = requests.post(submit_url, data=data, files=files)
        result = response.json()
        
        if result['status'] != 1:
            print(f"Ошибка отправки задачи: {result['request']}")
            return None
        
        task_id = result['request']
        
        # Ждем решение
        time.sleep(10)  # Начальная задержка
        
        while True:
            check_url = f"{self.base_url}/res.php"
            check_data = {
                'key': self.api_key,
                'action': 'get',
                'id': task_id,
                'json': 1
            }
            
            check_response = requests.get(check_url, params=check_data)
            check_result = check_response.json()
            
            if check_result['status'] == 1:
                return check_result['request']
            elif check_result['request'] == 'CAPCHA_NOT_READY':
                time.sleep(5)
            else:
                print(f"Ошибка получения решения: {check_result['request']}")
                return None


def integrate_with_spotify(driver, api_key):
    """
    Интеграция решения капчи с процессом регистрации Spotify
    :param driver: веб-драйвер
    :param api_key: API ключ сервиса решения капчи
    :return: успех решения капчи
    """
    solver = CaptchaSolver(api_key=api_key)
    
    try:
        # Ищем элементы капчи на странице
        captcha_frames = driver.find_elements(By.CSS_SELECTOR, 'iframe[src*="google.com/recaptcha"], iframe[src*="hcaptcha.com"]')
        
        if not captcha_frames:
            print("Капча не найдена на странице")
            return True  # Если капчи нет, считаем, что все в порядке
        
        for frame in captcha_frames:
            driver.switch_to.frame(frame)
            
            # Определяем тип капчи
            recaptcha_box = driver.find_elements(By.CLASS_NAME, 'g-recaptcha')
            hcaptcha_box = driver.find_elements(By.CLASS_NAME, 'h-captcha')
            
            if recaptcha_box:
                # Получаем site key
                site_key = frame.get_attribute('src').split('k=')[1].split('&')[0] if 'k=' in frame.get_attribute('src') else None
                if not site_key:
                    continue
                
                solution = solver.solve_recaptcha_v2(site_key, driver.current_url, driver)
                
                if solution:
                    # Вставляем решение в поле
                    driver.execute_script(f"document.getElementById('g-recaptcha-response').innerHTML='{solution}'")
                    driver.switch_to.default_content()
                    return True
                else:
                    driver.switch_to.default_content()
                    return False
            
            elif hcaptcha_box:
                site_key = frame.get_attribute('src').split('sitekey=')[1].split('&')[0] if 'sitekey=' in frame.get_attribute('src') else None
                if not site_key:
                    continue
                
                solution = solver.solve_hcaptcha(site_key, driver.current_url)
                
                if solution:
                    driver.execute_script(f"document.getElementById('h-captcha-response').innerHTML='{solution}'")
                    driver.switch_to.default_content()
                    return True
                else:
                    driver.switch_to.default_content()
                    return False
            
            driver.switch_to.default_content()
    
    except Exception as e:
        print(f"Ошибка при решении капчи: {str(e)}")
        return False
    
    return True