@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Oddiy Chrome - poyezd hisobiga kirish

set "PROFILE=%LOCALAPPDATA%\ChiptaKuzatuvchiChrome"
if not exist "%PROGRAMFILES%\Google\Chrome\Application\chrome.exe" goto chrome_not_found

if exist ".env" (
    findstr /I /R "^CHROME_CDP_URL=" ".env" >nul
    if errorlevel 1 echo CHROME_CDP_URL=http://127.0.0.1:9222>>".env"
) else (
    echo CHROME_CDP_URL=http://127.0.0.1:9222>".env"
)

"%PROGRAMFILES%\Google\Chrome\Application\chrome.exe" ^
  --remote-debugging-port=9222 ^
  --user-data-dir="%PROFILE%" ^
  --no-first-run ^
  "https://eticket.uzrailpass.uz/uz/auth/login"
goto end

:chrome_not_found
echo Google Chrome topilmadi.
pause
exit /b 1

:end
