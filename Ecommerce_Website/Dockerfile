FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

# System libraries needed for psycopg2, Pillow, and OpenCV
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu && pip install --no-cache-dir -r requirements.txt

RUN apt-get update && apt-get install -y --no-install-recommends libgl1 && rm -rf /var/lib/apt/lists/*
COPY . .

# Collect static files for WhiteNoise
RUN python manage.py collectstatic --noinput

# Cloud Run injects $PORT (8080 by default).
# Download best.pt from Hugging Face if missing, then start Gunicorn.
CMD ["sh", "-c", "mkdir -p models && if [ ! -f models/best.pt ] && [ -n \"$MODEL_URL\" ]; then curl -L -o models/best.pt \"$MODEL_URL\"; fi && gunicorn Neural_Networks.wsgi:application --bind 0.0.0.0:${PORT:-8080} --workers 1 --threads 4 --timeout 120"]