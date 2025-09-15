from typing import Dict, Any, List, Optional, Tuple
from abc import ABC, abstractmethod
import os
import logging
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader
from langchain_community.callbacks.manager import get_openai_callback

from ..models.agent import Agent
from ..models.knowledge_store import KnowledgeStore
from ..core.cost_calculator import CostCalculator

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Base class for all agents in the system"""
    
    def __init__(self, agent_config: Agent):
        self.agent_config = agent_config
        self.model_name = agent_config.model
        self.temperature = agent_config.temperature
        self.prompt_template = agent_config.prompt.content if agent_config.prompt else ""
        self.knowledge_stores = agent_config.rag_knowledge_stores
        
        # Initialize OpenAI LLM
        self.llm = ChatOpenAI(
            model=self.model_name,
            temperature=self.temperature,
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )
        
        # Initialize embeddings for RAG
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )
        
    @abstractmethod
    async def invoke(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the agent with given input"""
        pass
    
    def format_prompt(self, input_data: Dict[str, Any]) -> str:
        """Format the prompt template with input data"""
        try:
            return self.prompt_template.format(**input_data)
        except KeyError as e:
            # Handle missing variables gracefully
            return self.prompt_template
    
    async def get_rag_context(self, query: str) -> str:
        """Get RAG context from knowledge stores"""
        context_parts = []
        
        for ks in self.knowledge_stores:
            try:
                # Get the retriever for this knowledge store
                retriever = await self._get_retriever(ks)
                if retriever:
                    # Query the knowledge store using async method
                    try:
                        docs = await retriever.ainvoke(query)
                    except AttributeError:
                        # Fallback to sync method if async not available
                        docs = retriever.invoke(query)
                    
                    if docs:
                        # Format the retrieved documents
                        ks_context = f"=== {ks.name} ===\n"
                        for i, doc in enumerate(docs[:3]):  # Top 3 results
                            content = doc.page_content if hasattr(doc, 'page_content') else str(doc)
                            ks_context += f"Document {i+1}: {content[:500]}...\n"
                        context_parts.append(ks_context)
            except Exception as e:
                print(f"Error retrieving from {ks.name}: {e}")
                import traceback
                print(f"Full traceback: {traceback.format_exc()}")
                # Continue with other knowledge stores
                continue
        
        return "\n\n".join(context_parts)
    
    async def _get_retriever(self, ks: KnowledgeStore):
        """Get retriever for a knowledge store based on its config"""
        config = ks.config or {}
        ks_type = config.get("type", "vectordb")
        
        if ks_type == "vectordb":
            # Create a simple in-memory vector store for demo
            # In production, this would be persistent storage
            try:
                # Get documents from Knowledge Store config
                ks_documents = config.get("documents", [])
                print(f"Knowledge Store {ks.name}: Found {len(ks_documents)} documents")
                
                if ks_documents:
                    # Use real documents from the Knowledge Store
                    real_docs = []
                    for doc in ks_documents:
                        content = doc.get("content", "")
                        title = doc.get("title", "Untitled")
                        if content.strip():
                            # Include title in the content for better context
                            full_content = f"Title: {title}\n\n{content}"
                            real_docs.append(full_content)
                    
                    print(f"Knowledge Store {ks.name}: Extracted {len(real_docs)} non-empty documents")
                else:
                    # Fallback to sample documents for demo
                    real_docs = [
                        f"Knowledge from {ks.name} ({config.get('domain', 'general')}): " + 
                        "This knowledge store contains domain-specific information. " +
                        "Add real documents using the /knowledge-stores/{id}/documents endpoint.",
                        
                        f"RAG Context from {ks.name}: " +
                        "This knowledge store provides contextual information " +
                        "that helps the AI agent provide more accurate and specific responses.",
                        
                        f"Domain: {config.get('domain', 'general')} - {ks.description or 'No description'}"
                    ]
                    print(f"Knowledge Store {ks.name}: Using fallback documents")
                
                if not real_docs:
                    print(f"Knowledge Store {ks.name}: No documents available")
                    return None
                
                # Split and create vector store
                text_splitter = RecursiveCharacterTextSplitter(
                    chunk_size=1000,  # Increased chunk size for better context
                    chunk_overlap=100
                )
                
                texts = []
                metadatas = []
                for doc in real_docs:
                    if doc.strip():  # Only process non-empty documents
                        chunks = text_splitter.split_text(doc)
                        texts.extend(chunks)
                        # Add metadata for each chunk
                        metadatas.extend([{"source": ks.name}] * len(chunks))
                
                print(f"Knowledge Store {ks.name}: Created {len(texts)} text chunks")
                
                if texts:
                    vectorstore = FAISS.from_texts(texts, self.embeddings, metadatas=metadatas)
                    return vectorstore.as_retriever(search_kwargs={"k": 5})  # Increased k for more results
                    
            except Exception as e:
                print(f"Error creating retriever for {ks.name}: {e}")
                import traceback
                print(f"Full traceback: {traceback.format_exc()}")
                return None
        
        return None


class ChatAgent(BaseAgent):
    """Standard chat agent implementation"""
    
    async def invoke(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the chat agent with real OpenAI integration and accurate cost tracking"""
        try:
            # Get the user message
            user_message = input_data.get("message", "")
            
            # Add RAG context if knowledge stores are configured
            context = ""
            if self.knowledge_stores and user_message:
                context = await self.get_rag_context(user_message)
            
            # Create messages for OpenAI
            messages = []
            
            # System message with prompt template
            system_content = ""
            if self.prompt_template:
                try:
                    # Prepare template variables (avoid conflicts)
                    template_vars = {
                        "context": context,
                        "question": user_message,
                        "user_message": user_message,  # Alternative variable name
                        "query": user_message  # Another alternative
                    }
                    system_content = self.prompt_template.format(**template_vars)
                    messages.append(SystemMessage(content=system_content))
                    logger.info(f"Agent {self.agent_config.name}: Using template with RAG context ({len(context)} chars)")
                except KeyError as e:
                    logger.warning(f"Agent {self.agent_config.name}: Template formatting failed: {e}")
                    # Fallback if template formatting fails
                    system_content = f"{self.prompt_template}\n\nContext from Knowledge Stores:\n{context}\n\nUser Question: {user_message}"
                    messages.append(SystemMessage(content=system_content))
            elif context:
                # Fallback system message if no template
                system_content = f"Use this context from knowledge stores to answer questions accurately:\n\n{context}\n\nPlease provide detailed and specific answers based on the context above."
                messages.append(SystemMessage(content=system_content))
                logger.info(f"Agent {self.agent_config.name}: Using fallback prompt with RAG context ({len(context)} chars)")
            else:
                logger.info(f"Agent {self.agent_config.name}: No context available, using basic prompt")
            
            # User message
            messages.append(HumanMessage(content=user_message))
            
            # Use OpenAI callback to accurately capture token usage and costs
            with get_openai_callback() as cb:
                # Call OpenAI API
                response = await self.llm.ainvoke(messages)
                
                # Get accurate token usage from callback
                input_tokens = cb.prompt_tokens
                output_tokens = cb.completion_tokens
                total_cost = cb.total_cost
                
                logger.info(f"Agent {self.agent_config.name}: Usage - Input: {input_tokens}, Output: {output_tokens}, Cost: ${total_cost}")
                
                return {
                    "agent_id": str(self.agent_config.id),
                    "agent_name": self.agent_config.name,
                    "response": response.content,
                    "model_used": self.model_name,
                    "temperature": self.temperature,
                    "context_used": bool(context),
                    "status": "success",
                    # Accurate cost tracking from OpenAI callback
                    "usage": {
                        "input_tokens": input_tokens,
                        "output_tokens": output_tokens,
                        "total_tokens": input_tokens + output_tokens,
                        "total_cost_usd": total_cost
                    }
                }
            
        except Exception as e:
            logger.error(f"Agent {self.agent_config.name}: Error during execution: {e}")
            return {
                "agent_id": str(self.agent_config.id),
                "agent_name": self.agent_config.name,
                "error": str(e),
                "status": "failed",
                "usage": {
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "total_tokens": 0,
                    "total_cost_usd": 0.0
                }
            }


class ToolAgent(BaseAgent):
    """Agent that can use tools/functions"""
    
    def __init__(self, agent_config: Agent, tools: List[Any] = None):
        super().__init__(agent_config)
        self.tools = tools or []
    
    async def invoke(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the tool agent"""
        try:
            # Similar to ChatAgent but with tool calling capabilities
            # This would integrate with LangChain's tool calling features
            
            response = f"Tool agent {self.agent_config.name} executed with {len(self.tools)} tools available"
            
            return {
                "agent_id": str(self.agent_config.id),
                "agent_name": self.agent_config.name,
                "response": response,
                "tools_used": [],
                "status": "success"
            }
            
        except Exception as e:
            return {
                "agent_id": str(self.agent_config.id),
                "agent_name": self.agent_config.name,
                "error": str(e),
                "status": "failed"
            }
