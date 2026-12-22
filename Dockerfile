FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    AEGISNET_DB_PATH=/app/data/aegisnet.db \
    AEGISNET_TTL_SWEEP_SEC=15

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY config.py ./
COPY backend/ ./backend/
COPY data/ ./data/
COPY models/ ./models/
COPY federated/ ./federated/
COPY sdn/ ./sdn/
COPY evaluation/ ./evaluation/
COPY web/ ./web/

RUN mkdir -p /app/data /app/output

EXPOSE 8080

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8080"]
