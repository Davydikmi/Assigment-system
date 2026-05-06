import json
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from app.blockchain import Blockchain
from app.repositories import BlockchainLogRepository


class BlockchainService:
    def __init__(self, blockchain: Optional[Blockchain] = None):
        self.blockchain = blockchain or Blockchain()

    def submit(self, db: Session, submission_id: int, student_id: int, 
               assignment_id: int, version: int, file_hash: str) -> str:
        """Record submission action in blockchain"""
        block_data = {
            "action": "submit",
            "submission_id": submission_id,
            "student_id": student_id,
            "assignment_id": assignment_id,
            "version": version,
            "file_hash": file_hash,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        block = self.blockchain.add_block(block_data)
        
        # Save to database log
        BlockchainLogRepository.create_log(
            db=db,
            submission_id=submission_id,
            action="submit",
            block_index=block.index,
            block_hash=block.hash,
            metadata=json.dumps(block_data)
        )
        
        return block.hash

    def grade(self, db: Session, submission_id: int, grade: float) -> str:
        """Record grading action in blockchain"""
        block_data = {
            "action": "grade",
            "submission_id": submission_id,
            "grade": grade,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        block = self.blockchain.add_block(block_data)
        
        # Save to database log
        BlockchainLogRepository.create_log(
            db=db,
            submission_id=submission_id,
            action="grade",
            block_index=block.index,
            block_hash=block.hash,
            metadata=json.dumps(block_data)
        )
        
        return block.hash

    def delete(self, db: Session, submission_id: int) -> str:
        """Record deletion action in blockchain"""
        block_data = {
            "action": "delete",
            "submission_id": submission_id,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        block = self.blockchain.add_block(block_data)
        
        # Save to database log
        BlockchainLogRepository.create_log(
            db=db,
            submission_id=submission_id,
            action="delete",
            block_index=block.index,
            block_hash=block.hash,
            metadata=json.dumps(block_data)
        )
        
        return block.hash

    def restore(self, db: Session, submission_id: int) -> str:
        """Record restoration action in blockchain"""
        block_data = {
            "action": "restore",
            "submission_id": submission_id,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        block = self.blockchain.add_block(block_data)
        
        # Save to database log
        BlockchainLogRepository.create_log(
            db=db,
            submission_id=submission_id,
            action="restore",
            block_index=block.index,
            block_hash=block.hash,
            metadata=json.dumps(block_data)
        )
        
        return block.hash

    def verify_submission(self, file_hash: str) -> bool:
        """Verify if a submission with the given file hash exists in the blockchain"""
        for block in self.blockchain.get_all_blocks():
            if block.data.get("action") == "submit" and block.data.get("file_hash") == file_hash:
                return True
        return False

    def verify_chain(self) -> bool:
        """Verify the integrity of the blockchain"""
        return self.blockchain.is_chain_valid()