#!/bin/bash

echo "Training Sheet Processor - Setup and Run Script"
echo "==============================================="

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed or not in PATH"
    exit 1
fi

echo "Python 3 found: $(python3 --version)"

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "pip3 not found, trying to install..."
    if command -v apt &> /dev/null; then
        sudo apt update && sudo apt install -y python3-pip
    elif command -v yum &> /dev/null; then
        sudo yum install -y python3-pip
    else
        echo "Could not install pip3 automatically. Please install it manually."
        exit 1
    fi
fi

echo "Installing required packages..."
pip3 install pandas openpyxl xlrd

echo ""
echo "Setup complete! You can now run the script:"
echo "python3 process_training_sheet.py"
echo ""
echo "Make sure you have your Excel file ready and the correct path."
