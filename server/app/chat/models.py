"""
Chat models for MongoDB
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from bson import ObjectId
from pymongo import IndexModel
from app.models.role import RoleName


class ChatSession:
    """Chat session model"""
    
    def __init__(
        self,
        id: Optional[str] = None,
        user_id: str = "",
        title: str = "",
        agent_type: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        **kwargs
    ):
        self.id = str(id) if id else None
        self.user_id = user_id
        self.title = title or f"Chat {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}"
        self.agent_type = agent_type
        self.metadata = metadata or {}
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
    
    @classmethod
    def from_dict(cls, data: dict) -> "ChatSession":
        """Create ChatSession from dictionary"""
        if "_id" in data:
            data["id"] = str(data.pop("_id"))
        return cls(**data)
    
    def to_dict(self) -> dict:
        """Convert ChatSession to dictionary"""
        session_dict = {
            "user_id": self.user_id,
            "title": self.title,
            "agent_type": self.agent_type,
            "metadata": self.metadata,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
        if self.id:
            session_dict["_id"] = ObjectId(self.id)
        return session_dict
    
    @staticmethod
    def get_indexes() -> List[IndexModel]:
        """Get MongoDB indexes for chat sessions"""
        return [
            IndexModel([("user_id", 1)]),
            IndexModel([("created_at", -1)]),
            IndexModel([("user_id", 1), ("created_at", -1)]),
        ]


class Message:
    """Chat message model"""
    
    def __init__(
        self,
        id: Optional[str] = None,
        session_id: str = "",
        role: str = "user",  # user, assistant, system
        content: str = "",
        sources: Optional[List[Dict[str, Any]]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        timestamp: Optional[datetime] = None,
        **kwargs
    ):
        self.id = str(id) if id else None
        self.session_id = session_id
        self.role = role
        self.content = content
        self.sources = sources or []
        self.metadata = metadata or {}
        self.timestamp = timestamp or datetime.utcnow()
    
    @classmethod
    def from_dict(cls, data: dict) -> "Message":
        """Create Message from dictionary"""
        if "_id" in data:
            data["id"] = str(data.pop("_id"))
        return cls(**data)
    
    def to_dict(self) -> dict:
        """Convert Message to dictionary"""
        message_dict = {
            "session_id": self.session_id,
            "role": self.role,
            "content": self.content,
            "sources": self.sources,
            "metadata": self.metadata,
            "timestamp": self.timestamp,
        }
        if self.id:
            message_dict["_id"] = ObjectId(self.id)
        return message_dict
    
    @staticmethod
    def get_indexes() -> List[IndexModel]:
        """Get MongoDB indexes for messages"""
        return [
            IndexModel([("session_id", 1)]),
            IndexModel([("session_id", 1), ("timestamp", 1)]),
            IndexModel([("timestamp", -1)]),
        ]

