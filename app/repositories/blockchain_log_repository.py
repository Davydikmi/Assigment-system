from sqlalchemy.orm import Session
from app.models import BlockchainLog
from typing import Optional, List
from datetime import datetime


class BlockchainLogRepository:
    @staticmethod
    def create_log(db: Session, submission_id: int, action: str, 
                   block_index: int, block_hash: str, 
                   metadata: Optional[str] = None) -> BlockchainLog:
        """Create a new blockchain log entry"""
        log = BlockchainLog(
            submission_id=submission_id,
            action=action,
            block_index=block_index,
            block_hash=block_hash,
            metadata=metadata
        )
        db.add(log)
        db.commit()
        db.refresh(log)
        return log

    @staticmethod
    def get_log_by_id(db: Session, log_id: int) -> Optional[BlockchainLog]:
        """Get blockchain log by ID"""
        return db.query(BlockchainLog).filter(BlockchainLog.id == log_id).first()

    @staticmethod
    def get_logs_by_submission(db: Session, submission_id: int) -> List[BlockchainLog]:
        """Get all blockchain logs for a submission"""
        return db.query(BlockchainLog).filter(
            BlockchainLog.submission_id == submission_id
        ).order_by(BlockchainLog.created_at).all()

    @staticmethod
    def get_logs_by_action(db: Session, action: str) -> List[BlockchainLog]:
        """Get all logs by action type"""
        return db.query(BlockchainLog).filter(BlockchainLog.action == action).all()

    @staticmethod
    def get_all_logs(db: Session, skip: int = 0, limit: int = 100) -> List[BlockchainLog]:
        """Get all blockchain logs with pagination"""
        return db.query(BlockchainLog).offset(skip).limit(limit).order_by(
            BlockchainLog.created_at.desc()
        ).all()

    @staticmethod
    def get_logs_by_block_hash(db: Session, block_hash: str) -> List[BlockchainLog]:
        """Get all logs for a specific block hash"""
        return db.query(BlockchainLog).filter(BlockchainLog.block_hash == block_hash).all()

    @staticmethod
    def get_logs_by_block_index(db: Session, block_index: int) -> List[BlockchainLog]:
        """Get all logs for a specific block index"""
        return db.query(BlockchainLog).filter(BlockchainLog.block_index == block_index).all()

    @staticmethod
    def get_latest_log_by_submission(db: Session, submission_id: int) -> Optional[BlockchainLog]:
        """Get the latest blockchain log for a submission"""
        return db.query(BlockchainLog).filter(
            BlockchainLog.submission_id == submission_id
        ).order_by(BlockchainLog.created_at.desc()).first()

    @staticmethod
    def delete_log(db: Session, log_id: int) -> bool:
        """Delete a blockchain log"""
        log = db.query(BlockchainLog).filter(BlockchainLog.id == log_id).first()
        if log:
            db.delete(log)
            db.commit()
            return True
        return False

    @staticmethod
    def get_logs_count(db: Session) -> int:
        """Get total count of blockchain logs"""
        return db.query(BlockchainLog).count()
