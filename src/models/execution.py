from sqlalchemy import Column, String, DateTime, ForeignKey, JSON, Enum, Integer, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
import uuid
import enum

from ..core.database import Base


class ExecutionStatus(enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    ERROR = "error"


class Execution(Base):
    __tablename__ = "executions"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workflow_id = Column(PostgresUUID(as_uuid=True), ForeignKey('workflows.id', ondelete='CASCADE'), nullable=False)
    input = Column(JSON)  # Input data for the workflow
    status = Column(Enum(ExecutionStatus), nullable=False, default=ExecutionStatus.PENDING)
    output = Column(JSON)  # Output data from the workflow
    logs = Column(JSON)  # Execution logs
    started_at = Column(DateTime(timezone=True))
    finished_at = Column(DateTime(timezone=True))
    
    # Cost tracking fields
    input_tokens = Column(Integer, default=0)  # Total input tokens used
    output_tokens = Column(Integer, default=0)  # Total output tokens used
    total_cost_usd = Column(Float, default=0.0)  # Total cost in USD

    # Relationships
    workflow = relationship("Workflow", back_populates="executions")

    def __repr__(self):
        return f"<Execution(id={self.id}, workflow_id={self.workflow_id}, status={self.status.value})>"
