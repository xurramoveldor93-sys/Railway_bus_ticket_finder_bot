#!/bin/bash
set -e

# Chrome'ni CDP rejimida ishga tushirish (background)
echo "Chrome'ni CDP rejimida ishga tushiryapman..."
google-chrome-stable \
    --headless=new \
    --disable-gpu \
    --remote-debugging-port=9222 \
    --remote-debugging-address=0.0.0.0 \
    --no-first-run \
    --no-default-browser-check \
    --disable-background-networking \
    --disable-background-timer-throttling \
    --disable-backgrounding-occluded-windows \
    --disable-breakpad \
    --disable-client-side-phishing-detection \
    --disable-component-update \
    --disable-default-apps \
    --disable-dev-shm-usage \
    --disable-extensions \
    --disable-features=TranslateUI \
    --disable-hang-monitor \
    --disable-ipc-flooding-protection \
    --disable-popup-blocking \
    --disable-prompt-on-repost \
    --disable-renderer-backgrounding \
    --disable-sync \
    --enable-features=NetworkService,NetworkServiceInProcess \
    --force-color-profile=srgb \
    --metrics-recording-only \
    --no-first-run \
    --password-store=basic \
    --use-mock-keychain \
    --user-data-dir=/tmp/chrome-profile \
    &

# Chrome tayyor bo'lishini kutish
sleep 3

# CDP ulanishini tekshirish
if curl -s http://localhost:9222/json/version > /dev/null; then
    echo "✓ Chrome CDP tayyor: http://localhost:9222"
else
    echo "✗ Chrome CDP tayyor emas"
    exit 1
fi

# CHROME_CDP_URL muhit o'zgaruvchisini o'rnatish
export CHROME_CDP_URL="http://127.0.0.1:9222"

# Botni ishga tushirish
echo "Botni ishga tushiryapman..."
exec python main.py