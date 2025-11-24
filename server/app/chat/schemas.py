"""
Chat Pydantic schemas
"""
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ChatSessionBase(BaseModel):
    """Base chat session schema"""
    title: Optional[str] = None
    agent_type: Optional[str] = Field(None, description="Type of agent to use (medical, code, test_prep)")
    metadata: Optional[Dict[str, Any]] = None


class ChatSessionCreate(ChatSessionBase):
    """Schema for creating a chat session"""
    pass


class ChatSessionResponse(ChatSessionBase):
    """Schema for chat session response"""
    id: str
    user_id: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class MessageBase(BaseModel):
    """Base message schema"""
    role: str = Field(..., pattern="^(user|assistant|system)$")
    content: str = Field(..., min_length=1)
    sources: Optional[List[Dict[str, Any]]] = None
    metadata: Optional[Dict[str, Any]] = None


class MessageCreate(MessageBase):
    """Schema for creating a message"""
    session_id: str


class MessageResponse(MessageBase):
    """Schema for message response"""
    id: str
    session_id: str
    timestamp: datetime
    
    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    """Schema for chat request"""
    message: str = Field(..., min_length=1)
    session_id: Optional[str] = None
    agent_type: Optional[str] = Field(None, description="Agent type (medical, code, test_prep)")
    stream: bool = Field(False, description="Stream response")


class ChatResponse(BaseModel):
    """Schema for chat response - returns the full message thread"""
    user_message: MessageResponse  # The user message that was just saved
    assistant_message: MessageResponse  # The assistant response that was just generated
    messages: List[MessageResponse]  # All messages in the thread (for sync)

