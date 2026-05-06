# Quick Start Guide

## Installation & Setup

```bash
# 1. Navigate to project
cd c:\Картинка\Проекты\Assigment-system

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Create .env file
copy .env.example .env

# 6. Run the application
python -m uvicorn app.main:app --reload
```

## Access Points

- **Web App**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## First Steps

1. **Register** as a new user at `/register`
2. **Login** with your credentials at `/login`
3. **Submit** assignments at `/submit`
4. **View** dashboard at `/dashboard`
5. **Check API** docs at `/docs`

## API Testing

### Register User
```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "student1",
    "email": "student@example.com",
    "password": "password123",
    "full_name": "John Doe"
  }'
```

### Login
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "student1",
    "password": "password123"
  }'
```

### Check Blockchain
```bash
curl "http://localhost:8000/blockchain/info"
```

## Key Files to Customize

- **config.py**: Application settings
- **main.py**: FastAPI configuration
- **models/**: Database schema
- **routes/**: API endpoints
- **templates/**: HTML pages
- **static/**: CSS & JavaScript

## Database Operations

```python
# Access database in Python shell
from app.database import SessionLocal
from app.models import User

db = SessionLocal()
users = db.query(User).all()
db.close()
```

## Development Tips

- Hot reload enabled with `--reload` flag
- Check logs for errors
- Use `/docs` for API testing
- Blockchain validates automatically
- Files uploaded to `app/uploads/<student_id>/`

## Common Issues

1. **Port in use**: Change port with `--port 8001`
2. **Module not found**: Run `pip install -r requirements.txt`
3. **Database error**: Delete `app.db` and restart
4. **Permission error**: Check file permissions in uploads folder
