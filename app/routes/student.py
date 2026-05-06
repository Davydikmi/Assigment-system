import os
from datetime import datetime
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.config import config
from app.database import get_db
from app.dependencies import get_current_user, student_required, get_blockchain_service
from app.models import SubmissionStatus
from app.repositories import AssignmentRepository, SubmissionRepository
from app.services import FileService, SubmissionService, BlockchainService

router = APIRouter(tags=["student"])
templates = Jinja2Templates(directory=config.TEMPLATES_FOLDER)


def _redirect_to_assignments() -> RedirectResponse:
    return RedirectResponse(url="/student/assignments", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/student/dashboard", response_class=HTMLResponse)
def student_dashboard(request: Request, current_user=Depends(student_required), db: Session = Depends(get_db)):
    assignments = AssignmentRepository.get_all_assignments(db)
    submissions = SubmissionRepository.get_submissions_by_student(db, current_user.id)
    active_submissions = [s for s in submissions if s.status != SubmissionStatus.DELETED]
    graded_submissions = [s for s in submissions if s.status == SubmissionStatus.GRADED]
    pending_submissions = [s for s in active_submissions if s.status != SubmissionStatus.GRADED]
    submission_data = {}
    for submission in submissions:
        if submission.assignment_id not in submission_data and submission.status != SubmissionStatus.DELETED:
            submission_data[submission.assignment_id] = submission

    return templates.TemplateResponse(
        "student_dashboard.html",
        {
            "request": request,
            "user": current_user,
            "assignments": assignments,
            "submitted_count": len(active_submissions),
            "graded_count": len(graded_submissions),
            "pending_count": len(pending_submissions),
            "assignment_count": len(assignments),
            "submission_data": submission_data,
        },
    )


@router.get("/student/assignments", response_class=HTMLResponse)
def list_assignments(request: Request, current_user=Depends(student_required), db: Session = Depends(get_db)):
    assignments = AssignmentRepository.get_all_assignments(db)
    assignment_rows = []
    now = datetime.utcnow()
    for assignment in assignments:
        history = SubmissionRepository.get_submissions_by_student_and_assignment(db, current_user.id, assignment.id)
        latest = history[0] if history else None
        can_submit = True
        if latest and latest.status == SubmissionStatus.GRADED:
            can_submit = False
        elif latest and latest.status != SubmissionStatus.DELETED and not assignment.allow_resubmit:
            can_submit = False

        assignment_rows.append({
            "assignment": assignment,
            "latest": latest,
            "can_submit": can_submit,
            "is_late": now > assignment.deadline,
        })

    return templates.TemplateResponse(
        "student_assignment_list.html",
        {
            "request": request,
            "user": current_user,
            "assignments": assignment_rows,
        },
    )


@router.get("/student/assignments/{assignment_id}", response_class=HTMLResponse)
def assignment_detail(request: Request, assignment_id: int, current_user=Depends(student_required), db: Session = Depends(get_db)):
    assignment = AssignmentRepository.get_assignment_by_id(db, assignment_id)
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    submissions = SubmissionRepository.get_submissions_by_student_and_assignment(db, current_user.id, assignment.id)
    latest = submissions[0] if submissions else None
    now = datetime.utcnow()
    can_submit = True
    status_message = None

    if latest and latest.status == SubmissionStatus.GRADED:
        can_submit = False
        status_message = "This assignment has been graded and is no longer editable."
    elif latest and latest.status != SubmissionStatus.DELETED and not assignment.allow_resubmit:
        can_submit = False
        status_message = "Resubmission is not allowed for this assignment."

    return templates.TemplateResponse(
        "student_assignment_detail.html",
        {
            "request": request,
            "user": current_user,
            "assignment": assignment,
            "submissions": submissions,
            "latest": latest,
            "can_submit": can_submit,
            "status_message": status_message,
            "is_late": now > assignment.deadline,
        },
    )


@router.post("/student/assignments/{assignment_id}/submit")
async def submit_assignment(
    request: Request,
    assignment_id: int,
    file: UploadFile = File(...),
    current_user=Depends(student_required),
    db: Session = Depends(get_db),
    blockchain_service: BlockchainService = Depends(get_blockchain_service),
):
    assignment = AssignmentRepository.get_assignment_by_id(db, assignment_id)
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    submissions = SubmissionRepository.get_submissions_by_student_and_assignment(db, current_user.id, assignment.id)
    latest = submissions[0] if submissions else None

    if latest and latest.status == SubmissionStatus.GRADED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This submission has already been graded.")
    if latest and latest.status != SubmissionStatus.DELETED and not assignment.allow_resubmit:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Resubmission is not allowed.")

    try:
        FileService.validate_upload(file)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    file_name, file_path, file_hash, actual_size = FileService.save_upload_file(file, current_user.id)
    status_value = SubmissionStatus.LATE if datetime.utcnow() > assignment.deadline else SubmissionStatus.SUBMITTED
    version = 1
    if latest and latest.status != SubmissionStatus.DELETED:
        version = latest.version + 1

    submission_service = SubmissionService(blockchain_service)
    
    submission_service.create_submission(
        db,
        current_user.id,
        assignment_id=assignment.id,
        file_path=file_path,
        file_name=file_name,
        file_size=actual_size,
        file_hash=file_hash,
        version=version,
        status=status_value,
    )

    return RedirectResponse(url=f"/student/assignments/{assignment.id}", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/student/submissions/{submission_id}/delete")
def delete_submission(submission_id: int, current_user=Depends(student_required), 
                     db: Session = Depends(get_db),
                     blockchain_service: BlockchainService = Depends(get_blockchain_service)):
    submission = SubmissionRepository.get_submission_by_id(db, submission_id)
    if not submission or submission.student_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    # Use the logical delete method for student interface
    submission_service = SubmissionService(blockchain_service)
    submission = submission_service.logically_delete_submission(db, submission_id)
    if not submission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found or already deleted")
    
    return RedirectResponse(url=f"/student/assignments/{submission.assignment_id}", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/student/submissions/{submission_id}/restore")
def restore_submission(submission_id: int, current_user=Depends(student_required), 
                      db: Session = Depends(get_db),
                      blockchain_service: BlockchainService = Depends(get_blockchain_service)):
    submission = SubmissionRepository.get_submission_by_id(db, submission_id)
    if not submission or submission.student_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")
    if submission.status != SubmissionStatus.DELETED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Submission is not deleted")

    # Use the service method which handles blockchain logging
    submission_service = SubmissionService(blockchain_service)
    restored_submission = submission_service.restore_submission(db, submission_id)
    if not restored_submission:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not restore submission")
    
    return RedirectResponse(url=f"/student/assignments/{submission.assignment_id}", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/student/submissions/{submission_id}/download")
def download_submission(submission_id: int, current_user=Depends(student_required), db: Session = Depends(get_db)):
    submission = SubmissionRepository.get_submission_by_id(db, submission_id)
    if not submission or submission.student_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")
    if not os.path.exists(submission.file_path):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

    return FileResponse(path=submission.file_path, filename=submission.file_name, media_type="application/octet-stream")
