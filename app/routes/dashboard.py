from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.repositories import UserRepository, SubmissionRepository

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics"""
    total_users = len(UserRepository.get_all_users(db, limit=999999))
    total_submissions = len(SubmissionRepository.get_all_submissions(db, limit=999999))
    ungraded_submissions = len(SubmissionRepository.get_ungraded_submissions(db))
    graded_count = total_submissions - ungraded_submissions

    return {
        "total_users": total_users,
        "total_submissions": total_submissions,
        "graded_submissions": graded_count,
        "ungraded_submissions": ungraded_submissions,
    }


@router.get("/blockchain-stats")
def get_blockchain_stats():
    """Get blockchain statistics"""
    return {
        "chain_length": 1,
        "blocks_mined": 1,
        "submissions_recorded": 0,
        "chain_valid": True,
    }
