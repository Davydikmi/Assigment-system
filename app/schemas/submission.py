from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from enum import Enum


class SubmissionStatus(str, Enum):
    SUBMITTED = "SUBMITTED"
    LATE = "LATE"
    GRADED = "GRADED"
    DELETED = "DELETED"


class SubmissionCreate(BaseModel):
    assignment_id: int
    student_id: int

    class Config:
        schema_extra = {
            "example": {
                "assignment_id": 1,
                "student_id": 5,
            }
        }


class SubmissionUpdate(BaseModel):
    grade: Optional[float] = None
    status: Optional[SubmissionStatus] = None
    blockchain_block_index: Optional[int] = None

    class Config:
        schema_extra = {
            "example": {
                "grade": 95.5,
                "status": "GRADED",
                "blockchain_block_index": 10,
            }
        }


class SubmissionResponse(BaseModel):
    id: int
    assignment_id: int
    student_id: int
    version: int
    file_name: str
    file_path: str
    file_hash: Optional[str]
    status: SubmissionStatus
    grade: Optional[float]
    blockchain_block_index: Optional[int]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SubmissionDetailResponse(SubmissionResponse):
    """Extended submission response with related data"""
    pass
