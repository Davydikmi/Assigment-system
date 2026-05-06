import os
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.schemas import SubmissionCreate, SubmissionResponse, SubmissionUpdate
from app.services import FileService, SubmissionService, BlockchainService
from app.repositories import SubmissionRepository
from app.config import config

router = APIRouter(prefix="/api/submissions", tags=["submissions"])


@router.post("/upload", response_model=SubmissionResponse)
async def upload_submission(
    student_id: int = Form(...),
    assignment_name: str = Form(...),
    description: Optional[str] = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a new submission"""
    try:
        FileService.validate_upload(file)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc)
        )

    file_name, file_path, file_hash, actual_size = FileService.save_upload_file(file, student_id)

    submission = SubmissionService.create_submission(
        db,
        student_id=student_id,
        assignment_name=assignment_name,
        file_path=file_path,
        file_name=file_name,
        file_size=actual_size,
        file_hash=file_hash,
        description=description,
    )

    return submission


@router.get("/submissions/{submission_id}", response_model=SubmissionResponse)
def get_submission(submission_id: int, db: Session = Depends(get_db)):
    """Get submission by ID"""
    submission = SubmissionService.get_submission(db, submission_id)
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )
    return submission


@router.get("/student/{student_id}", response_model=list[SubmissionResponse])
def get_student_submissions(student_id: int, db: Session = Depends(get_db)):
    """Get all submissions for a student"""
    submissions = SubmissionService.get_student_submissions(db, student_id)
    return submissions


@router.get("/all", response_model=list[SubmissionResponse])
def get_all_submissions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all submissions"""
    submissions = SubmissionRepository.get_all_submissions(db, skip, limit)
    return submissions


@router.get("/submissions/{submission_id}/download")
def download_submission_file(submission_id: int, db: Session = Depends(get_db)):
    """Download the stored file for a submission"""
    submission = SubmissionService.get_submission(db, submission_id)
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )

    if not os.path.exists(submission.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    return FileResponse(
        path=submission.file_path,
        filename=submission.file_name,
        media_type="application/octet-stream",
    )


@router.put("/submissions/{submission_id}/grade", response_model=SubmissionResponse)
def grade_submission(
    submission_id: int,
    grade_data: SubmissionUpdate,
    db: Session = Depends(get_db)
):
    """Grade a submission"""
    submission = SubmissionService.get_submission(db, submission_id)
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )

    if grade_data.grade is not None:
        submission = SubmissionService.grade_submission(
            db, submission_id, grade_data.grade
        )
    if grade_data.grade is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Grade is required"
        )

    return submission


@router.delete("/submissions/{submission_id}")
def delete_submission(submission_id: int, db: Session = Depends(get_db)):
    """Delete a submission"""
    if SubmissionService.delete_submission(db, submission_id):
        return {"detail": "Submission deleted successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )


@router.get("/ungraded", response_model=list[SubmissionResponse])
def get_ungraded_submissions(db: Session = Depends(get_db)):
    """Get all ungraded submissions"""
    submissions = SubmissionRepository.get_ungraded_submissions(db)
    return submissions
