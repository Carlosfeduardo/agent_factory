from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from uuid import UUID
import os
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

from ..core.database import get_db
from ..services.prompt_service import PromptService


router = APIRouter(prefix="/prompts", tags=["prompts"])


# Pydantic models
class PromptCreate(BaseModel):
    name: str
    content: str
    version: int = 1


class PromptUpdate(BaseModel):
    name: str = None
    content: str = None
    version: int = None


class PromptResponse(BaseModel):
    id: UUID
    name: str
    content: str
    version: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PromptTestRequest(BaseModel):
    prompt_id: UUID
    message: str
    model: str = "gpt-3.5-turbo"
    temperature: float = 0.7
    variables: dict = {}


class PromptTestResponse(BaseModel):
    prompt_id: str
    prompt_name: str
    response: Optional[str] = None
    model_used: Optional[str] = None
    temperature: Optional[float] = None
    variables_used: dict = {}
    status: str
    error: Optional[str] = None


@router.post("/", response_model=PromptResponse)
def create_prompt(prompt: PromptCreate, db: Session = Depends(get_db)):
    """Create a new prompt"""
    service = PromptService(db)
    return service.create_prompt(
        name=prompt.name,
        content=prompt.content,
        version=prompt.version
    )


@router.get("/", response_model=List[PromptResponse])
def get_prompts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all prompts"""
    service = PromptService(db)
    return service.get_prompts(skip=skip, limit=limit)


@router.get("/{prompt_id}", response_model=PromptResponse)
def get_prompt(prompt_id: UUID, db: Session = Depends(get_db)):
    """Get a prompt by ID"""
    service = PromptService(db)
    prompt = service.get_prompt(prompt_id)
    if not prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")
    return prompt


@router.put("/{prompt_id}", response_model=PromptResponse)
def update_prompt(prompt_id: UUID, prompt: PromptUpdate, db: Session = Depends(get_db)):
    """Update a prompt"""
    service = PromptService(db)
    updated_prompt = service.update_prompt(
        prompt_id=prompt_id,
        name=prompt.name,
        content=prompt.content,
        version=prompt.version
    )
    if not updated_prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")
    return updated_prompt


@router.post("/test", response_model=PromptTestResponse)
async def test_prompt(request: PromptTestRequest, db: Session = Depends(get_db)):
    """Test a prompt with OpenAI integration"""
    try:
        service = PromptService(db)
        prompt = service.get_prompt(request.prompt_id)
        if not prompt:
            raise HTTPException(status_code=404, detail="Prompt not found")
        
        # Initialize OpenAI LLM with test parameters
        llm = ChatOpenAI(
            model=request.model,
            temperature=request.temperature,
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )
        
        # Format prompt with variables
        try:
            formatted_prompt = prompt.content.format(**request.variables)
        except KeyError as e:
            # If variables are missing, use prompt as-is but note the error
            formatted_prompt = prompt.content
            missing_var = str(e).strip("'")
            formatted_prompt += f"\n\n[WARNING: Missing variable {missing_var}]"
        
        # Create messages for OpenAI
        messages = []
        
        # Use formatted prompt as system message
        if formatted_prompt.strip():
            messages.append(SystemMessage(content=formatted_prompt))
        
        # Add user message
        messages.append(HumanMessage(content=request.message))
        
        # Call OpenAI API
        response = await llm.ainvoke(messages)
        
        return PromptTestResponse(
            prompt_id=str(prompt.id),
            prompt_name=prompt.name,
            response=response.content,
            model_used=request.model,
            temperature=request.temperature,
            variables_used=request.variables,
            status="success"
        )
        
    except Exception as e:
        return PromptTestResponse(
            prompt_id=str(request.prompt_id),
            prompt_name="Unknown",
            status="failed",
            error=str(e)
        )


@router.delete("/{prompt_id}")
def delete_prompt(prompt_id: UUID, db: Session = Depends(get_db)):
    """Delete a prompt"""
    service = PromptService(db)
    deleted = service.delete_prompt(prompt_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Prompt not found")
    return {"message": "Prompt deleted successfully"}
