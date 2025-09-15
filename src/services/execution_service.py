from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime

from ..models.execution import Execution, ExecutionStatus
from ..models.workflow import Workflow


class ExecutionService:
    def __init__(self, db: Session):
        self.db = db

    def create_execution(self, workflow_id: UUID, input_data: Dict[str, Any] = None) -> Execution:
        """Create a new execution"""
        execution = Execution(
            workflow_id=workflow_id,
            input=input_data or {},
            status=ExecutionStatus.PENDING
        )
        self.db.add(execution)
        self.db.commit()
        self.db.refresh(execution)
        return execution

    def get_execution(self, execution_id: UUID) -> Optional[Execution]:
        """Get an execution by ID"""
        return self.db.query(Execution).filter(Execution.id == execution_id).first()

    def get_executions(self, skip: int = 0, limit: int = 100) -> List[Execution]:
        """Get all executions with pagination"""
        return self.db.query(Execution).offset(skip).limit(limit).all()

    def get_executions_by_workflow(self, workflow_id: UUID, skip: int = 0, limit: int = 100) -> List[Execution]:
        """Get executions for a specific workflow"""
        return self.db.query(Execution).filter(
            Execution.workflow_id == workflow_id
        ).offset(skip).limit(limit).all()

    def update_execution_status(self, execution_id: UUID, status: ExecutionStatus, 
                               output: Dict[str, Any] = None, logs: Dict[str, Any] = None,
                               input_tokens: int = None, output_tokens: int = None, 
                               total_cost_usd: float = None) -> Optional[Execution]:
        """Update execution status and optionally output/logs/costs"""
        execution = self.get_execution(execution_id)
        if execution:
            execution.status = status
            if output is not None:
                execution.output = output
            if logs is not None:
                execution.logs = logs
            
            # Update cost information if provided
            if input_tokens is not None:
                execution.input_tokens = input_tokens
            if output_tokens is not None:
                execution.output_tokens = output_tokens
            if total_cost_usd is not None:
                execution.total_cost_usd = total_cost_usd
            
            # Set timestamps based on status
            if status == ExecutionStatus.RUNNING and not execution.started_at:
                execution.started_at = datetime.utcnow()
            elif status in [ExecutionStatus.SUCCESS, ExecutionStatus.ERROR]:
                execution.finished_at = datetime.utcnow()
                
            self.db.commit()
            self.db.refresh(execution)
        return execution

    def start_execution(self, execution_id: UUID) -> Optional[Execution]:
        """Mark execution as started"""
        return self.update_execution_status(execution_id, ExecutionStatus.RUNNING)

    def complete_execution(self, execution_id: UUID, output: Dict[str, Any]) -> Optional[Execution]:
        """Mark execution as completed with output"""
        return self.update_execution_status(execution_id, ExecutionStatus.SUCCESS, output=output)

    def complete_execution_with_cost(self, execution_id: UUID, output: Dict[str, Any], 
                                   input_tokens: int, output_tokens: int, 
                                   total_cost_usd: float) -> Optional[Execution]:
        """Mark execution as completed with output and cost information"""
        return self.update_execution_status(
            execution_id, ExecutionStatus.SUCCESS, 
            output=output, 
            input_tokens=input_tokens, 
            output_tokens=output_tokens, 
            total_cost_usd=total_cost_usd
        )

    def fail_execution(self, execution_id: UUID, error_logs: Dict[str, Any]) -> Optional[Execution]:
        """Mark execution as failed with error logs"""
        return self.update_execution_status(execution_id, ExecutionStatus.ERROR, logs=error_logs)

    def delete_execution(self, execution_id: UUID) -> bool:
        """Delete an execution"""
        execution = self.get_execution(execution_id)
        if execution:
            self.db.delete(execution)
            self.db.commit()
            return True
        return False
