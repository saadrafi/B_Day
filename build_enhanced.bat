@echo off
echo 🎂 Building Enhanced Birthday Surprise App
echo =====================================

echo 📦 Installing dependencies...
pip install pygame pillow pywin32 pyinstaller

echo 🔨 Building executable...
pyinstaller --onefile --windowed --add-data "birthday_song.mp3;." --add-data "birthday_image.jpg;." --name "BirthdaySurprise" src/main.py

echo ✅ Build complete!
echo 📁 Executable created in: dist\BirthdaySurprise.exe
echo.
echo 🚀 Next steps:
echo 1. Customize config.json with her birthday date
echo 2. Edit romantic message in src/main.py 
echo 3. Replace birthday_song.mp3 with your chosen song
echo 4. Test with: python test_enhanced.py
echo 5. Copy dist\BirthdaySurprise.exe to her computer
echo.
pause
