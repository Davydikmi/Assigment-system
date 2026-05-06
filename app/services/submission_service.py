import os
from typing import Optional, Tuple
from sqlalchemy.orm import Session
from app.config import config
from app.repositories import SubmissionRepository, AssignmentRepository
from app.models import Submission, SubmissionStatus
from app.services.blockchain_service import BlockchainService
from app.services.file_service import FileService


class SubmissionService:
    def __init__(self, blockchain_service: BlockchainService):
        self.blockchain_service = blockchain_service

    def save_upload_file(self, file, student_id: int) -> Tuple[str, str, str, int]:
        """Save an uploaded file using FileService and return original filename, saved path, hash, and size."""
        return FileService.save_upload_file(file, student_id)

    def create_submission(self, db: Session, student_id: int,
                         file_path: str, file_name: str, file_size: int,
                         description: Optional[str] = None,
                         assignment_id: Optional[int] = None,
                         assignment_name: Optional[str] = None,
                         file_hash: Optional[str] = None,
                         version: int = 1,
                         status: SubmissionStatus = SubmissionStatus.SUBMITTED) -> Submission:
        """Create submission and add to blockchain"""
        assignment = None
        if assignment_id is not None:
            assignment = AssignmentRepository.get_assignment_by_id(db, assignment_id)
        elif assignment_name:
            assignment = AssignmentRepository.get_assignment_by_title(db, assignment_name)

        if not assignment:
            raise ValueError("Assignment not found")

        submission = SubmissionRepository.create_submission(
            db,
            assignment.id,
            student_id,
            file_name,
            file_path,
            version=version,
            file_hash=file_hash,
            status=status,
        )

        # Add to blockchain and save block index
        if file_hash:
            block_hash = self.blockchain_service.submit(
                db=db,
                submission_id=submission.id,
                student_id=student_id,
                assignment_id=assignment.id,
                version=version,
                file_hash=file_hash
            )
            # Find the block and save its index
            for block in self.blockchain_service.blockchain.get_all_blocks():
                if block.hash == block_hash:
                    SubmissionRepository.update_submission(db, submission.id, blockchain_block_index=block.index)
                    break

        return submission

    def get_submission(self, db: Session, submission_id: int) -> Optional[Submission]:
        """Get submission by ID"""
        return SubmissionRepository.get_submission_by_id(db, submission_id)

    def get_student_submissions(self, db: Session, student_id: int):
        """Get all submissions by a student"""
        return SubmissionRepository.get_submissions_by_student(db, student_id)

    def grade_submission(self, db: Session, submission_id: int, grade: float) -> Optional[Submission]:
        """Grade a submission and record in blockchain"""
        submission = SubmissionRepository.update_submission(
            db, submission_id, grade=grade, status=SubmissionStatus.GRADED
        )
        
        # Record grading action in blockchain
        if submission:
            self.blockchain_service.grade(db, submission_id, grade)
        
        return submission

    def delete_submission(self, db: Session, submission_id: int) -> bool:
        """Physically delete submission and its file"""
        submission = SubmissionRepository.get_submission_by_id(db, submission_id)
        if submission:
            # Record deletion action in blockchain before deleting
            self.blockchain_service.delete(db, submission_id)
            
            # Delete file from disk before deleting record
            FileService.delete_file(submission.file_path)
            return SubmissionRepository.delete_submission(db, submission_id)
        return False

    def logically_delete_submission(self, db: Session, submission_id: int) -> Optional[Submission]:
        """Logically delete submission (set status to DELETED)"""
        submission = SubmissionRepository.get_submission_by_id(db, submission_id)
        if submission and submission.status != SubmissionStatus.DELETED:
            # Record deletion action in blockchain
            self.blockchain_service.delete(db, submission_id)
            
            return SubmissionRepository.update_submission(db, submission_id, status=SubmissionStatus.DELETED)
        return None

    def restore_submission(self, db: Session, submission_id: int) -> Optional[Submission]:
        """Restore a logically deleted submission"""
        submission = SubmissionRepository.get_submission_by_id(db, submission_id)
        if submission and submission.status == SubmissionStatus.DELETED:
            # Record restoration action in blockchain
            self.blockchain_service.restore(db, submission_id)
            
            # Update status to restore the submission
            restored_status = SubmissionStatus.GRADED if submission.grade is not None else SubmissionStatus.SUBMITTED
            return SubmissionRepository.update_submission(db, submission_id, status=restored_status)
        return None
