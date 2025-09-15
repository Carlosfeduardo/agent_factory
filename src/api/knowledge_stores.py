from typing import List, Dict, Any, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from uuid import UUID

from ..core.database import get_db
from ..services.knowledge_store_service import KnowledgeStoreService


router = APIRouter(prefix="/knowledge-stores", tags=["knowledge_stores"])


# Pydantic models
class KnowledgeStoreCreate(BaseModel):
    name: str
    description: str = None
    config: Dict[str, Any] = {}


class KnowledgeStoreUpdate(BaseModel):
    name: str = None
    description: str = None
    config: Dict[str, Any] = None


class KnowledgeStoreResponse(BaseModel):
    id: UUID
    name: str
    description: str = None
    config: Dict[str, Any]
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


@router.post("/", response_model=KnowledgeStoreResponse)
def create_knowledge_store(ks: KnowledgeStoreCreate, db: Session = Depends(get_db)):
    """Create a new knowledge store"""
    service = KnowledgeStoreService(db)
    return service.create_knowledge_store(
        name=ks.name,
        description=ks.description,
        config=ks.config
    )


@router.get("/", response_model=List[KnowledgeStoreResponse])
def get_knowledge_stores(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all knowledge stores"""
    service = KnowledgeStoreService(db)
    return service.get_knowledge_stores(skip=skip, limit=limit)


@router.get("/{ks_id}", response_model=KnowledgeStoreResponse)
def get_knowledge_store(ks_id: UUID, db: Session = Depends(get_db)):
    """Get a knowledge store by ID"""
    service = KnowledgeStoreService(db)
    ks = service.get_knowledge_store(ks_id)
    if not ks:
        raise HTTPException(status_code=404, detail="Knowledge store not found")
    return ks


@router.put("/{ks_id}", response_model=KnowledgeStoreResponse)
def update_knowledge_store(ks_id: UUID, ks: KnowledgeStoreUpdate, db: Session = Depends(get_db)):
    """Update a knowledge store"""
    service = KnowledgeStoreService(db)
    updated_ks = service.update_knowledge_store(
        ks_id=ks_id,
        name=ks.name,
        description=ks.description,
        config=ks.config
    )
    if not updated_ks:
        raise HTTPException(status_code=404, detail="Knowledge store not found")
    return updated_ks


@router.delete("/{ks_id}")
def delete_knowledge_store(ks_id: UUID, db: Session = Depends(get_db)):
    """Delete a knowledge store"""
    service = KnowledgeStoreService(db)
    deleted = service.delete_knowledge_store(ks_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Knowledge store not found")
    return {"message": "Knowledge store deleted successfully"}
