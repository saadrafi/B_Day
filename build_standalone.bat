@echo off
echo ========================================
echo STANDALONE Birthday Surprise Builder
echo ========================================
echo Building completely self-contained EXE...
echo.

:: Check if virtual environment exists, if not use global Python
if exist "env" (
    echo Activating virtual environment...
    call env\Scripts\activate
    echo.
) else (
    echo Using global Python installation...
    echo.
)

:: Install requirements
echo Installing/updating requirements...
pip install pyinstaller pygame Pillow pywin32 winshell
echo.

:: Check for required files
echo Checking for required files...
set MISSING=0

if not exist "birthday_song.mp3" (
    echo [ERROR] birthday_song.mp3 not found!
    echo Please add your birthday song file.
    set MISSING=1
)

if not exist "birthday_image.jpg" (
    echo [ERROR] birthday_image.jpg not found!
    echo Please add your birthday image file.
    set MISSING=1
)

if %MISSING%==1 (
    echo.
    echo Please add the missing files and run this script again.
    pause
    exit /b 1
)

echo All required files found!
echo.

:: Clean previous builds
if exist "dist" rmdir /s /q dist
if exist "build" rmdir /s /q build
if exist "*.spec" del *.spec

:: Build the standalone exe with everything embedded
echo Building STANDALONE executable...
echo - All assets will be embedded in the EXE
echo - No external files needed
echo - Birthday date: November 19th at midnight
echo - Ready for deployment!
echo.

pyinstaller ^
    --onefile ^
    --noconsole ^
    --name "System_Task" ^
    --add-data "birthday_song.mp3;." ^
    --add-data "birthday_image.jpg;." ^
    --hidden-import=pygame ^
    --hidden-import=PIL ^
    --hidden-import=PIL.Image ^
    --hidden-import=PIL.ImageTk ^
    --hidden-import=PIL.ImageFilter ^
    --hidden-import=PIL.ImageEnhance ^
    --hidden-import=winshell ^
    --hidden-import=win32com.client ^
    --distpath=. ^
    src/main.py

if exist "System_Task.exe" (
    echo.
    echo ========================================
    echo ✅ STANDALONE EXE CREATED SUCCESSFULLY!
    echo ========================================
    echo.
    echo 📁 File: BirthdaySurprise.exe
    
    for %%A in (BirthdaySurprise.exe) do (
        echo 📊 Size: %%~zA bytes (approx. %%~zA KB)
    )
    
    echo.
    echo 🎯 DEPLOYMENT INSTRUCTIONS:
    echo 1. Copy ONLY "BirthdaySurprise.exe" to her computer
    echo 2. Double-click to run - it will auto-install to startup
    echo 3. App runs in background until November 19th at midnight
    echo 4. Surprise activates automatically!
    echo.
    echo ✨ The EXE contains everything:
    echo    - Your birthday song
    echo    - Your photo
    echo    - All animations and effects
    echo    - Auto-startup functionality
    echo.
    echo 🚀 Ready for deployment! Just copy the EXE file!
    echo.
) else (
    echo ❌ Build failed! Check for errors above.
)

:: Clean up build artifacts
if exist "build" rmdir /s /q build
if exist "*.spec" del *.spec

echo.
pause
