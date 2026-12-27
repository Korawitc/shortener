# Dockerfile แบบ multi-stage ของแอปลิงก์สั้น
# build:  docker build -t shortener:ch04 .

# ===== stage 1: builder =====
FROM python:3.12-slim AS builder
RUN python -m venv /opt/venv
COPY requirements.txt .
RUN /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# ===== stage 2: runtime (image ที่ได้จริง) =====
FROM python:3.12-slim

# ไม่เขียนไฟล์ .pyc, พิมพ์ log ออก stdout ทันที และให้หา uvicorn ใน venv เจอ
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"
ENV DATABASE_PATH=/app/data/links.db
RUN useradd --create-home --uid 10001 app \
    && mkdir -p /app/data \
    && chown app:app /app/data
WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY app/ ./app/
USER app
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=2)"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
