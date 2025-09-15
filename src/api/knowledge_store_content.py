from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from pydantic import BaseModel
from uuid import UUID
import json

from ..core.database import get_db
from ..services.knowledge_store_service import KnowledgeStoreService


router = APIRouter(prefix="/knowledge-stores", tags=["knowledge_store_content"])


class DocumentRequest(BaseModel):
    content: str
    title: str = "Untitled Document"
    metadata: dict = {}


class DocumentResponse(BaseModel):
    success: bool
    message: str
    document_count: int


@router.post("/{ks_id}/documents", response_model=DocumentResponse)
async def add_document(
    ks_id: UUID, 
    document: DocumentRequest, 
    db: Session = Depends(get_db)
):
    """Add a document to a Knowledge Store"""
    try:
        service = KnowledgeStoreService(db)
        ks = service.get_knowledge_store(ks_id)
        
        if not ks:
            raise HTTPException(status_code=404, detail="Knowledge Store not found")
        
        # Get current config
        config = ks.config or {}
        
        # Initialize documents list if it doesn't exist
        if "documents" not in config:
            config["documents"] = []
        
        # Add new document with unique ID
        import uuid
        from datetime import datetime as dt
        new_doc = {
            "id": str(uuid.uuid4()),
            "title": document.title,
            "content": document.content,
            "metadata": document.metadata,
            "created_at": dt.utcnow().isoformat()
        }
        config["documents"].append(new_doc)
        
        # Update the Knowledge Store config directly (force SQLAlchemy to detect change)
        ks.config = dict(config)  # Create new dict to trigger change detection
        ks.updated_at = dt.utcnow()
        # Mark the config field as modified to ensure SQLAlchemy saves it
        from sqlalchemy.orm.attributes import flag_modified
        flag_modified(ks, 'config')
        db.commit()
        db.refresh(ks)
        
        return DocumentResponse(
            success=True,
            message=f"Document '{document.title}' added successfully",
            document_count=len(config["documents"])
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error adding document: {str(e)}")


@router.post("/{ks_id}/upload", response_model=DocumentResponse)
async def upload_file(
    ks_id: UUID,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a file to a Knowledge Store"""
    try:
        service = KnowledgeStoreService(db)
        ks = service.get_knowledge_store(ks_id)
        
        if not ks:
            raise HTTPException(status_code=404, detail="Knowledge Store not found")
        
        # Read file content
        content = await file.read()
        
        # Handle different file types
        if file.content_type == "application/json":
            file_content = json.loads(content.decode("utf-8"))
        else:
            file_content = content.decode("utf-8")
        
        # Get current config
        config = ks.config or {}
        
        # Initialize documents list if it doesn't exist
        if "documents" not in config:
            config["documents"] = []
        
        # Add file as document with unique ID
        import uuid
        from datetime import datetime as dt
        new_doc = {
            "id": str(uuid.uuid4()),
            "title": file.filename,
            "content": str(file_content),
            "metadata": {
                "source": "upload",
                "file_type": file.content_type,
                "file_size": len(content)
            },
            "created_at": dt.utcnow().isoformat()
        }
        config["documents"].append(new_doc)
        
        # Update the Knowledge Store config directly (force SQLAlchemy to detect change)
        ks.config = dict(config)  # Create new dict to trigger change detection
        ks.updated_at = dt.utcnow()
        # Mark the config field as modified to ensure SQLAlchemy saves it
        from sqlalchemy.orm.attributes import flag_modified
        flag_modified(ks, 'config')
        db.commit()
        db.refresh(ks)
        
        return DocumentResponse(
            success=True,
            message=f"File '{file.filename}' uploaded successfully",
            document_count=len(config["documents"])
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading file: {str(e)}")


@router.get("/{ks_id}/documents")
async def get_documents(ks_id: UUID, db: Session = Depends(get_db)):
    """Get all documents in a Knowledge Store"""
    try:
        service = KnowledgeStoreService(db)
        ks = service.get_knowledge_store(ks_id)
        
        if not ks:
            raise HTTPException(status_code=404, detail="Knowledge Store not found")
        
        config = ks.config or {}
        documents = config.get("documents", [])
        
        return {
            "knowledge_store_id": str(ks_id),
            "knowledge_store_name": ks.name,
            "document_count": len(documents),
            "documents": [
                {
                    "id": doc.get("id", str(idx)),  # Use document ID or fallback to index
                    "title": doc.get("title", "Untitled"),
                    "content": doc.get("content", ""),  # Include full content
                    "content_length": len(doc.get("content", "")),
                    "metadata": doc.get("metadata", {}),
                    "created_at": doc.get("created_at", "")
                }
                for idx, doc in enumerate(documents)
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting documents: {str(e)}")


@router.delete("/{ks_id}/documents/{doc_id}")
async def delete_document(ks_id: UUID, doc_id: str, db: Session = Depends(get_db)):
    """Delete a specific document from a Knowledge Store"""
    try:
        service = KnowledgeStoreService(db)
        ks = service.get_knowledge_store(ks_id)
        
        if not ks:
            raise HTTPException(status_code=404, detail="Knowledge Store not found")
        
        # Get current config
        config = ks.config or {}
        documents = config.get("documents", [])
        
        # Find and remove the document
        original_count = len(documents)
        documents = [doc for doc in documents if doc.get("id") != doc_id]
        
        if len(documents) == original_count:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Update config
        config["documents"] = documents
        
        # Update the Knowledge Store config directly (force SQLAlchemy to detect change)
        from datetime import datetime as dt
        ks.config = dict(config)  # Create new dict to trigger change detection
        ks.updated_at = dt.utcnow()
        # Mark the config field as modified to ensure SQLAlchemy saves it
        from sqlalchemy.orm.attributes import flag_modified
        flag_modified(ks, 'config')
        db.commit()
        db.refresh(ks)
        
        return {
            "success": True,
            "message": "Document deleted successfully",
            "document_count": len(documents)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")


@router.delete("/{ks_id}/documents")
async def clear_documents(ks_id: UUID, db: Session = Depends(get_db)):
    """Clear all documents from a Knowledge Store"""
    try:
        service = KnowledgeStoreService(db)
        ks = service.get_knowledge_store(ks_id)
        
        if not ks:
            raise HTTPException(status_code=404, detail="Knowledge Store not found")
        
        # Get current config and clear documents
        config = ks.config or {}
        config["documents"] = []
        
        # Update the Knowledge Store config directly
        from datetime import datetime as dt
        ks.config = config
        ks.updated_at = dt.utcnow()
        db.commit()
        db.refresh(ks)
        
        return {
            "success": True,
            "message": "All documents cleared successfully",
            "document_count": 0
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing documents: {str(e)}")
