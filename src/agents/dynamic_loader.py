from typing import Dict, Any, List, Optional, Callable, TypedDict
from uuid import UUID
from sqlalchemy.orm import Session
from langgraph.graph import StateGraph, START, END, MessagesState
from langchain_core.messages import HumanMessage, BaseMessage

from ..models.workflow import Workflow
from ..models.agent import Agent
from ..services.agent_service import AgentService
from ..services.workflow_service import WorkflowService
from .base_agent import ChatAgent, ToolAgent, BaseAgent


class ExtendedMessagesState(TypedDict):
    """Extended state that includes usage tracking"""
    messages: List[BaseMessage]
    usage: Dict[str, Any]


class DynamicAgentLoader:
    """Dynamically loads and creates agents from database definitions"""
    
    def __init__(self, db: Session):
        self.db = db
        self.agent_service = AgentService(db)
        self.workflow_service = WorkflowService(db)
        self._agent_cache = {}
    
    def load_agent(self, agent_id: UUID) -> BaseAgent:
        """Load an agent from the database"""
        # Check cache first
        if agent_id in self._agent_cache:
            return self._agent_cache[agent_id]
        
        # Load agent from database
        agent_config = self.agent_service.get_agent(agent_id)
        if not agent_config:
            raise ValueError(f"Agent with ID {agent_id} not found")
        
        # Create appropriate agent type based on configuration
        # This could be extended to support different agent types
        agent = ChatAgent(agent_config)
        
        # Cache the agent
        self._agent_cache[agent_id] = agent
        
        return agent
    
    def create_langgraph_from_workflow(self, workflow_id: UUID) -> StateGraph:
        """Create a LangGraph StateGraph from a workflow definition"""
        workflow = self.workflow_service.get_workflow(workflow_id)
        if not workflow:
            raise ValueError(f"Workflow with ID {workflow_id} not found")
        
        graph_definition = workflow.graph_definition
        
        # Validate graph structure
        if not self._validate_graph_structure(graph_definition):
            raise ValueError("Invalid graph structure")
        
        # Create LangGraph StateGraph with ExtendedMessagesState
        graph = StateGraph(ExtendedMessagesState)
        
        # Process nodes (agents)
        nodes = graph_definition.get("nodes", [])
        node_functions = {}
        
        for node in nodes:
            agent_id = UUID(node["agent_id"])
            node_name = node["name"]
            
            # Load the agent
            agent = self.load_agent(agent_id)
            
            # Create a wrapper function that adapts agent.invoke to work with ExtendedMessagesState
            def create_agent_node(agent_instance):
                async def agent_node(state: ExtendedMessagesState):
                    try:
                        # Get the last message from state
                        last_message = state["messages"][-1] if state["messages"] else None
                        user_message = last_message.content if last_message else ""
                        
                        # Call the agent
                        result = await agent_instance.invoke({"message": user_message})
                        
                        # Get usage information from agent result
                        usage = result.get("usage", {})
                        
                        # Aggregate usage in state
                        current_usage = state.get("usage", {
                            "input_tokens": 0,
                            "output_tokens": 0, 
                            "total_tokens": 0,
                            "total_cost_usd": 0.0
                        })
                        
                        # Add new usage to existing totals
                        new_usage = {
                            "input_tokens": current_usage["input_tokens"] + usage.get("input_tokens", 0),
                            "output_tokens": current_usage["output_tokens"] + usage.get("output_tokens", 0),
                            "total_tokens": current_usage["total_tokens"] + usage.get("total_tokens", 0),
                            "total_cost_usd": current_usage["total_cost_usd"] + usage.get("total_cost_usd", 0.0)
                        }
                        
                        # Return new message and updated usage
                        if result.get("status") == "success":
                            response_message = HumanMessage(content=result["response"])
                            return {"messages": [response_message], "usage": new_usage}
                        else:
                            error_message = HumanMessage(content=f"Error: {result.get('error', 'Unknown error')}")
                            return {"messages": [error_message], "usage": new_usage}
                            
                    except Exception as e:
                        error_message = HumanMessage(content=f"Agent error: {str(e)}")
                        return {"messages": [error_message]}
                
                return agent_node
            
            # Create and store the node function
            node_function = create_agent_node(agent)
            node_functions[node_name] = node_function
            
            # Add node to graph
            graph.add_node(node_name, node_function)
        
        # Process edges (workflow connections)
        edges = graph_definition.get("edges", [])
        entry_point = graph_definition.get("entry_point")
        exit_point = graph_definition.get("exit_point")
        
        # Add entry point
        if entry_point and entry_point in [node["name"] for node in nodes]:
            graph.add_edge(START, entry_point)
        elif nodes:  # Default to first node if no entry point specified
            graph.add_edge(START, nodes[0]["name"])
        
        # Add edges between nodes
        for edge in edges:
            from_node = edge["from"]
            to_node = edge["to"]
            
            # Add conditional edge if condition is specified
            if "condition" in edge and edge["condition"]:
                # For now, we'll add simple unconditional edges
                # In a more advanced implementation, you'd parse the condition
                graph.add_edge(from_node, to_node)
            else:
                graph.add_edge(from_node, to_node)
        
        # Add exit point
        if exit_point and exit_point in [node["name"] for node in nodes]:
            graph.add_edge(exit_point, END)
        elif nodes:  # Default to last node if no exit point specified
            last_node = nodes[-1]["name"]
            graph.add_edge(last_node, END)
        
        return graph
    
    def _validate_graph_structure(self, graph_definition: Dict[str, Any]) -> bool:
        """Validate that the graph definition is properly structured"""
        required_keys = ["nodes", "edges"]
        
        # Check required keys
        if not all(key in graph_definition for key in required_keys):
            return False
        
        nodes = graph_definition["nodes"]
        edges = graph_definition["edges"]
        
        # Validate nodes
        for node in nodes:
            if not all(key in node for key in ["name", "agent_id"]):
                return False
            
            # Validate that agent_id is a valid UUID string
            try:
                UUID(node["agent_id"])
            except (ValueError, TypeError):
                return False
        
        # Validate edges
        node_names = {node["name"] for node in nodes}
        for edge in edges:
            if not all(key in edge for key in ["from", "to"]):
                return False
            
            # Check that edge references valid nodes
            if edge["from"] not in node_names or edge["to"] not in node_names:
                return False
        
        return True
    
    def clear_cache(self):
        """Clear the agent cache"""
        self._agent_cache.clear()
    
    def get_workflow_schema(self) -> Dict[str, Any]:
        """Get the expected schema for workflow definitions"""
        return {
            "type": "object",
            "properties": {
                "nodes": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "agent_id": {"type": "string", "format": "uuid"},
                            "position": {
                                "type": "object",
                                "properties": {
                                    "x": {"type": "number"},
                                    "y": {"type": "number"}
                                }
                            }
                        },
                        "required": ["name", "agent_id"]
                    }
                },
                "edges": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "from": {"type": "string"},
                            "to": {"type": "string"},
                            "condition": {"type": "string"}
                        },
                        "required": ["from", "to"]
                    }
                },
                "entry_point": {"type": "string"},
                "exit_point": {"type": "string"}
            },
            "required": ["nodes", "edges"]
        }
