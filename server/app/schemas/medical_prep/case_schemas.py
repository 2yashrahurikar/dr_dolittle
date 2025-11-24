"""
Case Pydantic schemas for request/response validation

These schemas are used for API request/response validation for Case entities.
Includes schemas for Case, CaseBackground, Rubric, and GoldenResponses.
"""
from datetime import datetime
from typing import Optional, List, Dict
from pydantic import BaseModel, Field
from app.models.medical_prep.case import Specialty, DifficultyLevel


# CaseBackground Schemas
class CaseBackgroundBase(BaseModel):
    """Base case background schema"""
    age: int = Field(..., ge=0, le=150, description="Patient age in years")
    sex: str = Field(..., pattern="^(M|F)$", description="Patient sex (M or F)")
    comorbid: List[str] = Field(default_factory=list, max_items=20, description="List of comorbidities")
    allergies: List[str] = Field(default_factory=list, max_items=20, description="List of allergies")
    meds: List[str] = Field(default_factory=list, max_items=20, description="List of current medications")
    tetanus_status: str = Field(
        default="unknown",
        pattern="^(up_to_date|unknown|due|n/a)$",
        description="Tetanus vaccination status"
    )


class CaseBackgroundCreate(CaseBackgroundBase):
    """Schema for creating case background"""
    pass


class CaseBackgroundResponse(CaseBackgroundBase):
    """Schema for case background response"""
    pass


# Rubric Schemas
class RubricBase(BaseModel):
    """Base rubric schema"""
    weights: Dict[str, float] = Field(
        default_factory=lambda: {
            "diagnosis": 20.0,
            "workup": 15.0,
            "op_plan": 20.0,
            "technique": 15.0,
            "complication": 15.0,
            "postop": 15.0
        },
        description="Domain weights (must sum to 100)"
    )
    hard_safety_gates: List[str] = Field(
        default_factory=list,
        max_items=50,
        description="List of safety gate IDs that must pass"
    )


class RubricCreate(RubricBase):
    """Schema for creating rubric"""
    pass


class RubricResponse(RubricBase):
    """Schema for rubric response"""
    pass


# GoldenResponses Schemas
class GoldenResponsesBase(BaseModel):
    """Base golden responses schema"""
    pearls: List[str] = Field(
        default_factory=list,
        max_items=50,
        description="List of key learning points (what candidates should know)"
    )
    pitfalls: List[str] = Field(
        default_factory=list,
        max_items=50,
        description="List of common mistakes to avoid"
    )


class GoldenResponsesCreate(GoldenResponsesBase):
    """Schema for creating golden responses"""
    pass


class GoldenResponsesResponse(GoldenResponsesBase):
    """Schema for golden responses response"""
    pass


# Case Schemas
class CaseBase(BaseModel):
    """Base case schema"""
    title: str = Field(..., min_length=1, max_length=255, description="Case title")
    vignette_one_liner: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Brief case description (one-liner)"
    )
    tags: List[str] = Field(
        default_factory=list,
        max_items=20,
        description="Tags for filtering (e.g., ['trauma', 'infection'])"
    )
    specialty: Specialty = Field(default=Specialty.SURGERY, description="Medical specialty")
    difficulty: DifficultyLevel = Field(
        default=DifficultyLevel.INTERMEDIATE,
        description="Difficulty level"
    )


class CaseCreate(CaseBase):
    """Schema for creating a new case"""
    background: CaseBackgroundCreate = Field(..., description="Patient background information")
    phases: List[Dict] = Field(
        default_factory=list,
        max_items=10,
        description="List of phase dictionaries (7 phases: Case Intro, Workup, Op Plan, Intraop, Complication, Post-op, Debrief)"
    )
    complication_branches: Optional[List[Dict]] = Field(
        default_factory=list,
        max_items=10,
        description="Optional list of complication branch dictionaries"
    )
    rubric: RubricCreate = Field(..., description="Evaluation rubric with domain weights")
    golden_responses: GoldenResponsesCreate = Field(
        ...,
        description="Reference answers for evaluation (pearls and pitfalls)"
    )


class CaseGenerationRequest(BaseModel):
    """Schema for generating a case from scenario"""
    scenario: str = Field(..., min_length=10, max_length=500, description="Brief case scenario description")
    specialty: Optional[Specialty] = Field(None, description="Medical specialty (optional, will be inferred if not provided)")
    difficulty: Optional[DifficultyLevel] = Field(
        default=DifficultyLevel.INTERMEDIATE,
        description="Difficulty level (default: Intermediate)"
    )


class ScenarioGenerationRequest(BaseModel):
    """Schema for generating a scenario"""
    specialty: Optional[Specialty] = Field(None, description="Medical specialty (optional, will be random if not provided)")
    difficulty: Optional[DifficultyLevel] = Field(None, description="Difficulty level (optional, will be random if not provided)")


class ScenarioGenerationResponse(BaseModel):
    """Schema for scenario generation response"""
    scenario: str = Field(..., min_length=10, max_length=500, description="Generated scenario description")


class CaseUpdate(BaseModel):
    """Schema for updating a case"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    vignette_one_liner: Optional[str] = Field(None, min_length=1, max_length=500)
    tags: Optional[List[str]] = Field(None, max_items=20)
    specialty: Optional[Specialty] = None
    difficulty: Optional[DifficultyLevel] = None
    background: Optional[CaseBackgroundCreate] = None
    phases: Optional[List[Dict]] = Field(None, max_items=10)
    complication_branches: Optional[List[Dict]] = Field(None, max_items=10)
    rubric: Optional[RubricCreate] = None
    golden_responses: Optional[GoldenResponsesCreate] = None
    is_active: Optional[bool] = None
    is_published: Optional[bool] = None


class CaseResponse(CaseBase):
    """Schema for case response"""
    id: str = Field(..., description="Case ID")
    background: CaseBackgroundResponse = Field(..., description="Patient background information")
    phases: List[Dict] = Field(..., description="List of phase dictionaries")
    complication_branches: List[Dict] = Field(
        default_factory=list,
        description="List of complication branch dictionaries"
    )
    rubric: RubricResponse = Field(..., description="Evaluation rubric")
    golden_responses: GoldenResponsesResponse = Field(..., description="Reference answers")
    created_by: str = Field(..., description="User ID of creator")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    is_active: bool = Field(..., description="Whether case is active")
    is_published: bool = Field(..., description="Whether case is published")
    metadata: Optional[Dict] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        from_attributes = True


class CaseListResponse(BaseModel):
    """Schema for case list response"""
    cases: List[CaseResponse] = Field(..., description="List of cases")
    total: int = Field(..., description="Total number of cases")
    limit: int = Field(..., description="Limit per page")
    skip: int = Field(..., description="Number of cases skipped")
    has_more: bool = Field(..., description="Whether there are more cases")

