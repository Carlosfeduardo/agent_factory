import pytest
from uuid import uuid4
from src.models.agent import Agent
from src.models.prompt import Prompt
from src.services.agent_service import AgentService


def test_create_agent(db_session):
    """Test creating an agent"""
    service = AgentService(db_session)
    
    agent = service.create_agent(
        name="Test Agent",
        description="A test agent",
        model="gpt-3.5-turbo",
        temperature=0.7
    )
    
    assert agent.id is not None
    assert agent.name == "Test Agent"
    assert agent.description == "A test agent"
    assert agent.model == "gpt-3.5-turbo"
    assert agent.temperature == 0.7


def test_create_agent_with_prompt(db_session):
    """Test creating an agent with a prompt"""
    service = AgentService(db_session)
    
    # First create a prompt
    prompt = Prompt(
        name="Test Prompt",
        content="You are a helpful assistant. {message}",
        version=1
    )
    db_session.add(prompt)
    db_session.commit()
    
    # Create agent with the prompt
    agent = service.create_agent(
        name="Test Agent with Prompt",
        description="A test agent with prompt",
        prompt_id=prompt.id
    )
    
    assert agent.prompt_id == prompt.id
    assert agent.prompt.name == "Test Prompt"


def test_get_agent(db_session):
    """Test getting an agent by ID"""
    service = AgentService(db_session)
    
    # Create an agent
    agent = service.create_agent(name="Test Agent")
    agent_id = agent.id
    
    # Retrieve the agent
    retrieved_agent = service.get_agent(agent_id)
    
    assert retrieved_agent is not None
    assert retrieved_agent.id == agent_id
    assert retrieved_agent.name == "Test Agent"


def test_get_nonexistent_agent(db_session):
    """Test getting a non-existent agent"""
    service = AgentService(db_session)
    
    # Try to get an agent that doesn't exist
    agent = service.get_agent(uuid4())
    
    assert agent is None


def test_update_agent(db_session):
    """Test updating an agent"""
    service = AgentService(db_session)
    
    # Create an agent
    agent = service.create_agent(name="Original Name")
    agent_id = agent.id
    
    # Update the agent
    updated_agent = service.update_agent(
        agent_id=agent_id,
        name="Updated Name",
        temperature=0.9
    )
    
    assert updated_agent.name == "Updated Name"
    assert updated_agent.temperature == 0.9


def test_delete_agent(db_session):
    """Test deleting an agent"""
    service = AgentService(db_session)
    
    # Create an agent
    agent = service.create_agent(name="Agent to Delete")
    agent_id = agent.id
    
    # Delete the agent
    deleted = service.delete_agent(agent_id)
    
    assert deleted is True
    
    # Verify it's deleted
    retrieved_agent = service.get_agent(agent_id)
    assert retrieved_agent is None


def test_get_agents_pagination(db_session):
    """Test getting agents with pagination"""
    service = AgentService(db_session)
    
    # Create multiple agents
    for i in range(5):
        service.create_agent(name=f"Agent {i}")
    
    # Get first page
    agents_page_1 = service.get_agents(skip=0, limit=3)
    assert len(agents_page_1) == 3
    
    # Get second page
    agents_page_2 = service.get_agents(skip=3, limit=3)
    assert len(agents_page_2) == 2
