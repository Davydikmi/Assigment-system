from sqlalchemy.orm import Session
from app.models import User, UserRole
from typing import Optional, List


class UserRepository:
    @staticmethod
    def create_user(db: Session, username: str, email: str, hashed_password: str, 
                   role: UserRole = UserRole.STUDENT) -> User:
        """Create a new user"""
        user = User(
            username=username,
            email=email,
            hashed_password=hashed_password,
            role=role
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_user_by_username(db: Session, username: str) -> Optional[User]:
        """Get user by username"""
        return db.query(User).filter(User.username == username).first()

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Get user by email"""
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_all_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
        """Get all users with pagination"""
        return db.query(User).offset(skip).limit(limit).all()

    @staticmethod
    def get_users_by_role(db: Session, role: UserRole) -> List[User]:
        """Get all users with a specific role"""
        return db.query(User).filter(User.role == role).all()

    @staticmethod
    def get_all_students(db: Session) -> List[User]:
        """Get all student users"""
        return db.query(User).filter(User.role == UserRole.STUDENT).all()

    @staticmethod
    def get_all_teachers(db: Session) -> List[User]:
        """Get all teacher users"""
        return db.query(User).filter(User.role == UserRole.TEACHER).all()

    @staticmethod
    def update_user(db: Session, user_id: int, **kwargs) -> Optional[User]:
        """Update user"""
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            for key, value in kwargs.items():
                setattr(user, key, value)
            db.commit()
            db.refresh(user)
        return user

    @staticmethod
    def delete_user(db: Session, user_id: int) -> bool:
        """Delete user"""
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            db.delete(user)
            db.commit()
            return True
        return False

    @staticmethod
    def get_users_count(db: Session) -> int:
        """Get total count of users"""
        return db.query(User).count()

    @staticmethod
    def get_students_count(db: Session) -> int:
        """Get total count of students"""
        return db.query(User).filter(User.role == UserRole.STUDENT).count()

    @staticmethod
    def get_teachers_count(db: Session) -> int:
        """Get total count of teachers"""
        return db.query(User).filter(User.role == UserRole.TEACHER).count()
