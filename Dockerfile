# Server uchun (Render, VPS): bot va u ishlatadigan brauzer
FROM python:3.12-slim-bookworm

# TZ: server soati ham Toshkent vaqti (UTC+5). Bot vaqtni o'zi ham shu bo'yicha hisoblaydi, bu esa tizim va kutubxonalar uchun
ENV TZ=Asia/Tashkent \
    PYTHONUNBUFFERED=1 \
    MALLOC_ARENA_MAX=2 \
    PLAYWRIGHT_BROWSERS_PATH=/opt/brauzer \
    BROWSER_NAME=chromium \
    LIGHT=1 \
    BACKUP=1 \
    DATA_DIR=/data

WORKDIR /app
COPY requirements.txt .
# libatomic1 Playwright ichidagi node'ga kerak, "slim" tizimda u yo'q
RUN apt-get update \
 && apt-get install -y --no-install-recommends libatomic1 libstdc++6 tzdata \
 && pip install --no-cache-dir --root-user-action=ignore -r requirements.txt \
 && playwright install --with-deps --only-shell chromium \
 && rm -rf /var/lib/apt/lists/*

COPY *.py ./
RUN mkdir -p /data

CMD ["python", "bot.py"]
