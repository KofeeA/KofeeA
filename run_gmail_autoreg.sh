#!/bin/bash

# Script to run the Gmail Auto-Reg tool

echo "Setting up Gmail Auto-Reg Tool..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Python3 is not installed. Please install Python3 first."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "pip3 is not installed. Please install pip3 first."
    exit 1
fi

# Install dependencies
echo "Installing dependencies..."
pip3 install -r requirements.txt

# Install ChromeDriver
echo "Installing ChromeDriver..."
python3 install_chrome_driver.py

# Run the Gmail Auto-Reg tool
echo "Starting Gmail Auto-Reg Tool..."
python3 gmail_autoreg.py

echo "Process completed. Check gmail_registration.log for details."