from datetime import datetime
from typing import List, Optional, Dict
from app.blockchain.block import Block
from app.config import config


class BlockchainManager:
    def __init__(self, difficulty: int = config.BLOCKCHAIN_DIFFICULTY):
        self.chain: List[Block] = []
        self.difficulty = difficulty
        self.pending_transactions: List[Dict] = []
        self.create_genesis_block()

    def create_genesis_block(self):
        """Create the first block in the chain"""
        genesis_block = Block(0, str(datetime.utcnow()), {"type": "genesis"}, "0")
        genesis_block.mine_block(self.difficulty)
        self.chain.append(genesis_block)

    def get_latest_block(self) -> Block:
        """Get the latest block in the chain"""
        return self.chain[-1]

    def add_submission(self, submission) -> str:
        """Add submission data as a new block"""
        submission_data = {
            "type": "submission",
            "submission_id": submission.id,
            "student_id": submission.student_id,
            "assignment_name": submission.assignment_name,
            "file_name": submission.file_name,
            "file_size": submission.file_size,
            "submission_date": str(submission.submission_date),
        }

        new_block = Block(
            len(self.chain),
            str(datetime.utcnow()),
            submission_data,
            self.get_latest_block().hash
        )
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)
        return new_block.hash

    def add_grade(self, submission_id: int, grade: float, feedback: str) -> str:
        """Add grade data as a new block"""
        grade_data = {
            "type": "grade",
            "submission_id": submission_id,
            "grade": grade,
            "feedback": feedback,
            "graded_date": str(datetime.utcnow()),
        }

        new_block = Block(
            len(self.chain),
            str(datetime.utcnow()),
            grade_data,
            self.get_latest_block().hash
        )
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)
        return new_block.hash

    def is_chain_valid(self) -> bool:
        """Validate the entire blockchain"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]

            # Verify current block's hash
            if current_block.hash != current_block.calculate_hash():
                return False

            # Verify link to previous block
            if current_block.previous_hash != previous_block.hash:
                return False

        return True

    def get_chain_data(self) -> List[Dict]:
        """Get chain data for display"""
        return [
            {
                "index": block.index,
                "hash": block.hash,
                "previous_hash": block.previous_hash,
                "timestamp": block.timestamp,
                "data": block.data,
                "nonce": block.nonce,
            }
            for block in self.chain
        ]

    def __repr__(self):
        return f"<Blockchain(length={len(self.chain)}, valid={self.is_chain_valid()})>"
