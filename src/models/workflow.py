from sqlalchemy import Column, String, Text, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
import uuid

from ..core.database import Base


class Workflow(Base):
    __tablename__ = "workflows"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    graph_definition = Column(JSON, nullable=False)  # Stores the graph structure
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    executions = relationship("Execution", back_populates="workflow")

    def __repr__(self):
        return f"<Workflow(id={self.id}, name='{self.name}')>"
