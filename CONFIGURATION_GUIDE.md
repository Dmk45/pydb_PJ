# Database Control API - Configuration & Advanced Guide

## Configuration Overview

The Database Control API can be configured for different environments and use cases.

## Docker Configuration

### docker-compose.yml Customization

```yaml
version: '3.8'

services:
  database-control-api:
    # Build configuration
    build:
      context: .
      dockerfile: Dockerfile
    
    # Container naming
    container_name: database-control-api
    
    # Port mapping - change 8000 to desired port
    ports:
      - "8000:8000"  # Format: host:container
    
    # Environment variables
    environment:
      - PYTHONUNBUFFERED=1
      - PYTHONPATH=/app
      - APP_ENV=production  # Add custom vars
      - DEBUG=false
    
    # Volume mounts for persistence
    volumes:
      - ./database:/app/database
      - ./src:/app/src
      - ./data:/app/data  # Data storage
      - ./logs:/app/logs  # Logs directory
    
    # Health check configuration
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 5s
    
    # Restart policy
    restart: unless-stopped
    
    # Resource limits
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G
    
    # Network configuration
    networks:
      - botwork-network
    
    # Additional environment
    stdin_open: true
    tty: true

# Network definition
networks:
  botwork-network:
    driver: bridge
```

### Using Environment Variables

Create a `.env` file:

```env
# Database Configuration
DATABASE_POOL_SIZE=20
DATABASE_MAX_CONNECTIONS=100

# API Configuration
API_DEBUG=False
API_LOG_LEVEL=INFO
API_WORKERS=4

# CORS Settings
CORS_ORIGINS=http://localhost:3000,https://yourdomain.com
CORS_CREDENTIALS=true

# Authentication (when implemented)
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
```

Load in docker-compose.yml:

```yaml
env_file:
  - .env
```

## FastAPI Configuration

### Modify control_api.py for Production

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

load_dotenv()

# Configure CORS based on environment
ALLOWED_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://localhost:8000"
).split(",")

CORS_CONFIG = {
    "allow_origins": ALLOWED_ORIGINS,
    "allow_credentials": os.getenv("CORS_CREDENTIALS", "true").lower() == "true",
    "allow_methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    "allow_headers": ["*"],
}

# Add middleware with custom config
app.add_middleware(CORSMiddleware, **CORS_CONFIG)

# Configure logging
import logging
log_level = os.getenv("API_LOG_LEVEL", "INFO")
logging.basicConfig(level=log_level)
logger = logging.getLogger(__name__)
```

## Docker File Optimization

### Multi-stage Build for Production

```dockerfile
# Build stage
FROM python:3.11-slim as builder

WORKDIR /app
RUN apt-get update && apt-get install -y gcc && rm -rf /var/lib/apt/lists/*

COPY database/requirements.txt src/requirements.txt ./
RUN pip install --user --no-cache-dir -r database/requirements.txt
RUN pip install --user --no-cache-dir -r src/requirements.txt
RUN pip install --user --no-cache-dir uvicorn

# Runtime stage
FROM python:3.11-slim

WORKDIR /app
COPY --from=builder /root/.local /root/.local

ENV PATH=/root/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1

COPY database/ /app/database/
COPY src/ /app/src/

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1

CMD ["uvicorn", "database.control_api:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

## Advanced Deployment Scenarios

### Kubernetes Deployment

Create `k8s-deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: database-control-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: database-control-api
  template:
    metadata:
      labels:
        app: database-control-api
    spec:
      containers:
      - name: api
        image: database-control-api:latest
        ports:
        - containerPort: 8000
        env:
        - name: PYTHONUNBUFFERED
          value: "1"
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5

---
apiVersion: v1
kind: Service
metadata:
  name: database-control-api
spec:
  selector:
    app: database-control-api
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

Deploy with:
```bash
kubectl apply -f k8s-deployment.yaml
```

### AWS ECS Task Definition

```json
{
  "family": "database-control-api",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "database-control-api",
      "image": "database-control-api:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "hostPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "PYTHONUNBUFFERED",
          "value": "1"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/database-control-api",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

## Performance Tuning

### Uvicorn Configuration

Modify the startup command:

```bash
# More workers for high concurrency
uvicorn database.control_api:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --loop uvloop \
  --http httptools

# With access logs
uvicorn database.control_api:app \
  --host 0.0.0.0 \
  --port 8000 \
  --access-log \
  --log-level info
```

### Database Optimization

For in-memory tables:
```python
# In control_api.py
from functools import lru_cache

@lru_cache(maxsize=128)
def get_table_info(table_name: str):
    """Cached table info retrieval"""
    if table_name not in TABLES:
        raise ValueError(f"Table {table_name} not found")
    return TABLES[table_name]
```

## Monitoring & Logging

### Add Prometheus Metrics

```python
from prometheus_client import Counter, Histogram, generate_latest

request_count = Counter('api_requests_total', 'Total API requests', ['method', 'endpoint'])
request_duration = Histogram('api_request_duration_seconds', 'API request duration')

@app.middleware("http")
async def metrics_middleware(request, call_next):
    with request_duration.time():
        response = await call_next(request)
    request_count.labels(method=request.method, endpoint=request.url.path).inc()
    return response

@app.get("/metrics")
async def metrics():
    return generate_latest()
```

### Structured Logging

```python
import logging
import json

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_dict = {
            'timestamp': self.formatTime(record),
            'level': record.levelname,
            'message': record.getMessage(),
            'logger': record.name
        }
        return json.dumps(log_dict)

handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logging.getLogger().addHandler(handler)
```

## Security Hardening

### HTTPS Configuration

```yaml
services:
  database-control-api:
    ports:
      - "443:8000"
    volumes:
      - ./certs:/app/certs
```

Run with SSL:
```bash
uvicorn database.control_api:app \
  --ssl-keyfile=/app/certs/key.pem \
  --ssl-certfile=/app/certs/cert.pem
```

### Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/tables/create")
@limiter.limit("10/minute")
async def create_table(request: Request, table_req: TableCreateRequest):
    # Implementation
    pass
```

### Authentication Example

```python
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

security = HTTPBearer()

async def verify_token(credentials = Depends(security)):
    if not validate_token(credentials.credentials):
        raise HTTPException(status_code=401, detail="Invalid token")
    return credentials

@app.post("/api/tables/create")
async def create_table(
    request: TableCreateRequest,
    token = Depends(verify_token)
):
    # Implementation
    pass
```

## Backup & Recovery

### Automated Backups

Create `backup.py`:

```python
import os
import shutil
from datetime import datetime

def backup_database():
    """Backup all saved tables"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = f"/app/backups/backup_{timestamp}"
    
    if os.path.exists("/app/data"):
        shutil.copytree("/app/data", backup_dir)
        print(f"Backup created: {backup_dir}")

# Schedule with cron or APScheduler
from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()
scheduler.add_job(backup_database, 'interval', hours=1)
scheduler.start()
```

## Testing

### Unit Tests

Create `tests/test_api.py`:

```python
from fastapi.testclient import TestClient
from database.control_api import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_create_table():
    response = client.post("/api/tables/create", json={
        "name": "test_table",
        "col_schema": {"id": "int", "name": "str"},
        "rows": ["row1", "row2"]
    })
    assert response.status_code == 200
    assert response.json()["success"] == True
```

Run tests:
```bash
pytest tests/ -v
```

## Troubleshooting Checklist

- [ ] Docker daemon is running
- [ ] Port 8000 is available
- [ ] Volume paths exist and have correct permissions
- [ ] Dependencies are installed correctly
- [ ] Network connectivity is working
- [ ] Firewall allows port 8000
- [ ] Environment variables are set correctly
- [ ] Logs show no errors: `docker-compose logs`

## Additional Resources

- FastAPI Docs: https://fastapi.tiangolo.com/
- Uvicorn Docs: https://www.uvicorn.org/
- Docker Compose Reference: https://docs.docker.com/compose/
- Kubernetes Docs: https://kubernetes.io/docs/

## Next Steps

1. Deploy to your preferred environment
2. Set up monitoring and logging
3. Configure automated backups
4. Implement security measures
5. Load test your deployment

For more information, see:
- [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
- [STARTUP_GUIDE.md](STARTUP_GUIDE.md)
