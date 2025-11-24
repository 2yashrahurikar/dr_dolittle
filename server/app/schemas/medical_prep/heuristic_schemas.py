"""
HeuristicCheck Pydantic schemas for request/response validation

These schemas are used for API request/response validation for HeuristicCheck entities.
"""
from typing import Optional, List
from pydantic import BaseModel, Field
from app.models.medical_prep.heuristic_check import HeuristicCheckType


class HeuristicCheckBase(BaseModel):
    """Base heuristic check schema"""
    case_id: str = Field(..., description="Case this check belongs to")
    phase: str = Field(..., min_length=1, max_length=100, description="Phase this check applies to")
    check_type: HeuristicCheckType = Field(..., description="Check type (regex, any_of, includes, negative_regex)")
    pattern: Optional[str] = Field(
        None,
        max_length=1000,
        description="Regex pattern (for regex checks)"
    )
    values: List[str] = Field(
        default_factory=list,
        max_items=50,
        description="List of values to check (for any_of, includes checks)"
    )
    within_turns: Optional[int] = Field(
        None,
        ge=1,
        le=18,
        description="Must occur within N turns (None = no limit)"
    )
    condition: Optional[str] = Field(
        None,
        max_length=500,
        description="Optional conditional check (e.g., 'if tetanus_status != up_to_date')"
    )
    description: str = Field(..., min_length=1, max_length=500, description="Human-readable description of the check")
    safety_gate: bool = Field(default=False, description="Whether this is a hard safety gate (must pass)")


class HeuristicCheckCreate(HeuristicCheckBase):
    """Schema for creating a heuristic check"""
    pass


class HeuristicCheckUpdate(BaseModel):
    """Schema for updating a heuristic check"""
    phase: Optional[str] = Field(None, min_length=1, max_length=100)
    check_type: Optional[HeuristicCheckType] = None
    pattern: Optional[str] = Field(None, max_length=1000)
    values: Optional[List[str]] = Field(None, max_items=50)
    within_turns: Optional[int] = Field(None, ge=1, le=18)
    condition: Optional[str] = Field(None, max_length=500)
    description: Optional[str] = Field(None, min_length=1, max_length=500)
    safety_gate: Optional[bool] = None


class HeuristicCheckResponse(HeuristicCheckBase):
    """Schema for heuristic check response"""
    id: str = Field(..., description="Heuristic check ID")
    
    class Config:
        from_attributes = True


class HeuristicCheckListResponse(BaseModel):
    """Schema for heuristic check list response"""
    checks: List[HeuristicCheckResponse] = Field(..., description="List of heuristic checks")
    total: int = Field(..., description="Total number of checks")
    limit: int = Field(..., description="Limit per page")
    skip: int = Field(..., description="Number of checks skipped")
    has_more: bool = Field(..., description="Whether there are more checks")

