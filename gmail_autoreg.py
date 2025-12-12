#!/usr/bin/env python3
"""
Multi-threaded Gmail Auto-Reg Tool
Automates the creation of Gmail accounts using threading
"""

import os
import sys
import json
import random
import string
import time
import threading
from datetime import datetime
import logging

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options
except ImportError:
    print("Selenium not found. Install with: pip install selenium")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(threadName)s: %(message)s',
    handlers=[
        logging.FileHandler('gmail_registration.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class GmailAutoReg:
    def __init__(self, config_path="config.json"):
        """Initialize the Gmail auto-registrator with configuration."""
        self.config = self.load_config(config_path)
        self.driver = None
        
    def load_config(self, config_path):
        """Load configuration from JSON file."""
        default_config = {
            "num_threads": 2,
            "use_proxy": False,
            "proxy_list": [],
            "delay_between_attempts": [30, 60],
            "timeout": 30,
            "headless": True,
            "account_preferences": {
                "first_names": ["John", "Jane", "Michael", "Sarah", "David", "Emily"],
                "last_names": ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia"],
                "password_length": 12,
                "birth_month": "January",
                "birth_day": 15,
                "birth_year": 1990,
                "gender": "Male"
            }
        }
        
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                user_config = json.load(f)
                # Merge user config with defaults
                for key, value in user_config.items():
                    default_config[key] = value
        
        # Save config back to ensure it's up-to-date
        with open(config_path, 'w') as f:
            json.dump(default_config, f, indent=4)
            
        return default_config
    
    def generate_random_data(self):
        """Generate random account data."""
        prefs = self.config['account_preferences']
        
        first_name = random.choice(prefs['first_names'])
        last_name = random.choice(prefs['last_names'])
        
        # Generate random username
        username = f"{first_name.lower()}{last_name.lower()}{random.randint(1000, 9999)}"
        
        # Generate random password
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        password = ''.join(random.choice(chars) for _ in range(prefs['password_length']))
        
        birth_day = random.randint(1, 28)
        birth_year = random.randint(1970, 2000)
        
        genders = ["Male", "Female", "Other"]
        gender = random.choice(genders)
        
        return {
            'first_name': first_name,
            'last_name': last_name,
            'username': username,
            'password': password,
            'birth_day': birth_day,
            'birth_year': birth_year,
            'gender': gender
        }
    
    def setup_driver(self, proxy=None):
        """Setup Chrome driver with options."""
        chrome_options = Options()
        
        if self.config.get('headless', True):
            chrome_options.add_argument('--headless')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        if proxy:
            chrome_options.add_argument(f'--proxy-server={proxy}')
        
        # Create driver
        driver = webdriver.Chrome(options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        return driver
    
    def register_account(self):
        """Register a single Gmail account."""
        try:
            # Generate random account data
            account_data = self.generate_random_data()
            logger.info(f"Starting registration for {account_data['username']}")
            
            # Setup driver
            self.driver = self.setup_driver()
            self.driver.set_page_load_timeout(self.config['timeout'])
            
            # Navigate to Gmail signup page
            self.driver.get("https://accounts.google.com/signup/v2/webcreateaccount?continue=https%3A%2F%2Fmyaccount.google.com%2F%3Futm_source%3Daccount-marketing-page%26utm_medium%3Dcreate-account-button&flowName=GlifWebSignIn&flowEntry=SignUp")
            
            # Wait for the page to load
            wait = WebDriverWait(self.driver, self.config['timeout'])
            
            # Fill in first name
            first_name_field = wait.until(EC.presence_of_element_located((By.NAME, "firstName")))
            first_name_field.clear()
            first_name_field.send_keys(account_data['first_name'])
            
            # Fill in last name
            last_name_field = self.driver.find_element(By.NAME, "lastName")
            last_name_field.clear()
            last_name_field.send_keys(account_data['last_name'])
            
            # Fill in username
            username_field = self.driver.find_element(By.NAME, "Username")
            username_field.clear()
            username_field.send_keys(account_data['username'])
            
            # Fill in password
            password_field = self.driver.find_element(By.NAME, "Passwd")
            password_field.clear()
            password_field.send_keys(account_data['password'])
            
            # Fill in confirm password
            confirm_password_field = self.driver.find_element(By.NAME, "ConfirmPasswd")
            confirm_password_field.clear()
            confirm_password_field.send_keys(account_data['password'])
            
            # Click next button
            next_button = self.driver.find_element(By.XPATH, "//button[@jsname='LgbsSe']")
            next_button.click()
            
            # Wait for phone number page or date of birth page
            time.sleep(5)
            
            # Handle date of birth page if present
            try:
                month_dropdown = wait.until(EC.element_to_be_clickable((By.ID, "month")))
                month_dropdown.click()
                
                # Select a random month
                months = ["January", "February", "March", "April", "May", "June", 
                         "July", "August", "September", "October", "November", "December"]
                selected_month = random.choice(months)
                
                month_option = self.driver.find_element(By.XPATH, f"//option[text()='{selected_month}']")
                month_option.click()
                
                # Fill in day
                day_field = self.driver.find_element(By.ID, "day")
                day_field.clear()
                day_field.send_keys(str(account_data['birth_day']))
                
                # Fill in year
                year_field = self.driver.find_element(By.ID, "year")
                year_field.clear()
                year_field.send_keys(str(account_data['birth_year']))
                
                # Select gender
                gender_dropdown = self.driver.find_element(By.ID, "gender")
                gender_dropdown.click()
                
                gender_option = self.driver.find_element(By.XPATH, f"//option[text()='{account_data['gender']}']")
                gender_option.click()
                
                # Click next
                next_button = self.driver.find_element(By.XPATH, "//button[@jsname='LgbsSe']")
                next_button.click()
                
            except Exception as e:
                logger.warning(f"Date of birth page not found or error occurred: {e}")
            
            # Wait for account creation to complete
            time.sleep(10)
            
            # Check if account was created successfully
            success_indicators = [
                "Welcome", "verify", "verification", "success", "created"
            ]
            
            page_text = self.driver.page_source.lower()
            success = any(indicator in page_text for indicator in success_indicators)
            
            if success:
                logger.info(f"Successfully registered account: {account_data['username']}@gmail.com")
                
                # Save account details
                self.save_account_details(account_data)
                
                return True
            else:
                logger.error(f"Failed to register account: {account_data['username']}")
                return False
                
        except Exception as e:
            logger.error(f"Error during registration: {e}")
            return False
        finally:
            if self.driver:
                self.driver.quit()
    
    def save_account_details(self, account_data):
        """Save account details to a file."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        account_info = {
            'timestamp': timestamp,
            'email': f"{account_data['username']}@gmail.com",
            'password': account_data['password'],
            'first_name': account_data['first_name'],
            'last_name': account_data['last_name']
        }
        
        # Append to accounts file
        with open('registered_accounts.txt', 'a') as f:
            f.write(json.dumps(account_info) + '\n')
    
    def run_single_thread(self):
        """Run a single thread for account registration."""
        while True:
            success = self.register_account()
            
            if success:
                logger.info("Account registration completed successfully")
            
            # Wait before next attempt
            delay = random.uniform(
                self.config['delay_between_attempts'][0], 
                self.config['delay_between_attempts'][1]
            )
            logger.info(f"Waiting {delay:.2f} seconds before next registration...")
            time.sleep(delay)

def worker(config_path, thread_id):
    """Worker function for each thread."""
    logger.info(f"Thread {thread_id} started")
    reg_tool = GmailAutoReg(config_path)
    reg_tool.run_single_thread()

def main():
    """Main function to start multi-threaded registration."""
    config_path = "config.json"
    
    # Create a GmailAutoReg instance to initialize config
    reg_tool = GmailAutoReg(config_path)
    num_threads = reg_tool.config['num_threads']
    
    logger.info(f"Starting {num_threads} threads for Gmail registration")
    
    threads = []
    for i in range(num_threads):
        t = threading.Thread(target=worker, args=(config_path, i+1))
        threads.append(t)
        t.start()
    
    try:
        # Keep the main thread alive
        for t in threads:
            t.join()
    except KeyboardInterrupt:
        logger.info("Interrupt received, stopping threads...")
        # In a real implementation, you would want to properly stop threads here
        sys.exit(0)

if __name__ == "__main__":
    main()