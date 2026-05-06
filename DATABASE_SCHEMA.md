# Database Schema Documentation

## Overview

The Student Work Submission System uses SQLAlchemy ORM with SQLite database. The schema includes 4 main tables with proper relationships and constraints.

## Tables

### 1. users

**Purpose:** Store user information with role-based access control

**Columns:**
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Unique user identifier |
| username | String(50) | UNIQUE, NOT NULL, INDEX | User login name |
| email | String(100) | UNIQUE, NOT NULL | User email address |
| hashed_password | String(255) | NOT NULL | Bcrypt hashed password |
| role | Enum(STUDENT/TEACHER) | NOT NULL | User role for access control |
| created_at | DateTime | NOT NULL, DEFAULT(UTC_NOW) | Account creation timestamp |
| updated_at | DateTime | NOT NULL, DEFAULT(UTC_NOW) | Last update timestamp |

**Indexes:**
- idx_user_username - For fast username lookups
- idx_user_email - For fast email lookups
- idx_user_role - For filtering by role

**Relationships:**
- Has many `assignments` (created_by) - Teacher-created assignments
- Has many `submissions` (student_id) - Student submissions

---

### 2. assignments

**Purpose:** Store assignment information created by teachers

**Columns:**
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Unique assignment ID |
| title | String(255) | NOT NULL | Assignment title |
| description | Text | NULL | Detailed assignment description |
| deadline | DateTime | NOT NULL | Submission deadline |
| allow_resubmit | Boolean | NOT NULL, DEFAULT(False) | Allow student resubmissions |
| created_by | Integer | NOT NULL, FK(users.id) | Teacher who created assignment |
| created_at | DateTime | NOT NULL, DEFAULT(UTC_NOW) | Assignment creation time |
| updated_at | DateTime | NOT NULL, DEFAULT(UTC_NOW) | Last update timestamp |

**Indexes:**
- idx_assignment_teacher - For filtering assignments by teacher

**Foreign Keys:**
- created_by → users.id (CASCADE DELETE)

**Relationships:**
- Belongs to `users` (as teacher)
- Has many `submissions`

---

### 3. submissions

**Purpose:** Store student work submissions with versioning and blockchain tracking

**Columns:**
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Unique submission ID |
| assignment_id | Integer | NOT NULL, FK(assignments.id) | Reference to assignment |
| student_id | Integer | NOT NULL, FK(users.id) | Student who submitted |
| version | Integer | NOT NULL, DEFAULT(1) | Submission version number |
| file_name | String(255) | NOT NULL | Original filename |
| file_path | String(255) | NOT NULL | Storage path on server |
| file_hash | String(64) | NULL | SHA-256 hash of file |
| status | Enum(SUBMITTED/LATE/GRADED/DELETED) | NOT NULL, DEFAULT(SUBMITTED) | Current submission status |
| grade | Float | NULL | Numeric grade (0-100) |
| blockchain_block_index | Integer | NULL | Index of blockchain block |
| created_at | DateTime | NOT NULL, DEFAULT(UTC_NOW) | Submission timestamp |
| updated_at | DateTime | NOT NULL, DEFAULT(UTC_NOW) | Last update timestamp |

**Enums:**
```
SubmissionStatus:
  - SUBMITTED: Initial submission
  - LATE: Submitted after deadline
  - GRADED: Teacher has graded submission
  - DELETED: Marked as deleted (soft delete)
```

**Indexes:**
- idx_submission_assignment - For filtering by assignment
- idx_submission_student - For student's submissions
- idx_submission_status - For filtering by status

**Foreign Keys:**
- assignment_id → assignments.id (CASCADE DELETE)
- student_id → users.id (CASCADE DELETE)

**Relationships:**
- Belongs to `assignments`
- Belongs to `users` (as student)
- Has many `blockchain_logs`

---

### 4. blockchain_logs

**Purpose:** Immutable audit trail of all blockchain operations

**Columns:**
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Log entry ID |
| submission_id | Integer | NOT NULL, FK(submissions.id) | Reference submission |
| action | String(50) | NOT NULL | Action type (SUBMITTED, GRADED, etc.) |
| block_index | Integer | NOT NULL | Blockchain block index |
| block_hash | String(64) | NOT NULL, INDEX | SHA-256 block hash |
| metadata | Text | NULL | JSON metadata of the action |
| created_at | DateTime | NOT NULL, DEFAULT(UTC_NOW) | Log creation timestamp |

**Indexes:**
- idx_blockchain_log_submission - For querying logs by submission
- idx_blockchain_log_block_hash - For verification by block hash

**Foreign Keys:**
- submission_id → submissions.id (CASCADE DELETE)

**Relationships:**
- Belongs to `submissions`

---

## Relationships

### Entity Relationship Diagram

```
users (TEACHER/STUDENT)
  ├── assignments (created_by) [1:N]
  │    └── submissions [1:N]
  │         └── blockchain_logs [1:N]
  │
  └── submissions (student_id) [1:N]
       └── blockchain_logs [1:N]
```

### Relationship Details

#### User → Assignments
- Type: One-to-Many
- Foreign Key: assignments.created_by → users.id
- Cascade: DELETE
- Only TEACHER role users create assignments

#### User → Submissions (Student)
- Type: One-to-Many
- Foreign Key: submissions.student_id → users.id
- Cascade: DELETE
- Represents all submissions by a student

#### Assignment → Submissions
- Type: One-to-Many
- Foreign Key: submissions.assignment_id → assignments.id
- Cascade: DELETE
- All submissions related to an assignment

#### Submission → BlockchainLogs
- Type: One-to-Many
- Foreign Key: blockchain_logs.submission_id → submissions.id
- Cascade: DELETE
- Complete audit trail for submission

---

## Constraints & Validations

### Unique Constraints
- users.username - Must be unique
- users.email - Must be unique

### Not Null Constraints
All critical fields are NOT NULL except:
- assignments.description (optional)
- submissions.file_hash (set after upload)
- submissions.grade (set after grading)
- submissions.blockchain_block_index (set when added to blockchain)
- blockchain_logs.metadata (optional metadata storage)

### Foreign Key Constraints
- All foreign keys have CASCADE DELETE enabled
- Ensures referential integrity
- Automatic cleanup of related records

---

## Enumerations

### UserRole
```
STUDENT = "STUDENT"     # Can submit assignments
TEACHER = "TEACHER"     # Can create assignments and grade
```

### SubmissionStatus
```
SUBMITTED = "SUBMITTED"    # Initial state after upload
LATE = "LATE"              # Submitted after deadline
GRADED = "GRADED"          # Teacher has graded
DELETED = "DELETED"        # Soft delete marker
```

---

## Query Patterns

### Common Queries

#### Get all assignments for a teacher
```python
db.query(Assignment).filter(Assignment.created_by == teacher_id).all()
```

#### Get latest submission by student for assignment
```python
db.query(Submission).filter(
    Submission.assignment_id == assignment_id,
    Submission.student_id == student_id
).order_by(Submission.version.desc()).first()
```

#### Get all submissions for grading
```python
db.query(Submission).filter(
    Submission.status == SubmissionStatus.SUBMITTED
).all()
```

#### Get blockchain audit trail for submission
```python
db.query(BlockchainLog).filter(
    BlockchainLog.submission_id == submission_id
).order_by(BlockchainLog.created_at).all()
```

#### Get submissions by status
```python
db.query(Submission).filter(
    Submission.status == SubmissionStatus.GRADED
).all()
```

---

## Database Initialization

### Using setup_db.py

```bash
# Initialize with sample data
python setup_db.py reset

# Initialize only
python setup_db.py init

# Create sample data only
python setup_db.py sample

# Create indexes only
python setup_db.py indexes

# Show schema information
python setup_db.py schema
```

### Sample Data Created

When running with sample data, the following is created:
- 2 Teachers (teacher1, teacher2)
- 5 Students (student1-student5)
- 3 Assignments
- 6 Submissions
- Various BlockchainLog entries

Default Credentials:
- Teachers: teacher1/teacher2, Password: teacher123
- Students: student1-student5, Password: student123

---

## Indexing Strategy

### Performance Indexes
All frequently queried fields are indexed:

| Table | Index | Purpose |
|-------|-------|---------|
| users | username | Fast login lookups |
| users | email | Email verification |
| users | role | Filter by role |
| assignments | created_by | Teacher's assignments |
| submissions | assignment_id | Assignment submissions |
| submissions | student_id | Student's work |
| submissions | status | Status filtering |
| blockchain_logs | submission_id | Audit trail |
| blockchain_logs | block_hash | Verification |

### Index Creation
Automatically created during database setup. To recreate:
```bash
python setup_db.py indexes
```

---

## Data Integrity

### Cascading Deletes
- Deleting a User cascades to their assignments and submissions
- Deleting an Assignment cascades to all submissions
- Deleting a Submission cascades to all blockchain logs

### Referential Integrity
- Foreign key constraints prevent orphaned records
- Cannot create submissions for non-existent assignments
- Cannot reference non-existent users or assignments

### Audit Trail
- BlockchainLog provides immutable record of changes
- All submissions recorded with timestamp
- Blockchain verification ensures data integrity

---

## Migration & Backup

### Database File
- Location: `app.db` (SQLite)
- Size: Usually < 10MB with normal usage
- Backup: Simple file copy

### Backup Command (Linux/Mac)
```bash
cp app.db app.db.backup
```

### Backup Command (Windows)
```cmd
copy app.db app.db.backup
```

### Schema Export
```bash
# Using sqlite3
sqlite3 app.db ".schema" > schema.sql

# Or with SQLAlchemy
python -c "from app.database import Base; print(Base.metadata.create_all.__doc__)"
```

---

## Future Extensions

### Potential Columns to Add
- submissions.feedback (teacher feedback)
- submissions.plagiarism_score (if integration with plagiarism detection)
- users.department (for organization)
- assignments.rubric (detailed grading criteria)
- submissions.peer_reviews (for peer grading)

### Potential Tables to Add
- grade_rubric - Detailed grading criteria
- notifications - User notifications
- audit_log - General audit trail
- file_metadata - Extended file information

---

## Performance Considerations

### Query Optimization
1. Use indexed fields in WHERE clauses
2. Eager load relationships when needed
3. Limit result sets with pagination
4. Use count() sparingly on large tables

### Database Optimization
1. Regular index analysis
2. Vacuuming (SQLite maintenance)
3. Archive old submissions periodically
4. Consider migration to PostgreSQL for production

### Connection Pooling
SQLAlchemy handles connection pooling automatically:
```python
# Pre-configured in database/__init__.py
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
```

---

**Last Updated:** May 2026
**Version:** 1.0
**Status:** Production Ready
