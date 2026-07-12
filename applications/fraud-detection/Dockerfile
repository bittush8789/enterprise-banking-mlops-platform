# Production-grade Dockerfile for Fraud Detection Service
FROM python:3.10-slim

# Set system variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    APP_HOME=/app

WORKDIR $APP_HOME

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Set permissions
RUN chown -R 10001:10001 $APP_HOME
USER 10001

EXPOSE 8000

# Run API endpoint using uvicorn
ENTRYPOINT ["uvicorn", "inference.predict:app", "--host", "0.0.0.0", "--port", "8000"]
