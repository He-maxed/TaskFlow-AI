FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/django_backend:/app

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    "Django>=5.0,<5.2" \
    "djangorestframework>=3.15,<3.16" \
    "psycopg[binary]>=3.2,<3.3" \
    "python-dotenv>=1.0,<1.1" \
    "requests>=2.32,<2.33" \
    "gunicorn>=22.0,<24.0" \
    "whitenoise>=6.7,<7.0"

COPY django_backend/ /app/django_backend/

WORKDIR /app/django_backend
RUN python manage.py collectstatic --noinput

EXPOSE 8000

CMD ["sh", "-c", "python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 2"]
