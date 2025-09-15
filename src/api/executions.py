from typing import List, Dict, Any, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from uuid import UUID

from ..core.database import get_db
from ..services.execution_service import ExecutionService
from ..models.execution import ExecutionStatus


router = APIRouter(prefix="/executions", tags=["executions"])


# Pydantic models
class ExecutionCreate(BaseModel):
    workflow_id: UUID
    input: Dict[str, Any] = {}


class ExecutionResponse(BaseModel):
    id: UUID
    workflow_id: UUID
    input: Dict[str, Any]
    status: str
    output: Optional[Dict[str, Any]] = None
    logs: Optional[Dict[str, Any]] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    # Cost tracking fields
    input_tokens: Optional[int] = 0
    output_tokens: Optional[int] = 0
    total_cost_usd: Optional[float] = 0.0

    class Config:
        from_attributes = True


@router.post("/", response_model=ExecutionResponse)
def create_execution(execution: ExecutionCreate, db: Session = Depends(get_db)):
    """Create a new execution"""
    service = ExecutionService(db)
    return service.create_execution(
        workflow_id=execution.workflow_id,
        input_data=execution.input
    )


@router.get("/", response_model=List[ExecutionResponse])
def get_executions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all executions"""
    service = ExecutionService(db)
    return service.get_executions(skip=skip, limit=limit)


@router.get("/{execution_id}", response_model=ExecutionResponse)
def get_execution(execution_id: UUID, db: Session = Depends(get_db)):
    """Get an execution by ID"""
    service = ExecutionService(db)
    execution = service.get_execution(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")
    return execution


@router.get("/workflow/{workflow_id}", response_model=List[ExecutionResponse])
def get_executions_by_workflow(workflow_id: UUID, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get executions for a specific workflow"""
    service = ExecutionService(db)
    return service.get_executions_by_workflow(workflow_id, skip=skip, limit=limit)


@router.post("/{execution_id}/start")
def start_execution(execution_id: UUID, db: Session = Depends(get_db)):
    """Start an execution"""
    service = ExecutionService(db)
    execution = service.start_execution(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")
    return {"message": "Execution started", "execution_id": execution_id}


@router.post("/{execution_id}/complete")
def complete_execution(execution_id: UUID, output: Dict[str, Any], db: Session = Depends(get_db)):
    """Complete an execution with output"""
    service = ExecutionService(db)
    execution = service.complete_execution(execution_id, output)
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")
    return {"message": "Execution completed", "execution_id": execution_id}


@router.post("/{execution_id}/fail")
def fail_execution(execution_id: UUID, error_logs: Dict[str, Any], db: Session = Depends(get_db)):
    """Mark an execution as failed with error logs"""
    service = ExecutionService(db)
    execution = service.fail_execution(execution_id, error_logs)
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")
    return {"message": "Execution marked as failed", "execution_id": execution_id}


@router.delete("/{execution_id}")
def delete_execution(execution_id: UUID, db: Session = Depends(get_db)):
    """Delete an execution"""
    service = ExecutionService(db)
    deleted = service.delete_execution(execution_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Execution not found")
    return {"message": "Execution deleted successfully"}
