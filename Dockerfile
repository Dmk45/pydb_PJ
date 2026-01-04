# Start with Python 3.11 slim image
FROM python:3.14-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements files
COPY database/api_requirements.txt /app/database_requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir -r /app/database_requirements.txt
RUN pip install --no-cache-dir uvicorn

# Copy source code
COPY database/ /app/database/
# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1

# Run FastAPI application
CMD ["python", "-m", "uvicorn", "database.control_api:app", "--host", "0.0.0.0", "--port", "8000"]
