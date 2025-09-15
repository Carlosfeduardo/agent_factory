from sqlalchemy import Column, String, Text, Float, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
import uuid

from ..core.database import Base


# Association table for many-to-many relationship between Agent and KnowledgeStore
agent_knowledge_store = Table(
    'agent_knowledge_store',
    Base.metadata,
    Column('agent_id', PostgresUUID(as_uuid=True), ForeignKey('agents.id', ondelete='CASCADE')),
    Column('knowledge_store_id', PostgresUUID(as_uuid=True), ForeignKey('knowledge_stores.id', ondelete='CASCADE'))
)


class Agent(Base):
    __tablename__ = "agents"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    model = Column(String(100), nullable=False, default="gpt-3.5-turbo")
    temperature = Column(Float, nullable=False, default=0.7)
    prompt_id = Column(PostgresUUID(as_uuid=True), ForeignKey('prompts.id', ondelete='SET NULL'), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    prompt = relationship("Prompt", back_populates="agents")
    rag_knowledge_stores = relationship(
        "KnowledgeStore", 
        secondary=agent_knowledge_store, 
        back_populates="agents"
    )

    def __repr__(self):
        return f"<Agent(id={self.id}, name='{self.name}', model='{self.model}')>"


# Add reverse relationship to Prompt
from .prompt import Prompt
Prompt.agents = relationship("Agent", back_populates="prompt")

# Add reverse relationship to KnowledgeStore  
from .knowledge_store import KnowledgeStore
KnowledgeStore.agents = relationship(
    "Agent", 
    secondary=agent_knowledge_store, 
    back_populates="rag_knowledge_stores"
)
