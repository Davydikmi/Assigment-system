# Student Work Submission System - Architecture & Implementation Details

## Architecture Overview

### Modular Structure

The application follows a clean architecture pattern with clear separation of concerns:

```
Request Flow:
Routes (endpoints) → Services (business logic) → Repositories (data access) → Database (persistence)
                                      ↓
                                 Blockchain (audit trail)
```

## Core Components

### 1. **Database Layer** (`database/__init__.py`)
- SQLite setup with SQLAlchemy
- Session management
- Dependency injection for DB access

### 2. **Models** (`models/`)
- **User**: Student and admin accounts
- **Submission**: Assignment submissions with file tracking

### 3. **Repositories** (`repositories/`)
- Data access objects (DAO pattern)
- CRUD operations abstraction
- Query methods for common operations

### 4. **Services** (`services/`)
- **AuthService**: Authentication, password hashing, JWT tokens
- **SubmissionService**: File upload handling, blockchain integration

### 5. **Schemas** (`schemas/`)
- Pydantic models for validation
- Request/response DTOs (Data Transfer Objects)

### 6. **Routes** (`routes/`)
- **auth.py**: User registration and login
- **submissions.py**: File upload and submission management
- **dashboard.py**: Statistics and analytics

### 7. **Blockchain** (`blockchain/`)
- **Block**: Individual blockchain blocks
- **BlockchainManager**: Manages the chain and mining

## Key Features Implementation

### Authentication System
```python
- Registration: Password hashed with bcrypt
- Login: Creates JWT token valid for 30 minutes
- Token: Used for subsequent requests
- Password: Never stored in plain text
```

### File Upload Process
```
1. User uploads file through form
2. File size validated (max 10MB)
3. File saved to student's folder
4. Submission record created in DB
5. Blockchain record added for audit trail
```

### Blockchain Implementation
```python
- Proof of Work: Adjustable difficulty mining
- Block Structure:
  - Index: Block number
  - Timestamp: When created
  - Data: Submission/grade information
  - Previous Hash: Link to previous block
  - Hash: Current block hash
  - Nonce: Mining attempts counter

- Mining: Finds hash starting with N zeros (difficulty based)
- Validation: Verifies all blocks and links
- Use Cases:
  - Submission immutability
  - Grade audit trail
  - Academic integrity verification
```

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR(50) UNIQUE,
    email VARCHAR(100) UNIQUE,
    hashed_password VARCHAR(255),
    full_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    is_admin BOOLEAN DEFAULT FALSE,
    created_at DATETIME,
    updated_at DATETIME
)
```

### Submissions Table
```sql
CREATE TABLE submissions (
    id INTEGER PRIMARY KEY,
    student_id INTEGER FOREIGN KEY,
    assignment_name VARCHAR(200),
    description TEXT,
    file_path VARCHAR(255),
    file_name VARCHAR(255),
    file_size INTEGER,
    submission_date DATETIME,
    grade FLOAT,
    feedback TEXT,
    is_graded BOOLEAN,
    blockchain_hash VARCHAR(255),
    created_at DATETIME,
    updated_at DATETIME
)
```

## Security Considerations

### Implemented
1. **Password Security**
   - Bcrypt hashing (10 rounds)
   - Salt generation automatic
   - Never stored in plain text

2. **Authentication**
   - JWT tokens with expiration
   - Token validation on requests
   - Session-based access control

3. **File Handling**
   - Size validation
   - Filename sanitization
   - Organized in student folders
   - Path traversal prevention

4. **Database**
   - SQL injection prevention (ORM used)
   - Foreign key constraints
   - Cascading deletes

### Recommendations for Production
1. Enable HTTPS/SSL
2. Restrict CORS to specific domains
3. Implement rate limiting
4. Add request logging
5. Use environment variables for secrets
6. Implement refresh tokens
7. Add file type validation
8. Enable database encryption

## API Response Structure

### Success Response
```json
{
    "id": 1,
    "username": "student1",
    "email": "student@example.com",
    "full_name": "John Doe",
    "is_active": true
}
```

### Error Response
```json
{
    "detail": "Username already registered"
}
```

## Frontend Integration

### Bootstrap 5 Components Used
- Navbar with responsive collapse
- Cards for content display
- Forms with validation
- Buttons with hover effects
- Modals for dialogs
- Tables for data display
- Alerts for notifications

### JavaScript Features
- Form submission handling
- Token management in localStorage
- API integration with fetch
- Dynamic stats loading
- File upload validation

## Performance Considerations

1. **Database**
   - Indexed username and email for fast lookup
   - Foreign key relationships optimized
   - Connection pooling

2. **Blockchain**
   - Mining difficulty adjustable
   - Chain validation on demand
   - Efficient hashing

3. **File Uploads**
   - Size limit prevents large transfers
   - Organized by student ID
   - Filesystem instead of DB storage

## Extension Points

### Adding New Features

1. **New Routes**
   - Create new file in `routes/`
   - Add router to `main.py`

2. **New Models**
   - Create model in `models/`
   - Create migration (if using Alembic)
   - Create repository methods

3. **New Services**
   - Add service class in `services/`
   - Implement business logic
   - Use in routes

4. **New Templates**
   - Create HTML in `templates/`
   - Use Bootstrap components
   - Add JavaScript functionality

## Environment Variables

```
SECRET_KEY: JWT signing key
DATABASE_URL: Database connection string
UPLOAD_FOLDER: Upload directory path
BLOCKCHAIN_DIFFICULTY: Mining difficulty (1-4 recommended)
ACCESS_TOKEN_EXPIRE_MINUTES: Token expiration time
MAX_UPLOAD_SIZE: Maximum file size in bytes
ALGORITHM: JWT algorithm (HS256 default)
```

## Deployment Options

1. **Docker**
   - Create Dockerfile
   - Use gunicorn as WSGI server
   - Mount volumes for uploads

2. **Cloud Platforms**
   - Azure App Service
   - AWS Lambda (with modifications)
   - Google Cloud Run
   - Heroku

3. **On-Premise**
   - Virtual machine with Linux/Windows
   - Nginx reverse proxy
   - Supervisor for process management
   - PostgreSQL for production DB

## Monitoring & Logging

Key endpoints for monitoring:
- `/health` - Application health status
- `/blockchain/info` - Blockchain state
- `/api/dashboard/stats` - System statistics

Recommendations:
- Use ELK stack for logging
- Set up APM with New Relic or Datadog
- Monitor database performance
- Track blockchain mining time

## Testing Strategy

### Unit Tests
- Service layer logic
- Utility functions
- Validation schemas

### Integration Tests
- Database operations
- API endpoints
- File uploads

### End-to-End Tests
- User registration and login
- Complete submission workflow
- Blockchain verification

---

**This comprehensive architecture provides a solid foundation for a production-grade assignment submission system.**
