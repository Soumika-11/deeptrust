#!/bin/bash

echo "Installing system dependencies..."

# Check if running on macOS
if [[ "$OSTYPE" == "darwin"* ]]; then
    if ! command -v brew &> /dev/null; then
        echo "Homebrew not found. Please install Homebrew first."
        echo "Visit: https://brew.sh/"
        exit 1
    fi
    
    echo "Installing Tesseract OCR..."
    brew install tesseract
    
    echo "Installing poppler for PDF processing..."
    brew install poppler

# Check if running on Ubuntu/Debian
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "Installing Tesseract OCR and dependencies..."
    sudo apt-get update
    sudo apt-get install -y tesseract-ocr
    sudo apt-get install -y poppler-utils
    sudo apt-get install -y libzbar0

else
    echo "Unsupported operating system. Please install Tesseract OCR manually."
    echo "Visit: https://tesseract-ocr.github.io/tessdoc/Installation.html"
    exit 1
fi

echo "Installing Python dependencies..."
pip install -r requirements.txt

echo "Setup complete! Run 'python app.py' to start the server."