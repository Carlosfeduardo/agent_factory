from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from uuid import UUID

from ..models.workflow import Workflow


class WorkflowService:
    def __init__(self, db: Session):
        self.db = db

    def create_workflow(self, name: str, description: str = None, graph_definition: Dict[str, Any] = None) -> Workflow:
        """Create a new workflow"""
        workflow = Workflow(
            name=name,
            description=description,
            graph_definition=graph_definition or {}
        )
        self.db.add(workflow)
        self.db.commit()
        self.db.refresh(workflow)
        return workflow

    def get_workflow(self, workflow_id: UUID) -> Optional[Workflow]:
        """Get a workflow by ID"""
        return self.db.query(Workflow).filter(Workflow.id == workflow_id).first()

    def get_workflows(self, skip: int = 0, limit: int = 100) -> List[Workflow]:
        """Get all workflows with pagination"""
        return self.db.query(Workflow).offset(skip).limit(limit).all()

    def update_workflow(self, workflow_id: UUID, name: str = None, description: str = None, 
                       graph_definition: Dict[str, Any] = None) -> Optional[Workflow]:
        """Update a workflow"""
        workflow = self.get_workflow(workflow_id)
        if workflow:
            if name is not None:
                workflow.name = name
            if description is not None:
                workflow.description = description
            if graph_definition is not None:
                workflow.graph_definition = graph_definition
            self.db.commit()
            self.db.refresh(workflow)
        return workflow

    def delete_workflow(self, workflow_id: UUID) -> bool:
        """Delete a workflow"""
        workflow = self.get_workflow(workflow_id)
        if workflow:
            self.db.delete(workflow)
            self.db.commit()
            return True
        return False

    def validate_graph_definition(self, graph_definition: Dict[str, Any]) -> bool:
        """Validate if a graph definition is valid"""
        # Basic validation - could be expanded
        required_keys = ['nodes', 'edges']
        return all(key in graph_definition for key in required_keys)
