"""
Chat routes: sessions, messages, and chat
"""
import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from app.chat.schemas import (
    ChatSessionCreate,
    ChatSessionResponse,
    MessageCreate,
    MessageResponse,
    ChatRequest,
    ChatResponse
)
from app.chat.services.session_service import SessionService
from app.chat.services.message_service import MessageService
from app.chat.services.llm_service import LLMService
from app.api.dependencies import get_current_active_user
from app.models.user import User

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/sessions", response_model=ChatSessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    session_data: ChatSessionCreate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a new chat session
    
    Args:
        session_data: Session creation data
        current_user: Current authenticated user
        
    Returns:
        Created chat session
    """
    logger.info(f"Creating chat session for user {current_user.id}")
    
    try:
        session = await SessionService.create_session(
            user_id=current_user.id,
            session_data=session_data
        )
        
        return ChatSessionResponse(
            id=session.id,
            user_id=session.user_id,
            title=session.title,
            agent_type=session.agent_type,
            metadata=session.metadata,
            created_at=session.created_at,
            updated_at=session.updated_at
        )
    except Exception as e:
        logger.error(f"Error creating chat session: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create chat session: {str(e)}"
        )


@router.get("/sessions", response_model=List[ChatSessionResponse])
async def list_sessions(
    limit: int = 20,
    skip: int = 0,
    current_user: User = Depends(get_current_active_user)
):
    """
    List user's chat sessions
    
    Args:
        limit: Maximum number of sessions to return
        skip: Number of sessions to skip
        current_user: Current authenticated user
        
    Returns:
        List of chat sessions
    """
    sessions = await SessionService.list_sessions(
        user_id=current_user.id,
        limit=limit,
        skip=skip
    )
    
    return [
        ChatSessionResponse(
            id=session.id,
            user_id=session.user_id,
            title=session.title,
            agent_type=session.agent_type,
            metadata=session.metadata,
            created_at=session.created_at,
            updated_at=session.updated_at
        )
        for session in sessions
    ]


@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_session(
    session_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get chat session by ID
    
    Args:
        session_id: Session ID
        current_user: Current authenticated user
        
    Returns:
        Chat session
    """
    session = await SessionService.get_session(session_id, current_user.id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    return ChatSessionResponse(
        id=session.id,
        user_id=session.user_id,
        title=session.title,
        agent_type=session.agent_type,
        metadata=session.metadata,
        created_at=session.created_at,
        updated_at=session.updated_at
    )


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(
    session_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete chat session and all its messages
    
    Args:
        session_id: Session ID
        current_user: Current authenticated user
    """
    deleted = await SessionService.delete_session(session_id, current_user.id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )


@router.get("/sessions/{session_id}/messages", response_model=List[MessageResponse])
async def get_messages(
    session_id: str,
    limit: int = 50,
    skip: int = 0,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get messages for a chat session
    
    Args:
        session_id: Session ID
        limit: Maximum number of messages to return
        skip: Number of messages to skip
        current_user: Current authenticated user
        
    Returns:
        List of messages
    """
    # Verify session belongs to user
    session = await SessionService.get_session(session_id, current_user.id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    messages = await MessageService.get_messages(
        session_id=session_id,
        limit=limit,
        skip=skip
    )
    
    return [
        MessageResponse(
            id=msg.id,
            session_id=msg.session_id,
            role=msg.role,
            content=msg.content,
            sources=msg.sources,
            metadata=msg.metadata,
            timestamp=msg.timestamp
        )
        for msg in messages
    ]


@router.post("/messages", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def create_message(
    message_data: MessageCreate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a new message in a chat session
    
    Args:
        message_data: Message creation data
        current_user: Current authenticated user
        
    Returns:
        Created message
    """
    # Verify session belongs to user
    session = await SessionService.get_session(message_data.session_id, current_user.id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    message = await MessageService.create_message(message_data)
    
    return MessageResponse(
        id=message.id,
        session_id=message.session_id,
        role=message.role,
        content=message.content,
        sources=message.sources,
        metadata=message.metadata,
        timestamp=message.timestamp
    )


@router.post("/send", response_model=ChatResponse)
async def send_message(
    chat_request: ChatRequest,
    current_user: User = Depends(get_current_active_user)
):
    """
    Send a message and get AI response with RAG
    
    Args:
        chat_request: Chat request data
        current_user: Current authenticated user
        
    Returns:
        Chat response with assistant message
    """
    logger.info(f"Chat request from user {current_user.id}: session={chat_request.session_id}")
    
    try:
        # Get or create session
        if chat_request.session_id:
            session = await SessionService.get_session(chat_request.session_id, current_user.id)
            if not session:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Chat session not found"
                )
        else:
            # Create new session
            session_data = ChatSessionCreate(
                agent_type=chat_request.agent_type,
                title=f"Chat {chat_request.message[:30]}..."
            )
            session = await SessionService.create_session(current_user.id, session_data)
        
        # Save user message
        user_message = await MessageService.create_message(
            MessageCreate(
                session_id=session.id,
                role="user",
                content=chat_request.message
            )
        )
        
        # Get conversation history
        conversation_history = await MessageService.get_messages(
            session_id=session.id,
            limit=10
        )
        history_dicts = [
            {"role": msg.role, "content": msg.content}
            for msg in conversation_history
        ]
        
        # Generate AI response using LLM service with RAG
        llm_service = LLMService()
        llm_response = await llm_service.generate_response(
            user_message=chat_request.message,
            conversation_history=history_dicts,
            use_rag=True,
            user_id=current_user.id
        )
        
        # Save assistant message
        assistant_message = await MessageService.create_message(
            MessageCreate(
                session_id=session.id,
                role="assistant",
                content=llm_response['content'],
                sources=llm_response.get('sources', []),
                metadata={
                    "agent_type": chat_request.agent_type,
                    "used_rag": True if llm_response.get('sources') else False
                }
            )
        )
        
        # Get all messages in the thread for sync
        all_messages = await MessageService.get_messages(
            session_id=session.id,
            limit=100  # Return all messages in thread
        )
        
        return ChatResponse(
            user_message=MessageResponse(
                id=user_message.id,
                session_id=user_message.session_id,
                role=user_message.role,
                content=user_message.content,
                sources=user_message.sources,
                metadata=user_message.metadata,
                timestamp=user_message.timestamp
            ),
            assistant_message=MessageResponse(
                id=assistant_message.id,
                session_id=assistant_message.session_id,
                role=assistant_message.role,
                content=assistant_message.content,
                sources=assistant_message.sources,
                metadata=assistant_message.metadata,
                timestamp=assistant_message.timestamp
            ),
            messages=[
                MessageResponse(
                    id=msg.id,
                    session_id=msg.session_id,
                    role=msg.role,
                    content=msg.content,
                    sources=msg.sources,
                    metadata=msg.metadata,
                    timestamp=msg.timestamp
                )
                for msg in all_messages
            ]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing chat request: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process chat request: {str(e)}"
        )

