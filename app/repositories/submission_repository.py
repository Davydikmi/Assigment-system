from sqlalchemy.orm import Session
from app.models import Submission, SubmissionStatus
from typing import Optional, List


class SubmissionRepository:
    @staticmethod
    def create_submission(db: Session, assignment_id: int, student_id: int, 
                         file_name: str, file_path: str, version: int = 1,
                         file_hash: Optional[str] = None,
                         status: SubmissionStatus = SubmissionStatus.SUBMITTED) -> Submission:
        """Create a new submission"""
        submission = Submission(
            assignment_id=assignment_id,
            student_id=student_id,
            version=version,
            file_name=file_name,
            file_path=file_path,
            file_hash=file_hash,
            status=status
        )
        db.add(submission)
        db.commit()
        db.refresh(submission)
        return submission

    @staticmethod
    def get_submission_by_id(db: Session, submission_id: int) -> Optional[Submission]:
        """Get submission by ID"""
        return db.query(Submission).filter(Submission.id == submission_id).first()

    @staticmethod
    def get_submissions_by_student(db: Session, student_id: int) -> List[Submission]:
        """Get all submissions by a student"""
        return db.query(Submission).filter(Submission.student_id == student_id).order_by(
            Submission.created_at.desc()
        ).all()

    @staticmethod
    def get_submissions_by_assignment(db: Session, assignment_id: int) -> List[Submission]:
        """Get all submissions for an assignment"""
        return db.query(Submission).filter(Submission.assignment_id == assignment_id).order_by(
            Submission.created_at.desc()
        ).all()

    @staticmethod
    def get_submissions_by_student_and_assignment(db: Session, student_id: int, 
                                                  assignment_id: int) -> List[Submission]:
        """Get all submissions by a student for a specific assignment"""
        return db.query(Submission).filter(
            Submission.student_id == student_id,
            Submission.assignment_id == assignment_id
        ).order_by(Submission.version.desc()).all()

    @staticmethod
    def get_latest_submission_by_student_and_assignment(db: Session, student_id: int,
                                                       assignment_id: int) -> Optional[Submission]:
        """Get the latest submission by a student for an assignment"""
        return db.query(Submission).filter(
            Submission.student_id == student_id,
            Submission.assignment_id == assignment_id
        ).order_by(Submission.version.desc()).first()

    @staticmethod
    def get_all_submissions(db: Session, skip: int = 0, limit: int = 100) -> List[Submission]:
        """Get all submissions with pagination"""
        return db.query(Submission).offset(skip).limit(limit).order_by(
            Submission.created_at.desc()
        ).all()

    @staticmethod
    def get_submissions_by_status(db: Session, status: SubmissionStatus) -> List[Submission]:
        """Get all submissions with a specific status"""
        return db.query(Submission).filter(Submission.status == status).order_by(
            Submission.created_at.desc()
        ).all()

    @staticmethod
    def get_ungraded_submissions(db: Session) -> List[Submission]:
        """Get all ungraded submissions"""
        return db.query(Submission).filter(Submission.status != SubmissionStatus.GRADED).order_by(
            Submission.created_at.desc()
        ).all()

    @staticmethod
    def get_graded_submissions(db: Session) -> List[Submission]:
        """Get all graded submissions"""
        return db.query(Submission).filter(Submission.status == SubmissionStatus.GRADED).order_by(
            Submission.created_at.desc()
        ).all()

    @staticmethod
    def update_submission(db: Session, submission_id: int, **kwargs) -> Optional[Submission]:
        """Update submission"""
        submission = db.query(Submission).filter(Submission.id == submission_id).first()
        if submission:
            for key, value in kwargs.items():
                setattr(submission, key, value)
            db.commit()
            db.refresh(submission)
        return submission

    @staticmethod
    def delete_submission(db: Session, submission_id: int) -> bool:
        """Delete submission"""
        submission = db.query(Submission).filter(Submission.id == submission_id).first()
        if submission:
            db.delete(submission)
            db.commit()
            return True
        return False

    @staticmethod
    def get_submissions_count_by_assignment(db: Session, assignment_id: int) -> int:
        """Get count of submissions for an assignment"""
        return db.query(Submission).filter(Submission.assignment_id == assignment_id).count()

    @staticmethod
    def get_submissions_count_by_student(db: Session, student_id: int) -> int:
        """Get count of submissions by a student"""
        return db.query(Submission).filter(Submission.student_id == student_id).count()

    @staticmethod
    def get_submission_by_file_hash(db: Session, file_hash: str) -> Optional[Submission]:
        """Get submission by file hash"""
        return db.query(Submission).filter(Submission.file_hash == file_hash).first()
