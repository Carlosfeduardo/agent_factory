from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from uuid import UUID

from ..core.database import get_db
from ..workflows.runner import WorkflowRunner


router = APIRouter(prefix="/workflow-execution", tags=["workflow_execution"])


# Pydantic models
class WorkflowExecutionRequest(BaseModel):
    workflow_id: UUID
    input_data: Dict[str, Any] = {"message": "Execute this workflow"}


class WorkflowExecutionResponse(BaseModel):
    execution_id: str
    status: str
    result: Optional[Dict[str, Any]] = None
    workflow_id: str
    error: Optional[str] = None


class AgentTestRequest(BaseModel):
    agent_id: UUID
    message: str
    

class AgentTestResponse(BaseModel):
    agent_id: str
    agent_name: str
    response: Optional[str] = None
    model_used: Optional[str] = None
    temperature: Optional[float] = None
    context_used: bool = False
    status: str
    error: Optional[str] = None


@router.post("/execute", response_model=WorkflowExecutionResponse)
async def execute_workflow(request: WorkflowExecutionRequest, db: Session = Depends(get_db)):
    """Execute a workflow with real LangGraph and OpenAI integration"""
    try:
        runner = WorkflowRunner(db)
        result = await runner.execute_workflow(request.workflow_id, request.input_data)
        
        return WorkflowExecutionResponse(
            execution_id=result["execution_id"],
            status=result["status"],
            result=result.get("result"),
            workflow_id=result["workflow_id"],
            error=result.get("error")
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Workflow execution failed: {str(e)}")


@router.get("/status/{execution_id}")
async def get_execution_status(execution_id: UUID, db: Session = Depends(get_db)):
    """Get the status of a workflow execution"""
    try:
        runner = WorkflowRunner(db)
        status = await runner.get_execution_status(execution_id)
        
        if not status:
            raise HTTPException(status_code=404, detail="Execution not found")
        
        return status
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get execution status: {str(e)}")


@router.post("/test-agent", response_model=AgentTestResponse)
async def test_agent(request: AgentTestRequest, db: Session = Depends(get_db)):
    """Test an individual agent with OpenAI integration"""
    try:
        from ..agents.dynamic_loader import DynamicAgentLoader
        
        loader = DynamicAgentLoader(db)
        agent = loader.load_agent(request.agent_id)
        
        # Test the agent
        result = await agent.invoke({"message": request.message})
        
        return AgentTestResponse(
            agent_id=result.get("agent_id", str(request.agent_id)),
            agent_name=result.get("agent_name", "Unknown"),
            response=result.get("response"),
            model_used=result.get("model_used"),
            temperature=result.get("temperature"),
            context_used=result.get("context_used", False),
            status=result.get("status", "unknown"),
            error=result.get("error")
        )
        
    except Exception as e:
        return AgentTestResponse(
            agent_id=str(request.agent_id),
            agent_name="Unknown",
            status="failed",
            error=str(e)
        )


@router.post("/cancel/{execution_id}")
async def cancel_execution(execution_id: UUID, db: Session = Depends(get_db)):
    """Cancel a running workflow execution"""
    try:
        runner = WorkflowRunner(db)
        success = await runner.cancel_execution(execution_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Execution not found or not cancellable")
        
        return {"message": "Execution cancelled successfully", "execution_id": str(execution_id)}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to cancel execution: {str(e)}")
