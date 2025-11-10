#!/bin/bash

echo "========================================"
echo "Birthday Surprise App - Build Script"
echo "========================================"
echo

# Check if virtual environment exists
if [ ! -d "env" ]; then
    echo "Creating virtual environment..."
    python3 -m venv env
    echo
fi

# Activate virtual environment
echo "Activating virtual environment..."
source env/bin/activate
echo

# Install requirements
echo "Installing requirements..."
pip install -r requirements.txt
echo

# Check for required files
echo "Checking for required files..."
MISSING=0

if [ ! -f "birthday_song.mp3" ]; then
    echo "[ERROR] birthday_song.mp3 not found!"
    MISSING=1
fi

if [ ! -f "birthday_image.jpg" ]; then
    echo "[WARNING] birthday_image.jpg not found! App will work without it."
fi

if [ $MISSING -eq 1 ]; then
    echo
    echo "Please add the missing files and run this script again."
    exit 1
fi

echo "All required files found!"
echo

# Build the exe (for Windows, even on Linux)
echo "Building executable..."
pyinstaller --onefile --noconsole \
  --hidden-import=pygame \
  --hidden-import=PIL \
  --add-data "birthday_song.mp3:." \
  --add-data "birthday_image.jpg:." \
  --name "BirthdaySurprise" \
  src/main.py

if [ $? -eq 0 ]; then
    echo
    echo "========================================"
    echo "BUILD SUCCESSFUL!"
    echo "========================================"
    echo
    echo "Your file is ready: dist/BirthdaySurprise.exe"
    echo
    echo "Give this file to her and tell her to run it once!"
    echo
else
    echo
    echo "========================================"
    echo "BUILD FAILED!"
    echo "========================================"
    echo "Please check the errors above."
    echo
fi
