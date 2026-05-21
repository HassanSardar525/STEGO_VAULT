FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install -r /app/backend/requirements.txt

COPY backend /app/backend
COPY frontend /app/frontend

ENV PYTHONPATH=/app/backend \
    FRONTEND_DIR=/app/frontend \
    KEYS_FILE=/app/data/keys.json

RUN mkdir -p /app/data

EXPOSE 5000

CMD ["gunicorn", "--chdir", "/app/backend", "--bind", "0.0.0.0:5000", \
     "--workers", "2", "--threads", "4", "--timeout", "60", \
     "api.app:create_app()"]
