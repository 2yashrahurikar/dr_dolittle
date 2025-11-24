"""
Chat message service
"""
import logging
from typing import Optional, List
from datetime import datetime
from app.core.database import get_database
from app.chat.models import Message
from app.chat.schemas import MessageCreate
from fastapi import HTTPException, status
from bson import ObjectId

logger = logging.getLogger(__name__)


class MessageService:
    """Service for chat message operations"""
    
    @staticmethod
    async def create_message(message_data: MessageCreate) -> Message:
        """
        Create a new message
        
        Args:
            message_data: Message creation data
            
        Returns:
            Created Message instance
        """
        db = get_database()
        
        # Verify session exists
        from app.chat.services.session_service import SessionService
        session = await SessionService.get_session(message_data.session_id, "")
        if not session:
            # Check if session exists (without user check for internal use)
            session_doc = await db.chat_sessions.find_one({
                "_id": ObjectId(message_data.session_id)
            })
            if not session_doc:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Chat session not found"
                )
        
        # Create message
        message = Message(
            session_id=message_data.session_id,
            role=message_data.role,
            content=message_data.content,
            sources=message_data.sources or [],
            metadata=message_data.metadata or {},
            timestamp=datetime.utcnow()
        )
        
        # Save to database
        message_dict = message.to_dict()
        result = await db.messages.insert_one(message_dict)
        
        # Set message ID
        message.id = str(result.inserted_id)
        
        # Create indexes if they don't exist
        await db.messages.create_indexes(Message.get_indexes())
        
        # Update session updated_at
        await db.chat_sessions.update_one(
            {"_id": ObjectId(message_data.session_id)},
            {"$set": {"updated_at": datetime.utcnow()}}
        )
        
        logger.debug(f"Created message {message.id} in session {message_data.session_id}")
        return message
    
    @staticmethod
    async def get_messages(
        session_id: str,
        limit: int = 50,
        skip: int = 0
    ) -> List[Message]:
        """
        Get messages for a chat session
        
        Args:
            session_id: Session ID
            limit: Maximum number of messages to return
            skip: Number of messages to skip
            
        Returns:
            List of Message instances
        """
        db = get_database()
        
        cursor = db.messages.find(
            {"session_id": session_id}
        ).sort("timestamp", 1).skip(skip).limit(limit)
        
        messages = []
        async for doc in cursor:
            messages.append(Message.from_dict(doc))
        
        return messages
    
    @staticmethod
    async def get_message(message_id: str) -> Optional[Message]:
        """
        Get message by ID
        
        Args:
            message_id: Message ID
            
        Returns:
            Message instance if found, None otherwise
        """
        db = get_database()
        
        try:
            message_doc = await db.messages.find_one({"_id": ObjectId(message_id)})
            if not message_doc:
                return None
            
            return Message.from_dict(message_doc)
        except Exception as e:
            logger.error(f"Error getting message {message_id}: {e}")
            return None
    
    @staticmethod
    async def get_conversation_context(session_id: str, max_messages: int = 20) -> str:
        """
        Get conversation context for LLM
        
        Args:
            session_id: Session ID
            max_messages: Maximum number of messages to include
            
        Returns:
            Formatted conversation context string
        """
        messages = await MessageService.get_messages(
            session_id=session_id,
            limit=max_messages,
            skip=0
        )
        
        context_parts = []
        for msg in messages:
            role_label = "User" if msg.role == "user" else "Assistant"
            context_parts.append(f"{role_label}: {msg.content}")
        
        return "\n\n".join(context_parts)
    
    @staticmethod
    async def delete_message(message_id: str) -> bool:
        """
        Delete a message
        
        Args:
            message_id: Message ID
            
        Returns:
            True if deleted, False otherwise
        """
        db = get_database()
        
        result = await db.messages.delete_one({"_id": ObjectId(message_id)})
        
        return result.deleted_count > 0

