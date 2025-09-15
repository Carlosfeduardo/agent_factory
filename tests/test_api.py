import pytest
from uuid import uuid4


def test_root_endpoint(client):
    """Test the root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    
    data = response.json()
    assert "message" in data
    assert "version" in data


def test_health_check(client):
    """Test the health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "healthy"


def test_create_prompt(client):
    """Test creating a prompt via API"""
    prompt_data = {
        "name": "Test Prompt",
        "content": "You are a helpful assistant. Answer: {question}",
        "version": 1
    }
    
    response = client.post("/api/v1/prompts/", json=prompt_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["name"] == prompt_data["name"]
    assert data["content"] == prompt_data["content"]
    assert data["version"] == prompt_data["version"]
    assert "id" in data


def test_get_prompts(client):
    """Test getting prompts via API"""
    # First create a prompt
    prompt_data = {
        "name": "Test Prompt",
        "content": "Test content",
        "version": 1
    }
    create_response = client.post("/api/v1/prompts/", json=prompt_data)
    
    # Then get all prompts
    response = client.get("/api/v1/prompts/")
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1


def test_create_agent(client):
    """Test creating an agent via API"""
    agent_data = {
        "name": "Test Agent",
        "description": "A test agent",
        "model": "gpt-3.5-turbo",
        "temperature": 0.7
    }
    
    response = client.post("/api/v1/agents/", json=agent_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["name"] == agent_data["name"]
    assert data["description"] == agent_data["description"]
    assert data["model"] == agent_data["model"]
    assert data["temperature"] == agent_data["temperature"]
    assert "id" in data


def test_create_knowledge_store(client):
    """Test creating a knowledge store via API"""
    ks_data = {
        "name": "Test Knowledge Store",
        "description": "A test knowledge store",
        "config": {"type": "vectordb", "uri": "test://localhost"}
    }
    
    response = client.post("/api/v1/knowledge-stores/", json=ks_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["name"] == ks_data["name"]
    assert data["description"] == ks_data["description"]
    assert data["config"] == ks_data["config"]
    assert "id" in data


def test_create_workflow(client):
    """Test creating a workflow via API"""
    workflow_data = {
        "name": "Test Workflow",
        "description": "A test workflow",
        "graph_definition": {
            "nodes": [
                {"name": "start", "agent_id": str(uuid4())},
                {"name": "end", "agent_id": str(uuid4())}
            ],
            "edges": [
                {"from": "start", "to": "end"}
            ]
        }
    }
    
    response = client.post("/api/v1/workflows/", json=workflow_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["name"] == workflow_data["name"]
    assert data["description"] == workflow_data["description"]
    assert "id" in data


def test_agent_not_found(client):
    """Test getting a non-existent agent"""
    fake_id = str(uuid4())
    response = client.get(f"/api/v1/agents/{fake_id}")
    assert response.status_code == 404
    
    data = response.json()
    assert "not found" in data["detail"].lower()
