from typing import List, Optional
from sqlalchemy.orm import Session
from uuid import UUID

from ..models.prompt import Prompt


class PromptService:
    def __init__(self, db: Session):
        self.db = db

    def create_prompt(self, name: str, content: str, version: int = 1) -> Prompt:
        """Create a new prompt"""
        prompt = Prompt(
            name=name,
            content=content,
            version=version
        )
        self.db.add(prompt)
        self.db.commit()
        self.db.refresh(prompt)
        return prompt

    def get_prompt(self, prompt_id: UUID) -> Optional[Prompt]:
        """Get a prompt by ID"""
        return self.db.query(Prompt).filter(Prompt.id == prompt_id).first()

    def get_prompts(self, skip: int = 0, limit: int = 100) -> List[Prompt]:
        """Get all prompts with pagination"""
        return self.db.query(Prompt).offset(skip).limit(limit).all()

    def update_prompt(self, prompt_id: UUID, name: str = None, content: str = None, version: int = None) -> Optional[Prompt]:
        """Update a prompt"""
        prompt = self.get_prompt(prompt_id)
        if prompt:
            if name is not None:
                prompt.name = name
            if content is not None:
                prompt.content = content
            if version is not None:
                prompt.version = version
            self.db.commit()
            self.db.refresh(prompt)
        return prompt

    def delete_prompt(self, prompt_id: UUID) -> bool:
        """Delete a prompt"""
        prompt = self.get_prompt(prompt_id)
        if prompt:
            self.db.delete(prompt)
            self.db.commit()
            return True
        return False
