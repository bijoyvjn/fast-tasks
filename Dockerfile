FROM python:3.12-slim

WORKDIR /code

# Stops Python from creating .pyc files and shows print/logs immediately
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Copy & install requirements FIRST so Docker caches this slow step
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy your project code
COPY . .

# --host 0.0.0.0 is REQUIRED in Docker so your browser can reach it
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]