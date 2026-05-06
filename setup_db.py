"""
Database Setup Helper Script

Run this script to:
1. Initialize the database with all tables
2. Create sample data for testing
3. Reset the database
"""

import sys
import os
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import init_db, SessionLocal, Base, engine
from app.models import User, UserRole, Assignment, Submission, SubmissionStatus, BlockchainLog
from app.services import AuthService

def reset_database():
    """Drop all tables and recreate them"""
    print("Resetting database...")
    Base.metadata.drop_all(bind=engine)
    print("✓ All tables dropped")

def initialize_database():
    """Initialize database with tables"""
    print("Initializing database...")
    init_db()
    print("✓ Database initialized")

def create_sample_data():
    """Create sample data for testing"""
    db = SessionLocal()
    
    try:
        # Check if data already exists
        user_count = db.query(User).count()
        if user_count > 0:
            print("Sample data already exists. Skipping creation.")
            return
        
        print("Creating sample data...")
        
        # Create teacher users
        teacher1_password = AuthService.hash_password("teacher123")
        teacher1 = User(
            username="teacher1",
            email="teacher1@example.com",
            hashed_password=teacher1_password,
            role=UserRole.TEACHER
        )
        db.add(teacher1)
        
        teacher2_password = AuthService.hash_password("teacher123")
        teacher2 = User(
            username="teacher2",
            email="teacher2@example.com",
            hashed_password=teacher2_password,
            role=UserRole.TEACHER
        )
        db.add(teacher2)
        
        # Create student users
        students = []
        for i in range(1, 6):
            student_password = AuthService.hash_password("student123")
            student = User(
                username=f"student{i}",
                email=f"student{i}@example.com",
                hashed_password=student_password,
                role=UserRole.STUDENT
            )
            db.add(student)
            students.append(student)
        
        db.flush()  # Flush to get IDs without committing yet
        
        # Create assignments
        now = datetime.utcnow()
        assignment1 = Assignment(
            title="Python Basics",
            description="Learn the fundamentals of Python programming",
            deadline=now + timedelta(days=7),
            created_by=teacher1.id,
            allow_resubmit=True
        )
        db.add(assignment1)
        
        assignment2 = Assignment(
            title="Data Structures",
            description="Understand lists, dictionaries, and tuples",
            deadline=now + timedelta(days=14),
            created_by=teacher1.id,
            allow_resubmit=False
        )
        db.add(assignment2)
        
        assignment3 = Assignment(
            title="Web Development",
            description="Build a simple web application",
            deadline=now + timedelta(days=21),
            created_by=teacher2.id,
            allow_resubmit=True
        )
        db.add(assignment3)
        
        db.flush()
        
        # Create submissions
        for i, student in enumerate(students[:3], 1):
            submission = Submission(
                assignment_id=assignment1.id,
                student_id=student.id,
                version=1,
                file_name=f"python_basics_{i}.py",
                file_path=f"uploads/{student.id}/python_basics_{i}.py",
                file_hash=f"hash_{i}_v1",
                status=SubmissionStatus.SUBMITTED if i % 2 == 0 else SubmissionStatus.GRADED,
                grade=85.5 if i % 2 != 0 else None
            )
            db.add(submission)
        
        for i, student in enumerate(students[1:4], 1):
            submission = Submission(
                assignment_id=assignment2.id,
                student_id=student.id,
                version=1,
                file_name=f"data_structures_{i}.py",
                file_path=f"uploads/{student.id}/data_structures_{i}.py",
                file_hash=f"hash_{i}_a2_v1",
                status=SubmissionStatus.LATE,
                grade=None
            )
            db.add(submission)
        
        db.commit()
        
        print("✓ Sample data created successfully!")
        print(f"  - Teachers: 2 (teacher1, teacher2)")
        print(f"  - Students: 5 (student1-student5)")
        print(f"  - Assignments: 3")
        print(f"  - Submissions: 6")
        print("\nDefault credentials:")
        print("  Teachers: username: teacher1/teacher2, password: teacher123")
        print("  Students: username: student1-student5, password: student123")
        
    except Exception as e:
        print(f"✗ Error creating sample data: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
    finally:
        db.close()

def create_indexes():
    """Create database indexes for better performance"""
    print("Creating database indexes...")
    try:
        from sqlalchemy import text
        db = SessionLocal()
        
        # Create indexes on frequently queried columns
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_user_username ON users(username);",
            "CREATE INDEX IF NOT EXISTS idx_user_email ON users(email);",
            "CREATE INDEX IF NOT EXISTS idx_user_role ON users(role);",
            "CREATE INDEX IF NOT EXISTS idx_submission_assignment ON submissions(assignment_id);",
            "CREATE INDEX IF NOT EXISTS idx_submission_student ON submissions(student_id);",
            "CREATE INDEX IF NOT EXISTS idx_submission_status ON submissions(status);",
            "CREATE INDEX IF NOT EXISTS idx_blockchain_log_submission ON blockchain_logs(submission_id);",
            "CREATE INDEX IF NOT EXISTS idx_blockchain_log_block_hash ON blockchain_logs(block_hash);",
            "CREATE INDEX IF NOT EXISTS idx_assignment_teacher ON assignments(created_by);",
        ]
        
        for idx in indexes:
            db.execute(text(idx))
        
        db.commit()
        print("✓ Indexes created successfully")
        db.close()
    except Exception as e:
        print(f"✗ Error creating indexes: {e}")

def print_schema():
    """Print database schema information"""
    print("\nDatabase Schema:")
    print("="*60)
    
    db = SessionLocal()
    
    try:
        print("\n📊 Table: users")
        print("  - id (Integer, PK)")
        print("  - username (String, UNIQUE, INDEX)")
        print("  - email (String, UNIQUE, INDEX)")
        print("  - hashed_password (String)")
        print("  - role (Enum: STUDENT, TEACHER)")
        print("  - created_at (DateTime)")
        print("  - updated_at (DateTime)")
        
        print("\n📋 Table: assignments")
        print("  - id (Integer, PK)")
        print("  - title (String)")
        print("  - description (Text)")
        print("  - deadline (DateTime)")
        print("  - allow_resubmit (Boolean)")
        print("  - created_by (Integer, FK → users)")
        print("  - created_at (DateTime)")
        print("  - updated_at (DateTime)")
        
        print("\n📝 Table: submissions")
        print("  - id (Integer, PK)")
        print("  - assignment_id (Integer, FK → assignments)")
        print("  - student_id (Integer, FK → users)")
        print("  - version (Integer)")
        print("  - file_name (String)")
        print("  - file_path (String)")
        print("  - file_hash (String)")
        print("  - status (Enum: SUBMITTED, LATE, GRADED, DELETED)")
        print("  - grade (Float, nullable)")
        print("  - blockchain_block_index (Integer, nullable)")
        print("  - created_at (DateTime)")
        print("  - updated_at (DateTime)")
        
        print("\n⛓️  Table: blockchain_logs")
        print("  - id (Integer, PK)")
        print("  - submission_id (Integer, FK → submissions)")
        print("  - action (String)")
        print("  - block_index (Integer)")
        print("  - block_hash (String, INDEX)")
        print("  - metadata (Text, nullable)")
        print("  - created_at (DateTime)")
        
        print("\n" + "="*60)
        
        # Print actual table statistics
        user_count = db.query(User).count()
        assignment_count = db.query(Assignment).count()
        submission_count = db.query(Submission).count()
        log_count = db.query(BlockchainLog).count()
        
        print(f"\n📈 Current Data Statistics:")
        print(f"  Users: {user_count}")
        print(f"  Assignments: {assignment_count}")
        print(f"  Submissions: {submission_count}")
        print(f"  Blockchain Logs: {log_count}")
        
    finally:
        db.close()

def main():
    """Main setup function"""
    print("\n" + "="*60)
    print("Student Work Submission System - Database Setup")
    print("="*60 + "\n")
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "reset":
            reset_database()
            initialize_database()
            create_indexes()
            create_sample_data()
            print_schema()
        elif sys.argv[1] == "init":
            initialize_database()
            create_indexes()
            print_schema()
        elif sys.argv[1] == "sample":
            create_sample_data()
            print_schema()
        elif sys.argv[1] == "schema":
            print_schema()
        elif sys.argv[1] == "indexes":
            create_indexes()
        else:
            print("Unknown command. Use: reset, init, sample, schema, or indexes")
    else:
        initialize_database()
        create_indexes()
        create_sample_data()
        print_schema()
    
    print("\n" + "="*60)
    print("Setup complete!")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
