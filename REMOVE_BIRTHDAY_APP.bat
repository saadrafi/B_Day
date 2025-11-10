@echo off
echo ========================================
echo Birthday App REMOVAL Tool
echo ========================================
echo.

echo Stopping Birthday Surprise App...
taskkill /F /IM BirthdaySurprise.exe 2>nul
if %errorlevel%==0 (
    echo ✅ App stopped successfully
) else (
    echo ℹ️ App was not running
)

echo.
echo Removing startup shortcut...
del "%USERPROFILE%\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\BirthdaySurprise.lnk" 2>nul
if %errorlevel%==0 (
    echo ✅ Startup shortcut removed
) else (
    echo ℹ️ No startup shortcut found
)

echo.
echo Removing app data folder...
rmdir /s /q "%APPDATA%\BirthdaySurprise" 2>nul
if %errorlevel%==0 (
    echo ✅ App data folder removed
) else (
    echo ℹ️ No app data folder found
)

echo.
echo Searching for EXE files...
set FOUND=0

for %%d in (Desktop Downloads Documents) do (
    if exist "%USERPROFILE%\%%d\BirthdaySurprise.exe" (
        del "%USERPROFILE%\%%d\BirthdaySurprise.exe"
        echo ✅ Removed from %%d
        set FOUND=1
    )
)

if %FOUND%==0 (
    echo ℹ️ Please manually delete BirthdaySurprise.exe from wherever you saved it
)

echo.
echo ========================================
echo ✅ BIRTHDAY APP REMOVAL COMPLETE!
echo ========================================
echo.
echo The app has been completely removed from:
echo - Running processes
echo - Windows startup
echo - App data folder
echo - Common file locations
echo.
echo The system is clean! 🧹
echo.
pause
