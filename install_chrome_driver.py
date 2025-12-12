#!/usr/bin/env python3
"""
Helper script to install ChromeDriver automatically
"""

import os
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

def install_chrome_driver():
    """Install ChromeDriver using webdriver-manager."""
    print("Installing ChromeDriver...")
    
    try:
        # Install and get the path to ChromeDriver
        driver_path = ChromeDriverManager().install()
        print(f"ChromeDriver installed successfully at: {driver_path}")
        
        # Test the installation
        service = Service(driver_path)
        options = webdriver.ChromeOptions()
        options.add_argument('--headless')  # Run in headless mode for testing
        
        driver = webdriver.Chrome(service=service, options=options)
        driver.get("https://www.google.com")
        print(f"ChromeDriver test successful. Page title: {driver.title}")
        driver.quit()
        
        print("ChromeDriver installation and test completed successfully!")
        return True
        
    except Exception as e:
        print(f"Error installing ChromeDriver: {e}")
        return False

if __name__ == "__main__":
    install_chrome_driver()