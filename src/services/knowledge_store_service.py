from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from uuid import UUID

from ..models.knowledge_store import KnowledgeStore


class KnowledgeStoreService:
    def __init__(self, db: Session):
        self.db = db

    def create_knowledge_store(self, name: str, description: str = None, config: Dict[str, Any] = None) -> KnowledgeStore:
        """Create a new knowledge store"""
        ks = KnowledgeStore(
            name=name,
            description=description,
            config=config or {}
        )
        self.db.add(ks)
        self.db.commit()
        self.db.refresh(ks)
        return ks

    def get_knowledge_store(self, ks_id: UUID) -> Optional[KnowledgeStore]:
        """Get a knowledge store by ID"""
        return self.db.query(KnowledgeStore).filter(KnowledgeStore.id == ks_id).first()

    def get_knowledge_stores(self, skip: int = 0, limit: int = 100) -> List[KnowledgeStore]:
        """Get all knowledge stores with pagination"""
        return self.db.query(KnowledgeStore).offset(skip).limit(limit).all()

    def update_knowledge_store(self, ks_id: UUID, name: str = None, description: str = None, config: Dict[str, Any] = None) -> Optional[KnowledgeStore]:
        """Update a knowledge store"""
        ks = self.get_knowledge_store(ks_id)
        if ks:
            if name is not None:
                ks.name = name
            if description is not None:
                ks.description = description
            if config is not None:
                ks.config = config
            self.db.commit()
            self.db.refresh(ks)
        return ks

    def delete_knowledge_store(self, ks_id: UUID) -> bool:
        """Delete a knowledge store"""
        ks = self.get_knowledge_store(ks_id)
        if ks:
            self.db.delete(ks)
            self.db.commit()
            return True
        return False
