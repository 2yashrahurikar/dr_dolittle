"""
Session Pydantic schemas for request/response validation

These schemas are used for API request/response validation for Session entities.
Includes schemas for Session and PhaseTransition.
"""
from datetime import datetime
from typing import Optional, List, Dict
from pydantic import BaseModel, Field
from app.models.medical_prep.session import SessionStatus, EvaluationStatus


# PhaseTransition Schemas
class PhaseTransitionBase(BaseModel):
    """Base phase transition schema"""
    from_phase: str = Field(..., min_length=1, max_length=100, description="Phase name transitioned from")
    to_phase: str = Field(..., min_length=1, max_length=100, description="Phase name transitioned to")
    transition_method: str = Field(
        default="examiner_determined",
        pattern="^(explicit|nlp_detected|time_limit|examiner_determined)$",
        description="How transition occurred"
    )
    timestamp: datetime = Field(..., description="When transition occurred")
    turn_number: int = Field(..., ge=0, description="Turn number when transition occurred")


class PhaseTransitionCreate(PhaseTransitionBase):
    """Schema for creating phase transition"""
    pass


class PhaseTransitionResponse(PhaseTransitionBase):
    """Schema for phase transition response"""
    pass


# Session Schemas
class SessionBase(BaseModel):
    """Base session schema"""
    case_id: str = Field(..., description="Case being attempted")
    current_phase: str = Field(
        default="Case Intro",
        min_length=1,
        max_length=100,
        description="Current phase name"
    )
    turn_count: int = Field(default=0, ge=0, le=18, description="Number of candidate turns (0-18)")
    max_turns: int = Field(default=18, ge=1, le=18, description="Maximum turns allowed (18)")


class SessionCreate(SessionBase):
    """Schema for creating a new session"""
    pass


class SessionUpdate(BaseModel):
    """Schema for updating a session"""
    current_phase: Optional[str] = Field(None, min_length=1, max_length=100)
    turn_count: Optional[int] = Field(None, ge=0, le=18)
    status: Optional[SessionStatus] = None
    evaluation_status: Optional[EvaluationStatus] = None
    completed_at: Optional[datetime] = None
    time_spent: Optional[int] = Field(None, ge=0)
    score_report_id: Optional[str] = None


class SessionResponse(SessionBase):
    """Schema for session response"""
    id: str = Field(..., description="Session ID")
    user_id: str = Field(..., description="Candidate user ID")
    phase_history: List[Dict] = Field(
        default_factory=list,
        description="List of phase transition dictionaries"
    )
    dialogue_history: List[Dict] = Field(
        default_factory=list,
        description="List of turn log dictionaries"
    )
    disclosed_information: Dict = Field(
        default_factory=dict,
        description="Dictionary tracking what information has been disclosed"
    )
    started_at: datetime = Field(..., description="Session start time")
    completed_at: Optional[datetime] = Field(None, description="Session completion time")
    time_spent: int = Field(default=0, ge=0, description="Total time spent in seconds")
    status: SessionStatus = Field(..., description="Session status")
    score_report_id: Optional[str] = Field(None, description="ID of score report (if evaluated)")
    evaluation_status: EvaluationStatus = Field(..., description="Evaluation status")
    
    class Config:
        from_attributes = True


class SessionListResponse(BaseModel):
    """Schema for session list response"""
    sessions: List[SessionResponse] = Field(..., description="List of sessions")
    total: int = Field(..., description="Total number of sessions")
    limit: int = Field(..., description="Limit per page")
    skip: int = Field(..., description="Number of sessions skipped")
    has_more: bool = Field(..., description="Whether there are more sessions")


class SessionStartRequest(BaseModel):
    """Schema for starting a session"""
    case_id: str = Field(..., description="Case ID to start")


class SessionStartResponse(BaseModel):
    """Schema for session start response"""
    session: SessionResponse = Field(..., description="Created session")
    message: str = Field(default="Session started successfully", description="Status message")

