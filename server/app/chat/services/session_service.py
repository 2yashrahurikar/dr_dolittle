"""
Chat session service
"""
import logging
from typing import Optional, List
from datetime import datetime
from app.core.database import get_database
from app.chat.models import ChatSession
from app.chat.schemas import ChatSessionCreate
from fastapi import HTTPException, status
from bson import ObjectId

logger = logging.getLogger(__name__)


class SessionService:
    """Service for chat session operations"""
    
    @staticmethod
    async def create_session(user_id: str, session_data: ChatSessionCreate) -> ChatSession:
        """
        Create a new chat session
        
        Args:
            user_id: User ID
            session_data: Session creation data
            
        Returns:
            Created ChatSession instance
        """
        db = get_database()
        
        # Create session
        session = ChatSession(
            user_id=user_id,
            title=session_data.title or f"Chat {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}",
            agent_type=session_data.agent_type,
            metadata=session_data.metadata or {},
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        # Save to database
        session_dict = session.to_dict()
        result = await db.chat_sessions.insert_one(session_dict)
        
        # Set session ID
        session.id = str(result.inserted_id)
        
        # Create indexes if they don't exist
        await db.chat_sessions.create_indexes(ChatSession.get_indexes())
        
        logger.info(f"Created chat session {session.id} for user {user_id}")
        return session
    
    @staticmethod
    async def get_session(session_id: str, user_id: str) -> Optional[ChatSession]:
        """
        Get chat session by ID
        
        Args:
            session_id: Session ID
            user_id: User ID (for authorization)
            
        Returns:
            ChatSession instance if found, None otherwise
        """
        db = get_database()
        
        try:
            session_doc = await db.chat_sessions.find_one({
                "_id": ObjectId(session_id),
                "user_id": user_id
            })
            
            if not session_doc:
                return None
            
            return ChatSession.from_dict(session_doc)
        except Exception as e:
            logger.error(f"Error getting session {session_id}: {e}")
            return None
    
    @staticmethod
    async def list_sessions(user_id: str, limit: int = 20, skip: int = 0) -> List[ChatSession]:
        """
        List user's chat sessions
        
        Args:
            user_id: User ID
            limit: Maximum number of sessions to return
            skip: Number of sessions to skip
            
        Returns:
            List of ChatSession instances
        """
        db = get_database()
        
        cursor = db.chat_sessions.find(
            {"user_id": user_id}
        ).sort("created_at", -1).skip(skip).limit(limit)
        
        sessions = []
        async for doc in cursor:
            sessions.append(ChatSession.from_dict(doc))
        
        return sessions
    
    @staticmethod
    async def update_session(
        session_id: str,
        user_id: str,
        title: Optional[str] = None,
        metadata: Optional[dict] = None
    ) -> Optional[ChatSession]:
        """
        Update chat session
        
        Args:
            session_id: Session ID
            user_id: User ID (for authorization)
            title: New title (optional)
            metadata: Metadata to update (optional)
            
        Returns:
            Updated ChatSession instance if found, None otherwise
        """
        db = get_database()
        
        update_data = {"updated_at": datetime.utcnow()}
        if title:
            update_data["title"] = title
        if metadata:
            update_data["metadata"] = metadata
        
        result = await db.chat_sessions.update_one(
            {"_id": ObjectId(session_id), "user_id": user_id},
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            return None
        
        # Get updated session
        return await SessionService.get_session(session_id, user_id)
    
    @staticmethod
    async def delete_session(session_id: str, user_id: str) -> bool:
        """
        Delete chat session and all its messages
        
        Args:
            session_id: Session ID
            user_id: User ID (for authorization)
            
        Returns:
            True if deleted, False otherwise
        """
        db = get_database()
        
        # Verify session belongs to user
        session = await SessionService.get_session(session_id, user_id)
        if not session:
            return False
        
        # Delete all messages in the session
        await db.messages.delete_many({"session_id": session_id})
        
        # Delete session
        result = await db.chat_sessions.delete_one({
            "_id": ObjectId(session_id),
            "user_id": user_id
        })
        
        if result.deleted_count > 0:
            logger.info(f"Deleted chat session {session_id} and its messages")
            return True
        
        return False

