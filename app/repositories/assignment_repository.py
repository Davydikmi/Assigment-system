from sqlalchemy.orm import Session
from app.models import Assignment
from datetime import datetime
from typing import Optional, List


class AssignmentRepository:
    @staticmethod
    def create_assignment(db: Session, title: str, description: Optional[str], 
                         deadline: datetime, created_by: int, 
                         allow_resubmit: bool = False) -> Assignment:
        """Create a new assignment"""
        assignment = Assignment(
            title=title,
            description=description,
            deadline=deadline,
            created_by=created_by,
            allow_resubmit=allow_resubmit
        )
        db.add(assignment)
        db.commit()
        db.refresh(assignment)
        return assignment

    @staticmethod
    def get_assignment_by_id(db: Session, assignment_id: int) -> Optional[Assignment]:
        """Get assignment by ID"""
        return db.query(Assignment).filter(Assignment.id == assignment_id).first()

    @staticmethod
    def get_assignments_by_teacher(db: Session, teacher_id: int) -> List[Assignment]:
        """Get all assignments created by a teacher"""
        return db.query(Assignment).filter(Assignment.created_by == teacher_id).all()

    @staticmethod
    def get_assignment_by_title(db: Session, title: str) -> Optional[Assignment]:
        """Get assignment by title"""
        return db.query(Assignment).filter(Assignment.title == title).first()

    @staticmethod
    def get_all_assignments(db: Session, skip: int = 0, limit: int = 100) -> List[Assignment]:
        """Get all assignments with pagination"""
        return db.query(Assignment).offset(skip).limit(limit).all()

    @staticmethod
    def get_active_assignments(db: Session) -> List[Assignment]:
        """Get all assignments with deadline in the future"""
        return db.query(Assignment).filter(Assignment.deadline > datetime.utcnow()).all()

    @staticmethod
    def update_assignment(db: Session, assignment_id: int, **kwargs) -> Optional[Assignment]:
        """Update assignment"""
        assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
        if assignment:
            for key, value in kwargs.items():
                setattr(assignment, key, value)
            db.commit()
            db.refresh(assignment)
        return assignment

    @staticmethod
    def delete_assignment(db: Session, assignment_id: int) -> bool:
        """Delete assignment"""
        assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
        if assignment:
            db.delete(assignment)
            db.commit()
            return True
        return False
