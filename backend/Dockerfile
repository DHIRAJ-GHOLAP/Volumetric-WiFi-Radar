FROM python:3.13-slim

WORKDIR /app

# Ensure we have required system dependencies for matplotlib and numpy
RUN apt-get update && apt-get install -y \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

# Execute server
CMD ["python", "app.py"]
