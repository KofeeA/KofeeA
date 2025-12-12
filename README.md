# Gmail Auto-Reg Tool

A multi-threaded Gmail auto-registrator script designed to create multiple Gmail accounts simultaneously. This tool automates the account creation process using threading to handle multiple registrations concurrently.

## Features
- Multi-threaded registration process
- Random data generation for account creation
- Proxy support (optional)
- Error handling and retry mechanisms

## Requirements
- Python 3.x
- Selenium WebDriver
- ChromeDriver
- Additional dependencies listed in requirements.txt

## Installation
```bash
pip install -r requirements.txt
```

## Usage
```bash
python gmail_autoreg.py
```

## Configuration
The script can be configured through the config.json file where you can specify:
- Number of threads
- Proxy settings
- Account preferences
- Delay settings

## Warning
Using this tool to create fake accounts may violate Google's Terms of Service. Use responsibly and in compliance with applicable laws and regulations.
