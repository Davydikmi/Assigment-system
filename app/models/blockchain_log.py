from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class BlockchainLog(Base):
    __tablename__ = "blockchain_logs"

    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id"), nullable=False)
    action = Column(String(50), nullable=False)  # e.g., "SUBMITTED", "GRADED", "VERIFIED"
    block_index = Column(Integer, nullable=False)
    block_hash = Column(String(64), nullable=False)
    action_metadata = Column(Text, nullable=True)  # JSON metadata for the action
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    submission = relationship("Submission", back_populates="blockchain_logs")

    def __repr__(self):
        return f"<BlockchainLog(id={self.id}, submission_id={self.submission_id}, action={self.action}, block_index={self.block_index})>"
