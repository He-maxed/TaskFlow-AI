FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch \
    && pip install --no-cache-dir \
    "flask>=3.0,<3.2" \
    "fastai>=2.7.15" \
    "scikit-learn>=1.5,<1.7" \
    "pandas>=2.2,<2.3" \
    "python-dotenv>=1.0,<1.1" \
    "gunicorn>=22.0,<24.0"

COPY ml/ /app/ml/
COPY flask_ml_service/ /app/flask_ml_service/

RUN python -m ml.train --epochs 12

EXPOSE 5001

CMD ["gunicorn", "flask_ml_service.app:app", "--bind", "0.0.0.0:5001", "--workers", "1", "--timeout", "60"]
