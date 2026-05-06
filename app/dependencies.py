from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, UserRole
from app.repositories import UserRepository
from app.services import BlockchainService
from app.blockchain import Blockchain

# Global blockchain service instance
_blockchain_service = None

def get_blockchain_service() -> BlockchainService:
    """Get the global blockchain service instance."""
    global _blockchain_service
    if _blockchain_service is None:
        blockchain = Blockchain()
        _blockchain_service = BlockchainService(blockchain)
    return _blockchain_service


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """Return the current authenticated user from session."""
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    user = UserRepository.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authenticated user not found"
        )
    return user


def teacher_required(current_user: User = Depends(get_current_user)) -> User:
    """Ensure the current user is a teacher."""
    if current_user.role != UserRole.TEACHER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Teacher role required"
        )
    return current_user


def student_required(current_user: User = Depends(get_current_user)) -> User:
    """Ensure the current user is a student."""
    if current_user.role != UserRole.STUDENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Student role required"
        )
    return current_user
