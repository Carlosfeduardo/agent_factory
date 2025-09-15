from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from uuid import UUID

from ..core.database import get_db
from ..services.agent_service import AgentService


router = APIRouter(prefix="/agents", tags=["agents"])


# Pydantic models
class AgentCreate(BaseModel):
    name: str
    description: str = None
    model: str = "gpt-3.5-turbo"
    temperature: float = 0.7
    prompt_id: Optional[UUID] = None
    knowledge_store_ids: List[UUID] = []


class AgentUpdate(BaseModel):
    name: str = None
    description: str = None
    model: str = None
    temperature: float = None
    prompt_id: Optional[UUID] = None
    knowledge_store_ids: List[UUID] = None


class KnowledgeStoreInfo(BaseModel):
    id: UUID
    name: str
    description: str = None

    class Config:
        from_attributes = True


class PromptInfo(BaseModel):
    id: UUID
    name: str
    content: str

    class Config:
        from_attributes = True


class AgentResponse(BaseModel):
    id: UUID
    name: str
    description: str = None
    model: str
    temperature: float
    prompt_id: Optional[UUID] = None
    prompt: Optional[PromptInfo] = None
    rag_knowledge_stores: List[KnowledgeStoreInfo] = []
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


@router.post("/", response_model=AgentResponse)
def create_agent(agent: AgentCreate, db: Session = Depends(get_db)):
    """Create a new agent"""
    service = AgentService(db)
    return service.create_agent(
        name=agent.name,
        description=agent.description,
        model=agent.model,
        temperature=agent.temperature,
        prompt_id=agent.prompt_id,
        knowledge_store_ids=agent.knowledge_store_ids
    )


@router.get("/", response_model=List[AgentResponse])
def get_agents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all agents"""
    service = AgentService(db)
    return service.get_agents(skip=skip, limit=limit)


@router.get("/{agent_id}", response_model=AgentResponse)
def get_agent(agent_id: UUID, db: Session = Depends(get_db)):
    """Get an agent by ID"""
    service = AgentService(db)
    agent = service.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


@router.put("/{agent_id}", response_model=AgentResponse)
def update_agent(agent_id: UUID, agent: AgentUpdate, db: Session = Depends(get_db)):
    """Update an agent"""
    service = AgentService(db)
    updated_agent = service.update_agent(
        agent_id=agent_id,
        name=agent.name,
        description=agent.description,
        model=agent.model,
        temperature=agent.temperature,
        prompt_id=agent.prompt_id,
        knowledge_store_ids=agent.knowledge_store_ids
    )
    if not updated_agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return updated_agent


@router.delete("/{agent_id}")
def delete_agent(agent_id: UUID, db: Session = Depends(get_db)):
    """Delete an agent"""
    service = AgentService(db)
    deleted = service.delete_agent(agent_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Agent not found")
    return {"message": "Agent deleted successfully"}


@router.post("/{agent_id}/knowledge-stores/{ks_id}")
def add_knowledge_store(agent_id: UUID, ks_id: UUID, db: Session = Depends(get_db)):
    """Add a knowledge store to an agent"""
    service = AgentService(db)
    success = service.add_knowledge_store_to_agent(agent_id, ks_id)
    if not success:
        raise HTTPException(status_code=400, detail="Could not add knowledge store to agent")
    return {"message": "Knowledge store added successfully"}


@router.delete("/{agent_id}/knowledge-stores/{ks_id}")
def remove_knowledge_store(agent_id: UUID, ks_id: UUID, db: Session = Depends(get_db)):
    """Remove a knowledge store from an agent"""
    service = AgentService(db)
    success = service.remove_knowledge_store_from_agent(agent_id, ks_id)
    if not success:
        raise HTTPException(status_code=400, detail="Could not remove knowledge store from agent")
    return {"message": "Knowledge store removed successfully"}
