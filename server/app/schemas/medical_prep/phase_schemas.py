"""
Phase Pydantic schemas for request/response validation

These schemas are used for API request/response validation for Phase entities.
Includes schemas for Phase, PhaseDisclosures, PhaseRules, LabResult, ImagingResult, and CultureResult.
"""
from typing import Optional, List, Dict
from pydantic import BaseModel, Field
from app.models.medical_prep.phase import PhaseName, DisclosureType


# LabResult Schemas
class LabResultBase(BaseModel):
    """Base lab result schema"""
    test_name: str = Field(..., min_length=1, max_length=255, description="Name of the test (e.g., 'CBC', 'Basic Metabolic Panel')")
    value: str = Field(..., min_length=1, max_length=500, description="Test value (e.g., 'WBC: 12,000', 'Glucose: 95')")
    normal_range: Optional[str] = Field(None, max_length=255, description="Normal range (e.g., 'WBC: 4,000-11,000')")
    interpretation: Optional[str] = Field(None, max_length=1000, description="Optional interpretation")


class LabResultCreate(LabResultBase):
    """Schema for creating lab result"""
    pass


class LabResultResponse(LabResultBase):
    """Schema for lab result response"""
    pass


# ImagingResult Schemas
class ImagingResultBase(BaseModel):
    """Base imaging result schema"""
    study_type: str = Field(..., min_length=1, max_length=100, description="Type of imaging (e.g., 'X-ray', 'CT', 'MRI')")
    body_part: str = Field(..., min_length=1, max_length=100, description="Body part imaged (e.g., 'Knee', 'Chest')")
    findings: str = Field(..., min_length=1, max_length=2000, description="Imaging findings")
    interpretation: Optional[str] = Field(None, max_length=1000, description="Optional interpretation")


class ImagingResultCreate(ImagingResultBase):
    """Schema for creating imaging result"""
    pass


class ImagingResultResponse(ImagingResultBase):
    """Schema for imaging result response"""
    pass


# CultureResult Schemas
class CultureResultBase(BaseModel):
    """Base culture result schema"""
    specimen_type: str = Field(..., min_length=1, max_length=100, description="Type of specimen (e.g., 'Wound', 'Blood')")
    organism: str = Field(..., min_length=1, max_length=255, description="Organism identified (e.g., 'Staphylococcus aureus')")
    sensitivity: Optional[str] = Field(None, max_length=500, description="Antibiotic sensitivity")


class CultureResultCreate(CultureResultBase):
    """Schema for creating culture result"""
    pass


class CultureResultResponse(CultureResultBase):
    """Schema for culture result response"""
    pass


# PhaseDisclosures Schemas
class PhaseDisclosuresBase(BaseModel):
    """Base phase disclosures schema"""
    HPI: Optional[str] = Field(None, max_length=5000, description="History of Present Illness")
    ROS: Optional[str] = Field(None, max_length=5000, description="Review of Systems")
    PE: Optional[str] = Field(None, max_length=5000, description="Physical Examination findings")
    Labs: List[LabResultCreate] = Field(
        default_factory=list,
        max_items=50,
        description="List of laboratory results"
    )
    Imaging: List[ImagingResultCreate] = Field(
        default_factory=list,
        max_items=50,
        description="List of imaging studies"
    )
    Cultures: List[CultureResultCreate] = Field(
        default_factory=list,
        max_items=50,
        description="List of microbiology results"
    )
    Photos: List[str] = Field(
        default_factory=list,
        max_items=20,
        description="List of photo URLs or base64 strings"
    )
    OR_Findings: Optional[str] = Field(None, max_length=5000, description="Intraoperative findings")
    Path: Optional[str] = Field(None, max_length=5000, description="Pathology results")


class PhaseDisclosuresCreate(PhaseDisclosuresBase):
    """Schema for creating phase disclosures"""
    pass


class PhaseDisclosuresResponse(PhaseDisclosuresBase):
    """Schema for phase disclosures response"""
    Labs: List[LabResultResponse] = Field(default_factory=list)
    Imaging: List[ImagingResultResponse] = Field(default_factory=list)
    Cultures: List[CultureResultResponse] = Field(default_factory=list)


# PhaseRules Schemas
class PhaseRulesBase(BaseModel):
    """Base phase rules schema"""
    transition_on: List[str] = Field(
        default_factory=lambda: ["examiner_determined"],
        max_items=10,
        description="List of conditions that trigger phase transition"
    )
    time_limit_s: int = Field(
        default=0,
        ge=0,
        le=3600,
        description="Time limit in seconds (0 = no limit)"
    )
    max_turns: Optional[int] = Field(
        None,
        ge=1,
        le=50,
        description="Optional turn limit for this phase (None = no limit)"
    )


class PhaseRulesCreate(PhaseRulesBase):
    """Schema for creating phase rules"""
    pass


class PhaseRulesResponse(PhaseRulesBase):
    """Schema for phase rules response"""
    pass


# Phase Schemas
class PhaseBase(BaseModel):
    """Base phase schema"""
    name: PhaseName = Field(..., description="Phase name (e.g., 'Workup', 'Op Plan')")
    examiner_prompts: List[str] = Field(
        ...,
        min_items=1,
        max_items=20,
        description="List of initial examiner prompts for this phase"
    )
    allowed_disclosures: List[DisclosureType] = Field(
        ...,
        min_items=1,
        max_items=10,
        description="List of disclosure types allowed in this phase"
    )


class PhaseCreate(PhaseBase):
    """Schema for creating a phase"""
    disclosures: PhaseDisclosuresCreate = Field(..., description="Information available in this phase")
    phase_rules: PhaseRulesCreate = Field(..., description="Rules for phase progression")


class PhaseUpdate(BaseModel):
    """Schema for updating a phase"""
    name: Optional[PhaseName] = None
    examiner_prompts: Optional[List[str]] = Field(None, min_items=1, max_items=20)
    allowed_disclosures: Optional[List[DisclosureType]] = Field(None, min_items=1, max_items=10)
    disclosures: Optional[PhaseDisclosuresCreate] = None
    phase_rules: Optional[PhaseRulesCreate] = None


class PhaseResponse(PhaseBase):
    """Schema for phase response"""
    disclosures: PhaseDisclosuresResponse = Field(..., description="Information available in this phase")
    phase_rules: PhaseRulesResponse = Field(..., description="Rules for phase progression")
    
    class Config:
        from_attributes = True

