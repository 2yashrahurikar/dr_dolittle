"""
Evaluation Pydantic schemas for request/response validation

These schemas are used for API request/response validation for evaluation/score entities.
Includes schemas for ScoreReport, SafetyGateStatus, HeuristicHit, and Feedback.
"""
from datetime import datetime
from typing import Optional, List, Dict
from pydantic import BaseModel, Field


# SafetyGateStatus Schemas
class SafetyGateStatusBase(BaseModel):
    """Base safety gate status schema"""
    passed: bool = Field(..., description="Whether all safety gates passed")
    failed: List[str] = Field(
        default_factory=list,
        max_items=50,
        description="List of failed gate IDs (empty if all passed)"
    )
    details: Dict[str, str] = Field(
        default_factory=dict,
        description="Dictionary of explanations for each gate"
    )


class SafetyGateStatusCreate(SafetyGateStatusBase):
    """Schema for creating safety gate status"""
    pass


class SafetyGateStatusResponse(SafetyGateStatusBase):
    """Schema for safety gate status response"""
    pass


# HeuristicHit Schemas
class HeuristicHitBase(BaseModel):
    """Base heuristic hit schema"""
    check_id: str = Field(..., description="Heuristic check ID that matched")
    turn_number: int = Field(..., ge=1, le=18, description="Turn number when check matched")
    phase: str = Field(..., min_length=1, max_length=100, description="Phase when check matched")
    description: str = Field(..., min_length=1, max_length=500, description="Human-readable description of the check")
    safety_gate: bool = Field(default=False, description="Whether this is a hard safety gate")


class HeuristicHitCreate(HeuristicHitBase):
    """Schema for creating heuristic hit"""
    pass


class HeuristicHitResponse(HeuristicHitBase):
    """Schema for heuristic hit response"""
    pass


# Feedback Schemas
class FeedbackBase(BaseModel):
    """Base feedback schema"""
    strengths: List[str] = Field(
        default_factory=list,
        max_items=50,
        description="List of what candidate did well"
    )
    gaps: List[str] = Field(
        default_factory=list,
        max_items=50,
        description="List of areas for improvement"
    )
    action_items: List[str] = Field(
        default_factory=list,
        max_items=50,
        description="List of specific actions to take"
    )
    critical_errors: List[str] = Field(
        default_factory=list,
        max_items=50,
        description="List of critical mistakes made"
    )
    pearls: List[str] = Field(
        default_factory=list,
        max_items=50,
        description="List of key learning points (from golden_responses)"
    )
    pitfalls: List[str] = Field(
        default_factory=list,
        max_items=50,
        description="List of common mistakes to avoid (from golden_responses)"
    )


class FeedbackCreate(FeedbackBase):
    """Schema for creating feedback"""
    pass


class FeedbackResponse(FeedbackBase):
    """Schema for feedback response"""
    pass


# ScoreReport Schemas
class ScoreReportBase(BaseModel):
    """Base score report schema"""
    session_id: str = Field(..., description="Session that was evaluated")
    case_id: str = Field(..., description="Case that was evaluated")
    user_id: str = Field(..., description="Candidate user ID")
    overall_score: float = Field(..., ge=0.0, le=100.0, description="Overall score (0-100)")
    by_domain: Dict[str, float] = Field(
        ...,
        description="Dictionary of domain scores (0-100 each)"
    )
    hard_safety_gates: SafetyGateStatusCreate = Field(..., description="Hard safety gate results")
    heuristic_hits: List[HeuristicHitCreate] = Field(
        default_factory=list,
        description="List of heuristic checks that matched"
    )
    feedback: FeedbackCreate = Field(..., description="Detailed feedback")
    grading_model_version: str = Field(..., description="LLM model version used")
    consistency_score: Optional[float] = Field(
        None,
        ge=0.0,
        le=1.0,
        description="Evaluation consistency score (0-1.0)"
    )


class ScoreReportCreate(ScoreReportBase):
    """Schema for creating a score report"""
    pass


class ScoreReportResponse(ScoreReportBase):
    """Schema for score report response"""
    id: str = Field(..., description="Score report ID")
    hard_safety_gates: SafetyGateStatusResponse = Field(..., description="Hard safety gate results")
    heuristic_hits: List[HeuristicHitResponse] = Field(default_factory=list)
    feedback: FeedbackResponse = Field(..., description="Detailed feedback")
    evaluated_at: datetime = Field(..., description="When evaluation occurred")
    
    class Config:
        from_attributes = True


class EvaluationRequest(BaseModel):
    """Schema for requesting evaluation"""
    session_id: str = Field(..., description="Session ID to evaluate")


class EvaluationResponse(BaseModel):
    """Schema for evaluation response"""
    score_report_id: str = Field(..., description="Score report ID")
    overall_score: float = Field(..., ge=0.0, le=100.0, description="Overall score (0-100)")
    by_domain: Dict[str, float] = Field(..., description="Dictionary of domain scores")
    hard_safety_gates: SafetyGateStatusResponse = Field(..., description="Hard safety gate results")
    heuristic_hits: List[HeuristicHitResponse] = Field(default_factory=list, description="List of heuristic hits")
    feedback: FeedbackResponse = Field(..., description="Detailed feedback")
    evaluated_at: datetime = Field(..., description="When evaluation occurred")

