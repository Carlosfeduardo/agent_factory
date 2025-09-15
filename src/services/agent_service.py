from typing import List, Optional
from sqlalchemy.orm import Session
from uuid import UUID

from ..models.agent import Agent
from ..models.prompt import Prompt
from ..models.knowledge_store import KnowledgeStore


class AgentService:
    def __init__(self, db: Session):
        self.db = db

    def create_agent(self, name: str, description: str = None, model: str = "gpt-3.5-turbo", 
                    temperature: float = 0.7, prompt_id: UUID = None, 
                    knowledge_store_ids: List[UUID] = None) -> Agent:
        """Create a new agent"""
        agent = Agent(
            name=name,
            description=description,
            model=model,
            temperature=temperature,
            prompt_id=prompt_id
        )
        
        # Add knowledge stores if provided
        if knowledge_store_ids:
            knowledge_stores = self.db.query(KnowledgeStore).filter(
                KnowledgeStore.id.in_(knowledge_store_ids)
            ).all()
            agent.rag_knowledge_stores.extend(knowledge_stores)
        
        self.db.add(agent)
        self.db.commit()
        self.db.refresh(agent)
        return agent

    def get_agent(self, agent_id: UUID) -> Optional[Agent]:
        """Get an agent by ID"""
        return self.db.query(Agent).filter(Agent.id == agent_id).first()

    def get_agents(self, skip: int = 0, limit: int = 100) -> List[Agent]:
        """Get all agents with pagination"""
        return self.db.query(Agent).offset(skip).limit(limit).all()

    def update_agent(self, agent_id: UUID, name: str = None, description: str = None, 
                    model: str = None, temperature: float = None, prompt_id: UUID = None,
                    knowledge_store_ids: List[UUID] = None) -> Optional[Agent]:
        """Update an agent"""
        agent = self.get_agent(agent_id)
        if agent:
            if name is not None:
                agent.name = name
            if description is not None:
                agent.description = description
            if model is not None:
                agent.model = model
            if temperature is not None:
                agent.temperature = temperature
            if prompt_id is not None:
                agent.prompt_id = prompt_id
            
            # Update knowledge stores if provided
            if knowledge_store_ids is not None:
                knowledge_stores = self.db.query(KnowledgeStore).filter(
                    KnowledgeStore.id.in_(knowledge_store_ids)
                ).all()
                agent.rag_knowledge_stores.clear()
                agent.rag_knowledge_stores.extend(knowledge_stores)
            
            self.db.commit()
            self.db.refresh(agent)
        return agent

    def delete_agent(self, agent_id: UUID) -> bool:
        """Delete an agent"""
        agent = self.get_agent(agent_id)
        if agent:
            self.db.delete(agent)
            self.db.commit()
            return True
        return False

    def add_knowledge_store_to_agent(self, agent_id: UUID, ks_id: UUID) -> bool:
        """Add a knowledge store to an agent"""
        agent = self.get_agent(agent_id)
        ks = self.db.query(KnowledgeStore).filter(KnowledgeStore.id == ks_id).first()
        
        if agent and ks and ks not in agent.rag_knowledge_stores:
            agent.rag_knowledge_stores.append(ks)
            self.db.commit()
            return True
        return False

    def remove_knowledge_store_from_agent(self, agent_id: UUID, ks_id: UUID) -> bool:
        """Remove a knowledge store from an agent"""
        agent = self.get_agent(agent_id)
        ks = self.db.query(KnowledgeStore).filter(KnowledgeStore.id == ks_id).first()
        
        if agent and ks and ks in agent.rag_knowledge_stores:
            agent.rag_knowledge_stores.remove(ks)
            self.db.commit()
            return True
        return False
