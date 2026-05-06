from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class BlockchainLogCreate(BaseModel):
    submission_id: int
    action: str
    block_index: int
    block_hash: str
    metadata: Optional[str] = None

    class Config:
        schema_extra = {
            "example": {
                "submission_id": 1,
                "action": "SUBMITTED",
                "block_index": 5,
                "block_hash": "0a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p",
                "metadata": '{"version": 1}',
            }
        }


class BlockchainLogResponse(BaseModel):
    id: int
    submission_id: int
    action: str
    block_index: int
    block_hash: str
    metadata: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class BlockchainLogList(BaseModel):
    """List of blockchain logs for audit trail"""
    logs: list[BlockchainLogResponse]
    total_count: int
