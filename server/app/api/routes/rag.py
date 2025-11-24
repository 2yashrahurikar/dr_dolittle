"""
RAG routes: document upload and management
"""
import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from app.api.dependencies import get_current_active_user
from app.models.user import User
from app.rag.rag_service import RAGService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/rag", tags=["RAG"])

rag_service = RAGService()


@router.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user)
):
    """
    Upload and process a document for RAG
    
    Args:
        file: Uploaded file (PDF, markdown, or text)
        current_user: Current authenticated user
        
    Returns:
        Upload result with point IDs
    """
    logger.info(f"Document upload request from user {current_user.id}: {file.filename}")
    
    # Determine file type
    filename = file.filename or "unknown"
    file_ext = filename.split(".")[-1].lower()
    
    file_type_map = {
        "pdf": "pdf",
        "md": "markdown",
        "markdown": "markdown",
        "txt": "text",
        "text": "text"
    }
    
    file_type = file_type_map.get(file_ext)
    if not file_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type: {file_ext}. Supported: pdf, md, markdown, txt, text"
        )
    
    try:
        # Read file content
        file_content = await file.read()
        
        # Process and store document
        point_ids = await rag_service.process_and_store_document(
            file_content=file_content,
            filename=filename,
            file_type=file_type,
            user_id=current_user.id
        )
        
        logger.info(f"Uploaded document {filename}: {len(point_ids)} chunks stored")
        
        return {
            "success": True,
            "filename": filename,
            "file_type": file_type,
            "chunks_count": len(point_ids),
            "point_ids": point_ids
        }
        
    except Exception as e:
        logger.error(f"Error uploading document: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process document: {str(e)}"
        )


@router.delete("/documents/{filename}")
async def delete_document(
    filename: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete a document from vector store
    
    Args:
        filename: Document filename
        current_user: Current authenticated user
        
    Returns:
        Deletion result
    """
    logger.info(f"Document deletion request from user {current_user.id}: {filename}")
    
    try:
        deleted_count = await rag_service.delete_document(
            filename=filename,
            user_id=current_user.id
        )
        
        return {
            "success": True,
            "filename": filename,
            "deleted_chunks": deleted_count
        }
        
    except Exception as e:
        logger.error(f"Error deleting document: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete document: {str(e)}"
        )


@router.get("/documents")
async def list_documents(
    current_user: User = Depends(get_current_active_user)
):
    """
    List documents for current user
    
    Note: This is a placeholder. Full implementation would require
    tracking documents in MongoDB.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        List of user documents
    """
    # TODO: Implement document tracking in MongoDB
    # For now, return empty list
    return {
        "documents": [],
        "message": "Document listing will be implemented with MongoDB tracking"
    }

