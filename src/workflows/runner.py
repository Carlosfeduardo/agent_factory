import asyncio
from typing import Dict, Any, Optional
from uuid import UUID
from datetime import datetime
from sqlalchemy.orm import Session
from langchain_core.messages import HumanMessage

from ..agents.dynamic_loader import DynamicAgentLoader
from ..services.execution_service import ExecutionService
from ..models.execution import ExecutionStatus


class WorkflowRunner:
    """Executes workflows by creating and running LangGraph instances"""
    
    def __init__(self, db: Session):
        self.db = db
        self.loader = DynamicAgentLoader(db)
        self.execution_service = ExecutionService(db)
    
    async def execute_workflow(self, workflow_id: UUID, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a workflow and return the results"""
        
        # Create execution record
        execution = self.execution_service.create_execution(workflow_id, input_data)
        
        try:
            # Mark as running
            self.execution_service.start_execution(execution.id)
            
            # Create LangGraph from workflow
            graph = self.loader.create_langgraph_from_workflow(workflow_id)
            
            # Execute the graph
            result = await self._run_graph(graph, input_data, execution.id)
            
            # Extract cost information from result
            usage = result.get("usage", {})
            input_tokens = usage.get("input_tokens", 0)
            output_tokens = usage.get("output_tokens", 0)
            total_cost = usage.get("total_cost_usd", 0.0)
            
            # Mark as completed with cost information
            self.execution_service.complete_execution_with_cost(
                execution.id, 
                result, 
                input_tokens, 
                output_tokens, 
                total_cost
            )
            
            return {
                "execution_id": str(execution.id),
                "status": "success",
                "result": result,
                "workflow_id": str(workflow_id)
            }
            
        except Exception as e:
            # Mark as failed
            error_logs = {
                "error": str(e),
                "error_type": type(e).__name__,
                "timestamp": datetime.utcnow().isoformat()
            }
            self.execution_service.fail_execution(execution.id, error_logs)
            
            return {
                "execution_id": str(execution.id),
                "status": "error",
                "error": str(e),
                "workflow_id": str(workflow_id)
            }
    
    async def _run_graph(self, graph, input_data: Dict[str, Any], execution_id: UUID) -> Dict[str, Any]:
        """Run the LangGraph StateGraph and collect results with usage tracking"""
        import logging
        
        execution_logs = []
        total_input_tokens = 0
        total_output_tokens = 0
        total_cost = 0.0
        logger = logging.getLogger(__name__)
        
        try:
            # Prepare initial state with user message
            user_message = input_data.get("message", "Please process this workflow.")
            initial_state = {
                "messages": [HumanMessage(content=user_message)]
            }
            
            execution_logs.append({
                "level": "info",
                "message": f"Starting workflow execution with input: {user_message}",
                "timestamp": datetime.utcnow().isoformat()
            })
            
            # Compile and run the graph
            compiled_graph = graph.compile()
            
            # Execute the graph
            final_state = await compiled_graph.ainvoke(initial_state)
            
            # Extract final result
            messages = final_state.get("messages", [])
            final_message = messages[-1] if messages else None
            final_output = final_message.content if final_message else "No output generated"
            
            # Try to extract cost information from the final state if available
            # The usage info should come from the agent executions within the workflow
            if isinstance(final_state, dict):
                # Check for usage information in various possible locations
                usage_info = final_state.get("usage", {})
                if usage_info:
                    total_input_tokens = usage_info.get("input_tokens", 0)
                    total_output_tokens = usage_info.get("output_tokens", 0) 
                    total_cost = usage_info.get("total_cost_usd", 0.0)
                    
                    execution_logs.append({
                        "level": "info",
                        "message": f"Usage tracked from state: {total_input_tokens + total_output_tokens} tokens, ${total_cost:.6f}",
                        "timestamp": datetime.utcnow().isoformat()
                    })
                else:
                    # If no usage in state, try to estimate from message lengths
                    # This is a fallback and won't be very accurate
                    logger.warning("No usage information found in workflow state, using fallback estimation")
                    
                    # Count approximate tokens from all messages
                    for msg in messages:
                        if hasattr(msg, 'content') and msg.content:
                            estimated_tokens = len(msg.content.split()) * 1.3  # Rough estimate
                            if hasattr(msg, 'type'):
                                if msg.type == 'human':
                                    total_input_tokens += int(estimated_tokens)
                                elif msg.type == 'ai':
                                    total_output_tokens += int(estimated_tokens)
                    
                    # Estimate cost based on model (assuming gpt-4o-mini)
                    total_cost = (total_input_tokens * 0.00015 / 1000) + (total_output_tokens * 0.0006 / 1000)
                    
                    execution_logs.append({
                        "level": "warning",
                        "message": f"Usage estimated: {total_input_tokens + total_output_tokens} tokens, ${total_cost:.6f} (not accurate)",
                        "timestamp": datetime.utcnow().isoformat()
                    })
            
            logger.info(f"Workflow {execution_id}: Total usage - Input: {total_input_tokens}, Output: {total_output_tokens}, Cost: ${total_cost}")
            
            execution_logs.append({
                "level": "info",  
                "message": f"Workflow completed successfully",
                "timestamp": datetime.utcnow().isoformat()
            })
            
            result = {
                "final_output": final_output,
                "execution_logs": execution_logs,
                "input_data": input_data,
                "execution_id": str(execution_id),
                "messages_history": [msg.content for msg in messages],
                # Cost tracking information
                "usage": {
                    "input_tokens": total_input_tokens,
                    "output_tokens": total_output_tokens,
                    "total_tokens": total_input_tokens + total_output_tokens,
                    "total_cost_usd": total_cost
                }
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Workflow {execution_id}: Error during execution: {e}")
            execution_logs.append({
                "level": "error",
                "message": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
            raise
    
    async def get_execution_status(self, execution_id: UUID) -> Optional[Dict[str, Any]]:
        """Get the current status of an execution"""
        execution = self.execution_service.get_execution(execution_id)
        
        if not execution:
            return None
        
        return {
            "execution_id": str(execution.id),
            "workflow_id": str(execution.workflow_id),
            "status": execution.status.value,
            "input": execution.input,
            "output": execution.output,
            "logs": execution.logs,
            "started_at": execution.started_at.isoformat() if execution.started_at else None,
            "finished_at": execution.finished_at.isoformat() if execution.finished_at else None
        }
    
    async def cancel_execution(self, execution_id: UUID) -> bool:
        """Cancel a running execution"""
        execution = self.execution_service.get_execution(execution_id)
        
        if not execution or execution.status != ExecutionStatus.RUNNING:
            return False
        
        # In a real implementation, you would need to actually cancel the running graph
        # For now, we'll just mark it as error
        error_logs = {
            "message": "Execution cancelled by user",
            "timestamp": datetime.utcnow().isoformat()
        }
        
        self.execution_service.fail_execution(execution_id, error_logs)
        return True
