import os
from datetime import datetime
from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.config import config
from app.database import get_db
from app.dependencies import get_current_user, teacher_required, get_blockchain_service
from app.models import SubmissionStatus
from app.repositories import AssignmentRepository, SubmissionRepository
from app.services import SubmissionService, BlockchainService

router = APIRouter(tags=["teacher"])
templates = Jinja2Templates(directory=config.TEMPLATES_FOLDER)


def _redirect_to_assignments() -> RedirectResponse:
    return RedirectResponse(url="/teacher/assignments", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/teacher/dashboard", response_class=HTMLResponse)
def teacher_dashboard(request: Request, current_user=Depends(teacher_required), db: Session = Depends(get_db)):
    assignments = AssignmentRepository.get_assignments_by_teacher(db, current_user.id)
    total_assignments = len(assignments)
    total_submissions = 0
    graded_submissions = 0
    ungraded_submissions = 0

    for assignment in assignments:
        submissions = SubmissionRepository.get_submissions_by_assignment(db, assignment.id)
        total_submissions += len(submissions)
        for submission in submissions:
            if submission.status == SubmissionStatus.GRADED:
                graded_submissions += 1
            else:
                ungraded_submissions += 1

    return templates.TemplateResponse(
        "teacher_dashboard.html",
        {
            "request": request,
            "user": current_user,
            "assignments": assignments,
            "total_assignments": total_assignments,
            "total_submissions": total_submissions,
            "graded_submissions": graded_submissions,
            "ungraded_submissions": ungraded_submissions,
        },
    )


@router.get("/teacher/assignments", response_class=HTMLResponse)
def teacher_assignment_list(request: Request, current_user=Depends(teacher_required), db: Session = Depends(get_db)):
    assignments = AssignmentRepository.get_assignments_by_teacher(db, current_user.id)
    assignment_data = []

    for assignment in assignments:
        submissions = SubmissionRepository.get_submissions_by_assignment(db, assignment.id)
        assignment_data.append({
            "assignment": assignment,
            "submission_count": len(submissions),
            "graded_count": len([s for s in submissions if s.status == SubmissionStatus.GRADED]),
            "ungraded_count": len([s for s in submissions if s.status != SubmissionStatus.GRADED]),
        })

    return templates.TemplateResponse(
        "teacher_assignment_list.html",
        {
            "request": request,
            "user": current_user,
            "assignments": assignment_data,
        },
    )


@router.get("/teacher/assignments/new", response_class=HTMLResponse)
def new_assignment_page(request: Request, current_user=Depends(teacher_required)):
    return templates.TemplateResponse(
        "teacher_assignment_form.html",
        {
            "request": request,
            "user": current_user,
            "assignment": None,
            "action_url": "/teacher/assignments/new",
            "submit_text": "Create Assignment",
        },
    )


@router.post("/teacher/assignments/new", response_class=HTMLResponse)
def create_assignment(
    request: Request,
    title: str = Form(...),
    description: str = Form(None),
    deadline: str = Form(...),
    allow_resubmit: str = Form(None),
    current_user=Depends(teacher_required),
    db: Session = Depends(get_db),
):
    try:
        deadline_dt = datetime.fromisoformat(deadline)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid deadline format")

    assignment = AssignmentRepository.create_assignment(
        db,
        title=title,
        description=description,
        deadline=deadline_dt,
        created_by=current_user.id,
        allow_resubmit=allow_resubmit == "on",
    )

    return RedirectResponse(url=f"/teacher/assignments/{assignment.id}", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/teacher/assignments/{assignment_id}", response_class=HTMLResponse)
def assignment_detail(
    request: Request,
    assignment_id: int,
    current_user=Depends(teacher_required),
    db: Session = Depends(get_db),
):
    assignment = AssignmentRepository.get_assignment_by_id(db, assignment_id)
    if not assignment or assignment.created_by != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    submissions = SubmissionRepository.get_submissions_by_assignment(db, assignment.id)
    return templates.TemplateResponse(
        "teacher_assignment_detail.html",
        {
            "request": request,
            "user": current_user,
            "assignment": assignment,
            "submissions": submissions,
        },
    )


@router.get("/teacher/assignments/{assignment_id}/edit", response_class=HTMLResponse)
def edit_assignment_page(
    request: Request,
    assignment_id: int,
    current_user=Depends(teacher_required),
    db: Session = Depends(get_db),
):
    assignment = AssignmentRepository.get_assignment_by_id(db, assignment_id)
    if not assignment or assignment.created_by != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    return templates.TemplateResponse(
        "teacher_assignment_form.html",
        {
            "request": request,
            "user": current_user,
            "assignment": assignment,
            "action_url": f"/teacher/assignments/{assignment.id}/edit",
            "submit_text": "Update Assignment",
        },
    )


@router.post("/teacher/assignments/{assignment_id}/edit", response_class=HTMLResponse)
def edit_assignment(
    request: Request,
    assignment_id: int,
    title: str = Form(...),
    description: str = Form(None),
    deadline: str = Form(...),
    allow_resubmit: str = Form(None),
    current_user=Depends(teacher_required),
    db: Session = Depends(get_db),
):
    assignment = AssignmentRepository.get_assignment_by_id(db, assignment_id)
    if not assignment or assignment.created_by != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    try:
        deadline_dt = datetime.fromisoformat(deadline)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid deadline format")

    AssignmentRepository.update_assignment(
        db,
        assignment_id,
        title=title,
        description=description,
        deadline=deadline_dt,
        allow_resubmit=allow_resubmit == "on",
    )

    return RedirectResponse(url=f"/teacher/assignments/{assignment.id}", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/teacher/assignments/{assignment_id}/delete")
def delete_assignment(
    assignment_id: int,
    current_user=Depends(teacher_required),
    db: Session = Depends(get_db),
):
    assignment = AssignmentRepository.get_assignment_by_id(db, assignment_id)
    if not assignment or assignment.created_by != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    AssignmentRepository.delete_assignment(db, assignment_id)
    return RedirectResponse(url="/teacher/assignments", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/teacher/assignments/{assignment_id}/submissions", response_class=HTMLResponse)
def assignment_submissions(
    request: Request,
    assignment_id: int,
    current_user=Depends(teacher_required),
    db: Session = Depends(get_db),
):
    assignment = AssignmentRepository.get_assignment_by_id(db, assignment_id)
    if not assignment or assignment.created_by != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    submissions = SubmissionRepository.get_submissions_by_assignment(db, assignment_id)
    return templates.TemplateResponse(
        "teacher_submission_review.html",
        {
            "request": request,
            "user": current_user,
            "assignment": assignment,
            "submissions": submissions,
        },
    )


@router.get("/teacher/submissions/{submission_id}", response_class=HTMLResponse)
def submission_review(
    request: Request,
    submission_id: int,
    current_user=Depends(teacher_required),
    db: Session = Depends(get_db),
):
    submission = SubmissionRepository.get_submission_by_id(db, submission_id)
    if not submission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    assignment = AssignmentRepository.get_assignment_by_id(db, submission.assignment_id)
    if not assignment or assignment.created_by != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    return templates.TemplateResponse(
        "teacher_submission_detail.html",
        {
            "request": request,
            "user": current_user,
            "assignment": assignment,
            "submission": submission,
        },
    )


@router.get("/teacher/submissions/{submission_id}/download")
def download_submission(
    submission_id: int,
    current_user=Depends(teacher_required),
    db: Session = Depends(get_db),
):
    submission = SubmissionRepository.get_submission_by_id(db, submission_id)
    if not submission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    assignment = AssignmentRepository.get_assignment_by_id(db, submission.assignment_id)
    if not assignment or assignment.created_by != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    if not os.path.exists(submission.file_path):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

    return FileResponse(path=submission.file_path, filename=submission.file_name, media_type="application/octet-stream")


@router.get("/teacher/submissions/{submission_id}/grade", response_class=HTMLResponse)
def grade_submission_page(
    request: Request,
    submission_id: int,
    current_user=Depends(teacher_required),
    db: Session = Depends(get_db),
):
    submission = SubmissionRepository.get_submission_by_id(db, submission_id)
    if not submission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    assignment = AssignmentRepository.get_assignment_by_id(db, submission.assignment_id)
    if not assignment or assignment.created_by != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    return templates.TemplateResponse(
        "teacher_grade_submission.html",
        {
            "request": request,
            "user": current_user,
            "assignment": assignment,
            "submission": submission,
        },
    )


@router.post("/teacher/submissions/{submission_id}/grade")
def grade_submission(
    submission_id: int,
    grade: float = Form(...),
    current_user=Depends(teacher_required),
    db: Session = Depends(get_db),
    blockchain_service=Depends(get_blockchain_service),
):
    submission = SubmissionRepository.get_submission_by_id(db, submission_id)
    if not submission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    assignment = AssignmentRepository.get_assignment_by_id(db, submission.assignment_id)
    if not assignment or assignment.created_by != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    if submission.status == SubmissionStatus.GRADED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Submission has already been graded")

    if grade < 0 or grade > 100:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Grade must be between 0 and 100")

    submission_service = SubmissionService(blockchain_service)
    submission_service.grade_submission(db, submission_id, grade)
    return RedirectResponse(url=f"/teacher/submissions/{submission_id}", status_code=status.HTTP_303_SEE_OTHER)
