@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion
cd /d "%~dp0"
title Chrome CDP + Bot ishga tushirish

set "PROFILE=%LOCALAPPDATA%\ChiptaKuzatuvchiChrome"
set "CHROME_CDP_URL=http://127.0.0.1:9222"

rem Chrome mavjudligini tekshirish
if not exist "%PROGRAMFILES%\Google\Chrome\Application\chrome.exe" goto chrome_not_found

rem .env fayliga CHROME_CDP_URL qo'shish (agar yo'q bo'lsa)
if exist ".env" (
    findstr /I /R "^CHROME_CDP_URL=" ".env" >nul
    if errorlevel 1 echo CHROME_CDP_URL=%CHROME_CDP_URL%>>".env"
) else (
    echo CHROME_CDP_URL=%CHROME_CDP_URL%>".env"
)

rem Chrome'ni CDP rejimida ishga tushirish (background)
echo Chrome'ni CDP rejimida ishga tushiryapman...
start "" "%PROGRAMFILES%\Google\Chrome\Application\chrome.exe" ^
    --remote-debugging-port=9222 ^
    --remote-debugging-address=127.0.0.1 ^
    --user-data-dir="%PROFILE%" ^
    --no-first-run ^
    --no-default-browser-check ^
    --disable-background-networking ^
    --disable-background-timer-throttling ^
    --disable-backgrounding-occluded-windows ^
    --disable-breakpad ^
    --disable-client-side-phishing-detection ^
    --disable-component-update ^
    --disable-default-apps ^
    --disable-dev-shm-usage ^
    --disable-extensions ^
    --disable-features=TranslateUI ^
    --disable-hang-monitor ^
    --disable-ipc-flooding-protection ^
    --disable-popup-blocking ^
    --disable-prompt-on-repost ^
    --disable-renderer-backgrounding ^
    --disable-sync ^
    --enable-features=NetworkService,NetworkServiceInProcess ^
    --force-color-profile=srgb ^
    --metrics-recording-only ^
    --password-store=basic ^
    --use-mock-keychain ^
    "https://eticket.uzrailpass.uz/uz/auth/login"

rem Chrome tayyor bo'lishini kutish
echo Chrome tayyor bo'lishini kutyapman...
timeout /t 5 /nobreak >nul

rem CDP ulanishini tekshirish
curl -s http://localhost:9222/json/version >nul 2>nul
if errorlevel 1 (
    echo.
    echo [XATO] Chrome CDP tayyor emas. Qo'lda tekshiring: http://localhost:9222/json/version
    echo Brauzer ochilgan bo'lsa, 10 soniya kuting va qayta urinib ko'ring.
    pause
    exit /b 1
)

echo.
echo [OK] Chrome CDP tayyor: http://localhost:9222
echo.

rem CHROME_CDP_URL muhit o'zgaruvchisini o'rnatish
set CHROME_CDP_URL=http://127.0.0.1:9222

rem Botni ishga tushirish
echo Botni ishga tushiryapman...
echo.
set PYTHONUTF8=1
python bot.py

goto end

:chrome_not_found
echo.
echo [XATO] Google Chrome topilmadi.
echo O'rnating: https://www.google.com/chrome/
echo.
pause
exit /b 1

:end
echo.
pause