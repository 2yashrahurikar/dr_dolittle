"""
Medical Scenario Pydantic schemas for request/response validation
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class PatientInfoSchema(BaseModel):
    """Schema for patient information"""
    age: Optional[int] = Field(None, ge=0, le=150)
    gender: Optional[str] = Field(None, pattern="^(Male|Female|Other)$")
    chief_complaint: str = Field(default="", max_length=500)
    vital_signs: Dict[str, Any] = Field(default_factory=dict)
    medical_history: List[str] = Field(default_factory=list, max_items=50)
    current_medications: List[str] = Field(default_factory=list, max_items=30)
    allergies: List[str] = Field(default_factory=list, max_items=20)


class ClinicalDataSchema(BaseModel):
    """Schema for clinical data"""
    lab_results: List[Dict[str, Any]] = Field(default_factory=list, max_items=50)
    imaging: List[Dict[str, Any]] = Field(default_factory=list, max_items=20)
    physical_exam: List[Dict[str, Any]] = Field(default_factory=list, max_items=30)
    additional_history: str = Field(default="", max_length=1000)


class ExpectedAnswerSchema(BaseModel):
    """Schema for expected answer"""
    primary_diagnosis: str = Field(..., min_length=1, max_length=500)
    differential_diagnoses: List[str] = Field(default_factory=list, max_items=10)
    treatment_plan: List[Dict[str, Any]] = Field(default_factory=list, max_items=20)
    reasoning: str = Field(default="", max_length=2000)
    key_points: List[str] = Field(default_factory=list, max_items=20)
    critical_actions: List[str] = Field(default_factory=list, max_items=10)
    contraindications: List[str] = Field(default_factory=list, max_items=10)
    follow_up: List[Dict[str, Any]] = Field(default_factory=list, max_items=10)


class GradingCriteriaSchema(BaseModel):
    """Schema for grading criteria"""
    diagnostic_accuracy_weight: float = Field(default=0.30, ge=0.0, le=1.0)
    treatment_appropriateness_weight: float = Field(default=0.25, ge=0.0, le=1.0)
    clinical_reasoning_weight: float = Field(default=0.20, ge=0.0, le=1.0)
    completeness_weight: float = Field(default=0.15, ge=0.0, le=1.0)
    safety_weight: float = Field(default=0.10, ge=0.0, le=1.0)


class ScenarioBase(BaseModel):
    """Base scenario schema"""
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(default="", max_length=2000)
    patient_info: PatientInfoSchema = Field(default_factory=PatientInfoSchema)
    clinical_data: ClinicalDataSchema = Field(default_factory=ClinicalDataSchema)
    question: str = Field(..., min_length=1, max_length=1000)
    expected_answer: ExpectedAnswerSchema
    grading_criteria: GradingCriteriaSchema = Field(default_factory=GradingCriteriaSchema)
    time_limit: int = Field(default=720, ge=60, le=3600)  # 1 minute to 1 hour in seconds
    difficulty_score: float = Field(default=5.0, ge=1.0, le=10.0)


class ScenarioCreate(ScenarioBase):
    """Schema for creating a new scenario"""
    test_id: Optional[str] = None  # Optional, can be standalone


class ScenarioUpdate(BaseModel):
    """Schema for updating a scenario"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)
    patient_info: Optional[PatientInfoSchema] = None
    clinical_data: Optional[ClinicalDataSchema] = None
    question: Optional[str] = Field(None, min_length=1, max_length=1000)
    expected_answer: Optional[ExpectedAnswerSchema] = None
    grading_criteria: Optional[GradingCriteriaSchema] = None
    time_limit: Optional[int] = Field(None, ge=60, le=3600)
    difficulty_score: Optional[float] = Field(None, ge=1.0, le=10.0)


class ScenarioResponse(ScenarioBase):
    """Schema for scenario response"""
    id: str
    test_id: Optional[str] = None
    created_by: str
    created_at: datetime
    updated_at: datetime
    metadata: Optional[dict] = None  # For future extensibility
    
    class Config:
        from_attributes = True


class ScenarioListResponse(BaseModel):
    """Schema for scenario list response"""
    scenarios: List[ScenarioResponse]
    total: int
    limit: int
    skip: int
    has_more: bool

