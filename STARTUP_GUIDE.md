# Production Startup Guide

## Quick Start

### Using Shell Scripts (Linux/macOS)
```bash
chmod +x run.sh
./run.sh
```

### Using Batch File (Windows)
```cmd
run.bat
```

### Manual Startup

1. **Create Virtual Environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure Environment**
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. **Initialize Database**
```bash
python setup_db.py
```

5. **Verify Production Readiness**
```bash
python verify_production.py
```

6. **Run the Application**
```bash
uvicorn app.main:app --reload
```

## Environment Configuration

### Required Environment Variables

- **SECRET_KEY**: Generate with `python -c "import secrets; print(secrets.token_urlsafe(32))"`
- **DATABASE_URL**: SQLite by default, supports PostgreSQL, MySQL
- **ALLOWED_ORIGINS**: CORS origins (comma-separated)
- **DEBUG**: Set to "false" for production
- **HTTPS_ONLY**: Set to "true" for production

### Optional Environment Variables

- **HOST**: Server host (default: 0.0.0.0)
- **PORT**: Server port (default: 8000)
- **UPLOAD_FOLDER**: File upload directory
- **MAX_UPLOAD_SIZE**: Maximum upload size in bytes
- **SESSION_COOKIE_NAME**: Session cookie name

## Production Deployment

### Using Gunicorn (Recommended for Production)

```bash
pip install gunicorn

gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 60 \
  --access-logfile - \
  --error-logfile -
```

### Using Docker

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t assignment-system .
docker run -p 8000:8000 -e SECRET_KEY=your-secret-key assignment-system
```

### Using systemd (Linux)

Create `/etc/systemd/system/assignment-system.service`:

```ini
[Unit]
Description=Student Work Submission System
After=network.target

[Service]
User=www-data
WorkingDirectory=/path/to/app
Environment="PATH=/path/to/app/venv/bin"
ExecStart=/path/to/app/venv/bin/gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 127.0.0.1:8000

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable assignment-system
sudo systemctl start assignment-system
```

## Accessing the Application

- **Web Interface**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Default Credentials

After running `setup_db.py`, use these test accounts:

- **Teacher**: username: `teacher1`, password: `teacher123`
- **Student**: username: `student1`, password: `student123`

## Common Issues

### Issue: "ModuleNotFoundError: No module named 'app'"

**Solution**: Ensure you're running from the project root directory and your virtual environment is activated.

### Issue: "Database is locked"

**Solution**: SQLite has limitations with concurrent access. For production, use PostgreSQL or MySQL.

### Issue: 404 on file downloads

**Solution**: Check that file paths exist and file permissions are correct.

### Issue: CORS errors

**Solution**: Update `ALLOWED_ORIGINS` in `.env` to include your frontend domain.

## Database Management

### Reset Database

```bash
python setup_db.py --reset
```

### Create Sample Data

```bash
python setup_db.py --sample
```

### Backup Database

```bash
cp app.db app.db.backup
```

## Monitoring

### Enable Logging

Logging is configured in `app/main.py`. Logs include:
- Request/response times
- Authentication events
- Database operations
- Blockchain operations

### Health Check Endpoint

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "blockchain_valid": true,
  "chain_length": 1
}
```

## Security Considerations

1. **Always use HTTPS in production** (set `HTTPS_ONLY=true`)
2. **Generate a strong SECRET_KEY**
3. **Use environment variables for secrets**
4. **Enable CORS selectively** (restrict to known domains)
5. **Use a production-grade database** (PostgreSQL/MySQL)
6. **Implement rate limiting** for sensitive endpoints
7. **Enable CSRF protection** for form submissions
8. **Regular security updates** of dependencies
9. **Monitor file upload sizes** and types
10. **Backup database regularly**

## Performance Optimization

1. **Use Gunicorn with multiple workers** (4-8 workers recommended)
2. **Enable Uvicorn access logging** for monitoring
3. **Use PostgreSQL/MySQL** instead of SQLite
4. **Implement Redis** for caching (future enhancement)
5. **Use CDN** for static files
6. **Enable GZIP compression** in reverse proxy (Nginx/Apache)
7. **Monitor database connections**
8. **Regular database maintenance** (indexing, vacuuming)

## Troubleshooting

### View Application Logs

```bash
# Running with uvicorn
uvicorn app.main:app --reload --log-level info

# With gunicorn
gunicorn app.main:app --log-level info
```

### Run Verification Script

```bash
python verify_production.py
```

This checks:
- Python version
- Environment files
- Required directories
- Dependencies
- Database initialization
- App configuration

### Database Integrity Check

```python
python -c "
from app.database import engine
from sqlalchemy import inspect
inspector = inspect(engine)
print('Tables:', inspector.get_table_names())
"
```

## Support

For issues or questions, check:
1. The project documentation
2. FastAPI documentation: https://fastapi.tiangolo.com/
3. SQLAlchemy documentation: https://docs.sqlalchemy.org/
4. Uvicorn documentation: https://www.uvicorn.org/
