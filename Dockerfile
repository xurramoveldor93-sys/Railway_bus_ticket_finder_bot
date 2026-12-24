# Server uchun (Render, VPS): bot va u ishlatadigan brauzer
FROM python:3.12-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PLAYWRIGHT_BROWSERS_PATH=/opt/brauzer \
    BROWSER_NAME=chromium \
    LIGHT=1 \
    DATA_DIR=/data

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
 && playwright install --with-deps --only-shell chromium

COPY *.py ./
RUN mkdir -p /data

CMD ["python", "bot.py"]
