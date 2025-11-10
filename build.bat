@echo off
echo ========================================
echo Birthday Surprise App - Build Script
echo ========================================
echo.

:: Check if virtual environment exists
if not exist "env" (
    echo Creating virtual environment...
    python -m venv env
    echo.
)

:: Activate virtual environment
echo Activating virtual environment...
call env\Scripts\activate
echo.

:: Install requirements
echo Installing requirements...
pip install -r requirements.txt
echo.

:: Check for required files
echo Checking for required files...
set MISSING=0

if not exist "birthday_song.mp3" (
    echo [ERROR] birthday_song.mp3 not found!
    set MISSING=1
)

if not exist "birthday_image.jpg" (
    echo [WARNING] birthday_image.jpg not found! App will work without it.
)

if %MISSING%==1 (
    echo.
    echo Please add the missing files and run this script again.
    pause
    exit /b 1
)

echo All required files found!
echo.

:: Build the exe
echo Building executable...
pyinstaller --onefile --noconsole --hidden-import=pygame --hidden-import=PIL --add-data "birthday_song.mp3;." --add-data "birthday_image.jpg;." --name "BirthdaySurprise" src/main.py

if %ERRORLEVEL%==0 (
    echo.
    echo ========================================
    echo BUILD SUCCESSFUL!
    echo ========================================
    echo.
    echo Your file is ready: dist\BirthdaySurprise.exe
    echo.
    echo Give this file to her and tell her to run it once!
    echo.
) else (
    echo.
    echo ========================================
    echo BUILD FAILED!
    echo ========================================
    echo Please check the errors above.
    echo.
)

pause
