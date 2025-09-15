from typing import List, Dict, Any, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from uuid import UUID

from ..core.database import get_db
from ..services.workflow_service import WorkflowService


router = APIRouter(prefix="/workflows", tags=["workflows"])


# Pydantic models
class WorkflowCreate(BaseModel):
    name: str
    description: str = None
    graph_definition: Dict[str, Any] = {}


class WorkflowUpdate(BaseModel):
    name: str = None
    description: str = None
    graph_definition: Dict[str, Any] = None


class WorkflowResponse(BaseModel):
    id: UUID
    name: str
    description: str = None
    graph_definition: Dict[str, Any]
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


@router.post("/", response_model=WorkflowResponse)
def create_workflow(workflow: WorkflowCreate, db: Session = Depends(get_db)):
    """Create a new workflow"""
    service = WorkflowService(db)
    
    # Basic validation
    if workflow.graph_definition and not service.validate_graph_definition(workflow.graph_definition):
        raise HTTPException(status_code=400, detail="Invalid graph definition")
    
    return service.create_workflow(
        name=workflow.name,
        description=workflow.description,
        graph_definition=workflow.graph_definition
    )


@router.get("/", response_model=List[WorkflowResponse])
def get_workflows(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all workflows"""
    service = WorkflowService(db)
    return service.get_workflows(skip=skip, limit=limit)


@router.get("/{workflow_id}", response_model=WorkflowResponse)
def get_workflow(workflow_id: UUID, db: Session = Depends(get_db)):
    """Get a workflow by ID"""
    service = WorkflowService(db)
    workflow = service.get_workflow(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return workflow


@router.put("/{workflow_id}", response_model=WorkflowResponse)
def update_workflow(workflow_id: UUID, workflow: WorkflowUpdate, db: Session = Depends(get_db)):
    """Update a workflow"""
    service = WorkflowService(db)
    
    # Basic validation if graph_definition is provided
    if workflow.graph_definition and not service.validate_graph_definition(workflow.graph_definition):
        raise HTTPException(status_code=400, detail="Invalid graph definition")
    
    updated_workflow = service.update_workflow(
        workflow_id=workflow_id,
        name=workflow.name,
        description=workflow.description,
        graph_definition=workflow.graph_definition
    )
    if not updated_workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return updated_workflow


@router.delete("/{workflow_id}")
def delete_workflow(workflow_id: UUID, db: Session = Depends(get_db)):
    """Delete a workflow"""
    service = WorkflowService(db)
    deleted = service.delete_workflow(workflow_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return {"message": "Workflow deleted successfully"}
