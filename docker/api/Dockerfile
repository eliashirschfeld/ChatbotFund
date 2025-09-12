FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_DEFAULT_TIMEOUT=120

# Add a few retries to apt; helps on flaky networks
RUN apt-get update && apt-get install -y --no-install-recommends     build-essential     libgomp1     poppler-utils     && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Upgrade tooling first
RUN python -m pip install --no-cache-dir --upgrade pip setuptools wheel

COPY docker/api/requirements.txt /app/requirements.txt

# Use plain pip install without BuildKit cache mounts; add longer timeout to reduce EOF issues
RUN pip install --no-cache-dir --default-timeout=180 -r /app/requirements.txt

# Copy source
COPY app /app/app
COPY tests /app/tests
COPY README.md /app/README.md
COPY .env.example /app/.env.example
