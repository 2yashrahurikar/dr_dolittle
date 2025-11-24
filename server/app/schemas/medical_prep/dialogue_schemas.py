"""
Dialogue Pydantic schemas for request/response validation

These schemas are used for API request/response validation for dialogue/turn entities.
Includes schemas for TurnLog and dialogue-related requests/responses.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


# TurnLog Schemas
class TurnLogBase(BaseModel):
    """Base turn log schema"""
    turn_number: int = Field(..., ge=1, le=18, description="Candidate turn number (1-18)")
    phase: str = Field(..., min_length=1, max_length=100, description="Phase name when turn occurred")
    examiner_message: str = Field(..., min_length=1, max_length=5000, description="Examiner's message/prompt")
    candidate_message: str = Field(..., min_length=1, max_length=5000, description="Candidate's response")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="When turn occurred")
    emitted_signals: Dict[str, Any] = Field(
        default_factory=dict,
        description="Dictionary of signals emitted during this turn"
    )
    heuristic_hits: List[str] = Field(
        default_factory=list,
        max_items=50,
        description="List of heuristic check IDs that matched this turn"
    )


class TurnLogCreate(TurnLogBase):
    """Schema for creating a turn log"""
    pass


class TurnLogResponse(TurnLogBase):
    """Schema for turn log response"""
    id: Optional[str] = Field(None, description="Turn log ID")
    
    class Config:
        from_attributes = True


# Dialogue Request/Response Schemas
class DialogueMessageRequest(BaseModel):
    """Schema for sending a message in dialogue"""
    message: str = Field(..., min_length=1, max_length=5000, description="Candidate's message")
    session_id: str = Field(..., description="Session ID")


class DialogueMessageResponse(BaseModel):
    """Schema for dialogue message response"""
    turn_log: TurnLogResponse = Field(..., description="Turn log for this exchange")
    examiner_response: str = Field(..., description="Examiner's response")
    current_phase: str = Field(..., description="Current phase name")
    turn_count: int = Field(..., description="Current turn count")
    max_turns: int = Field(..., description="Maximum turns allowed")
    warning: Optional[str] = Field(
        None,
        description="Warning message (e.g., 'You have 3 turns remaining')"
    )
    is_complete: bool = Field(default=False, description="Whether session is complete")
    signals: Dict[str, Any] = Field(
        default_factory=dict,
        description="Signals emitted during this turn"
    )


class InformationRequestRequest(BaseModel):
    """Schema for requesting information"""
    disclosure_type: str = Field(
        ...,
        pattern="^(HPI|ROS|PE|Labs|Imaging|Cultures|Photos|OR_Findings|Path)$",
        description="Type of information requested"
    )
    session_id: str = Field(..., description="Session ID")


class InformationRequestResponse(BaseModel):
    """Schema for information request response"""
    disclosure_type: str = Field(..., description="Type of information requested")
    information: Optional[Dict] = Field(None, description="Disclosed information (if available)")
    message: str = Field(..., description="Response message")
    is_allowed: bool = Field(..., description="Whether information is allowed in current phase")


class ParseInfoRequest(BaseModel):
    """Schema for parsing information request from message"""
    message: str = Field(..., min_length=1, max_length=5000, description="Candidate message to parse")


class PhaseTransitionRequest(BaseModel):
    """Schema for requesting phase transition"""
    target_phase: str = Field(..., min_length=1, max_length=100, description="Target phase name")
    session_id: str = Field(..., description="Session ID")


class PhaseTransitionResponse(BaseModel):
    """Schema for phase transition response"""
    from_phase: str = Field(..., description="Phase transitioned from")
    to_phase: str = Field(..., description="Phase transitioned to")
    transition_method: str = Field(..., description="How transition occurred")
    message: str = Field(..., description="Response message")
    is_successful: bool = Field(..., description="Whether transition was successful")

