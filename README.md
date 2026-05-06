# Student Work Submission System with Blockchain

A modern FastAPI web application for secure student assignment submissions with blockchain verification.

## 🚀 Features

- **FastAPI Framework**: Modern, fast, and easy to use Python web framework
- **SQLite Database**: Lightweight database with SQLAlchemy ORM
- **User Authentication**: Secure user registration and login with JWT tokens
- **File Uploads**: Support for student work file submissions
- **Blockchain Technology**: All submissions are recorded on a blockchain for verification
- **Bootstrap 5 UI**: Modern, responsive user interface
- **Admin Dashboard**: View statistics and manage submissions
- **Modular Architecture**: Clean separation of concerns with repositories, services, and routers

## 📁 Project Structure

```
app/
├── main.py                 # FastAPI application entry point
├── config.py              # Configuration settings
├── database/              # Database setup and initialization
├── models/                # SQLAlchemy ORM models
│   ├── user.py           # User model
│   └── submission.py      # Submission model
├── repositories/          # Data access layer
│   ├── user_repository.py
│   └── submission_repository.py
├── schemas/              # Pydantic schemas for validation
│   ├── user.py
│   └── submission.py
├── services/             # Business logic layer
│   ├── auth_service.py   # Authentication logic
│   └── submission_service.py
├── routes/               # API endpoints
│   ├── auth.py          # Authentication routes
│   ├── submissions.py    # Submission routes
│   └── dashboard.py      # Dashboard routes
├── blockchain/           # Blockchain implementation
│   ├── block.py         # Block class
│   └── chain.py         # Blockchain manager
├── templates/            # Jinja2 HTML templates
├── static/              # Static files (CSS, JS)
│   ├── css/
│   └── js/
└── uploads/             # User uploaded files

```

## 🛠️ Installation

1. **Clone or create the project directory:**
```bash
cd c:\Картинка\Проекты\Assigment-system
```

2. **Create a virtual environment:**
```bash
python -m venv venv
venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Create environment file:**
```bash
copy .env.example .env
```

5. **Update `.env` file with your settings (optional):**
```
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///./app.db
BLOCKCHAIN_DIFFICULTY=2
```

## 🚀 Running the Application

1. **Start the development server:**
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

2. **Access the application:**
- Web Interface: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Alternative API Docs: http://localhost:8000/redoc

## 📚 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/users` - List all users

### Submissions
- `POST /api/submissions/upload` - Upload assignment
- `GET /api/submissions/submissions/{submission_id}` - Get submission
- `GET /api/submissions/student/{student_id}` - Get student submissions
- `GET /api/submissions/all` - Get all submissions
- `PUT /api/submissions/submissions/{submission_id}/grade` - Grade submission
- `DELETE /api/submissions/submissions/{submission_id}` - Delete submission

### Dashboard
- `GET /api/dashboard/stats` - Get dashboard statistics
- `GET /api/dashboard/blockchain-stats` - Get blockchain stats

### Blockchain
- `GET /health` - Health check
- `GET /blockchain/info` - Blockchain information
- `GET /blockchain/chain` - Full blockchain data

## 🔐 Authentication

The system uses JWT (JSON Web Tokens) for authentication:
- Tokens are issued after successful login
- Include token in request headers: `Authorization: Bearer <token>`
- Tokens expire after 30 minutes (configurable)

## ⛓️ Blockchain Features

- **Proof of Work**: Uses adjustable difficulty mining
- **Immutable Records**: All submissions are permanently recorded
- **Chain Validation**: Verify blockchain integrity at any time
- **Block Hashing**: SHA-256 cryptographic hashing
- **Transaction Log**: Complete audit trail of all submissions and grades

## 🗄️ Database Models

### User Model
- id, username, email, hashed_password, full_name, is_active, is_admin, created_at, updated_at

### Submission Model
- id, student_id, assignment_name, description, file_path, file_name, file_size, submission_date, grade, feedback, is_graded, blockchain_hash, created_at, updated_at

## 🎨 UI Features

- **Bootstrap 5**: Modern responsive design
- **Responsive Layout**: Works on desktop, tablet, and mobile
- **Dark Navigation**: Professional navbar
- **Card Components**: Organized content display
- **Form Validation**: Client and server-side validation
- **Dashboard Cards**: Statistics and metrics display

## 🔒 Security Features

- Password hashing with bcrypt
- JWT token authentication
- File size validation
- SQL injection prevention via ORM
- CORS middleware configured
- Secure password storage

## 📝 Development Notes

- Database is automatically initialized on startup
- Files are organized by student ID in uploads folder
- Duplicate filenames are handled automatically
- All timestamps are in UTC
- Blockchain difficulty can be adjusted in config

## 🐛 Troubleshooting

**Port already in use:**
```bash
python -m uvicorn app.main:app --port 8001
```

**Database lock error:**
- Delete `app.db` and restart (will create new clean database)

**Module not found:**
- Ensure all dependencies are installed: `pip install -r requirements.txt`

**CORS errors:**
- CORS is configured to allow all origins (change in production)

## 📦 Dependencies

See `requirements.txt` for complete list. Key dependencies:
- fastapi - Web framework
- sqlalchemy - ORM
- pydantic - Data validation
- passlib - Password hashing
- pyjwt - JWT tokens
- jinja2 - Templates

## 🚀 Production Deployment

Before deploying to production:

1. Change `SECRET_KEY` in `.env`
2. Set `DATABASE_URL` to production database
3. Disable debug mode
4. Configure CORS properly
5. Use a production WSGI server (Gunicorn, etc.)
6. Set up SSL/TLS certificates
7. Configure proper logging
8. Set up monitoring and backups

Example production run:
```bash
gunicorn -w 4 -b 0.0.0.0:8000 app.main:app
```

## 📄 License

This project is provided as-is for educational purposes.

## 👨‍💻 Author

Created as a comprehensive FastAPI starter project.

---

**Happy Coding! 🎓**
