from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class AssignmentCreate(BaseModel):
    title: str
    description: Optional[str] = None
    deadline: datetime
    allow_resubmit: bool = False

    class Config:
        schema_extra = {
            "example": {
                "title": "Python Basics Assignment",
                "description": "Learn the fundamentals of Python programming",
                "deadline": "2026-05-13T23:59:59",
                "allow_resubmit": True,
            }
        }


class AssignmentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    deadline: Optional[datetime] = None
    allow_resubmit: Optional[bool] = None

    class Config:
        schema_extra = {
            "example": {
                "title": "Updated Assignment Title",
                "deadline": "2026-05-20T23:59:59",
            }
        }


class AssignmentResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    deadline: datetime
    allow_resubmit: bool
    created_by: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AssignmentDetailResponse(AssignmentResponse):
    """Extended assignment response with submission count"""
    submission_count: int = 0
