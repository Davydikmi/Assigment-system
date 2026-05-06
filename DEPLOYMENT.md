# Deployment & Testing Guide

## Testing the Application

### 1. Manual Testing via Swagger UI
- Navigate to http://localhost:8000/docs
- Try each endpoint directly in the Swagger interface
- Test user registration and login
- Upload a file and verify submission
- Grade a submission
- Check blockchain

### 2. Command Line Testing (curl)

**Register User:**
```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d {
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpass123",
    "full_name": "Test User"
  }
```

**Login:**
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d {
    "username": "testuser",
    "password": "testpass123"
  }
```

**Check Blockchain:**
```bash
curl "http://localhost:8000/blockchain/info"
curl "http://localhost:8000/blockchain/chain"
```

**Get Dashboard Stats:**
```bash
curl "http://localhost:8000/api/dashboard/stats"
```

### 3. Testing with Postman

1. Create a new collection
2. Add requests for each endpoint
3. Store token in environment variable after login
4. Use token in Authorization header for protected routes

## Docker Deployment

### Dockerfile Example
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Build and Run with Docker
```bash
docker build -t assignment-system .
docker run -p 8000:8000 assignment-system
```

### Docker Compose Example
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=sqlite:///./app.db
      - SECRET_KEY=your-secret-key
    volumes:
      - ./app:/app/app
```

## Production Deployment

### Using Gunicorn
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app.main:app
```

### Using Nginx as Reverse Proxy
```nginx
server {
    listen 80;
    server_name example.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

### Azure Deployment

1. **Create App Service:**
```bash
az appservice plan create -n myplan -g myresourcegroup --sku B2
az webapp create -n myapp -g myresourcegroup --plan myplan --runtime "PYTHON|3.11"
```

2. **Deploy from Git:**
```bash
az webapp deployment source config-zip -n myapp -g myresourcegroup --src app.zip
```

### AWS Deployment (Elastic Beanstalk)

1. Create `.ebextensions/python.config`:
```yaml
option_settings:
  aws:elasticbeanstalk:container:python:
    WSGIPath: app.main:app
```

2. Deploy:
```bash
eb init -p python-3.11 myapp
eb create myenv
eb deploy
```

## Performance Optimization

### Database Optimization
- Add indexes on frequently queried columns
- Use connection pooling
- Consider PostgreSQL for production

### Caching
```python
from functools import lru_cache

@lru_cache(maxsize=128)
def get_user_stats(user_id):
    # Cached function
    pass
```

### Async Operations
```python
@app.get("/async-endpoint")
async def async_endpoint():
    # Long-running operation
    result = await some_async_operation()
    return result
```

## Monitoring & Logging

### Add Logging
```python
import logging

logger = logging.getLogger(__name__)

@app.post("/api/submissions/upload")
async def upload_submission(...):
    logger.info(f"Submission uploaded by student {student_id}")
```

### Application Monitoring Services
- **New Relic**: APM for Python
- **Datadog**: Complete monitoring
- **Sentry**: Error tracking

## Database Backup Strategy

### SQLite Backup
```bash
cp app.db app.db.backup
```

### PostgreSQL Backup (Production)
```bash
pg_dump -U postgres dbname > backup.sql
```

## Security Checklist

- [ ] Change SECRET_KEY before deployment
- [ ] Set DEBUG=False in production
- [ ] Use HTTPS/SSL certificates
- [ ] Configure CORS properly
- [ ] Implement rate limiting
- [ ] Enable database encryption
- [ ] Set up firewall rules
- [ ] Regular security updates
- [ ] Monitor for suspicious activity
- [ ] Implement audit logging

## Performance Benchmarks

### Expected Throughput (with sample data)
- User Registration: 100-200 req/sec
- User Login: 50-100 req/sec
- File Upload: 10-20 req/sec (10MB files)
- Blockchain Query: 1000+ req/sec
- Dashboard Stats: 500+ req/sec

### Load Testing with Apache Bench
```bash
ab -n 1000 -c 10 http://localhost:8000/health
```

### Load Testing with Locust
```python
from locust import HttpUser, task

class UserBehavior(HttpUser):
    @task
    def login(self):
        self.client.post("/api/auth/login", json={
            "username": "student1",
            "password": "student123"
        })
```

## Troubleshooting Production Issues

### High Memory Usage
- Check for memory leaks in services
- Implement proper connection cleanup
- Monitor database connections

### Database Lock Issues
- Increase connection pool size
- Check for long-running queries
- Use appropriate transaction isolation levels

### Slow File Uploads
- Check network connectivity
- Verify disk space availability
- Consider chunked uploads for large files

### Blockchain Mining Performance
- Adjust BLOCKCHAIN_DIFFICULTY in config
- Consider alternative consensus mechanisms
- Implement async mining if needed

## Scaling Recommendations

1. **Horizontal Scaling**
   - Load balancer (Nginx, Azure Load Balancer)
   - Multiple application instances
   - Shared database (PostgreSQL)

2. **Database Scaling**
   - Read replicas for query scaling
   - Connection pooling with PgBouncer
   - Sharding for large datasets

3. **File Storage Scaling**
   - Move to cloud storage (Azure Blob, S3)
   - CDN for static files
   - Archive old submissions

## Maintenance Tasks

### Weekly
- Monitor disk usage
- Check error logs
- Verify backups

### Monthly
- Database optimization
- Performance review
- Security updates

### Quarterly
- Full backup verification
- Disaster recovery testing
- Infrastructure review

---

**Ensure all security measures are in place before deploying to production.**
