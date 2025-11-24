"""
Case Model for Oral Boards Simulation

A Case represents one complete oral boards simulation. Each case contains:
- Patient background information
- All phases (Case Intro, Workup, Op Plan, Intraop, Complication, Post-op, Debrief)
- Optional complication branches
- Evaluation rubric with domain weights
- Reference answers (golden responses)

Usage:
    case = Case(
        title="Infected Knee Wound",
        vignette_one_liner="45-year-old male with infected knee wound",
        specialty="Surgery",
        difficulty=DifficultyLevel.INTERMEDIATE,
        background=CaseBackground(...),
        phases=[...],
        rubric=Rubric(...),
        golden_responses=GoldenResponses(...)
    )
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from bson import ObjectId
from pymongo import IndexModel
from enum import Enum


class Specialty(str, Enum):
    """Medical specialties for cases"""
    SURGERY = "Surgery"
    DERMATOLOGY = "Dermatology"
    PLASTIC_SURGERY = "Plastic Surgery"
    ORTHOPEDICS = "Orthopedics"
    GENERAL_MEDICINE = "General Medicine"
    EMERGENCY_MEDICINE = "Emergency Medicine"


class DifficultyLevel(str, Enum):
    """Case difficulty levels"""
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"
    EXPERT = "Expert"


class CaseBackground:
    """
    Patient background information available at case start.
    
    This information is provided to the candidate at the beginning of the case
    and is used by the examiner for context throughout the simulation.
    
    Attributes:
        age: Patient age in years
        sex: Patient sex ("M" for male, "F" for female)
        comorbid: List of comorbidities (e.g., ["diabetes", "hypertension"])
        allergies: List of allergies (e.g., ["penicillin"])
        meds: List of current medications
        tetanus_status: Tetanus vaccination status ("up_to_date", "unknown", "due", "n/a")
    """
    
    def __init__(
        self,
        age: int = 0,
        sex: str = "",
        comorbid: Optional[List[str]] = None,
        allergies: Optional[List[str]] = None,
        meds: Optional[List[str]] = None,
        tetanus_status: str = "unknown"
    ):
        self.age = age
        self.sex = sex
        self.comorbid = comorbid or []
        self.allergies = allergies or []
        self.meds = meds or []
        self.tetanus_status = tetanus_status
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "age": self.age,
            "sex": self.sex,
            "comorbid": self.comorbid,
            "allergies": self.allergies,
            "meds": self.meds,
            "tetanus_status": self.tetanus_status
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CaseBackground":
        """Create from dictionary"""
        return cls(
            age=data.get("age", 0),
            sex=data.get("sex", ""),
            comorbid=data.get("comorbid", []),
            allergies=data.get("allergies", []),
            meds=data.get("meds", []),
            tetanus_status=data.get("tetanus_status", "unknown")
        )


class Rubric:
    """
    Evaluation rubric with domain weights.
    
    The rubric defines how the candidate is evaluated across different domains.
    Weights must sum to 100 (or 1.0 if using decimal format).
    
    Attributes:
        weights: Dictionary of domain weights (must sum to 100)
            - diagnosis: Weight for diagnosis domain (0-100)
            - workup: Weight for workup domain (0-100)
            - op_plan: Weight for operative plan domain (0-100)
            - technique: Weight for technique domain (0-100)
            - complication: Weight for complication handling domain (0-100)
            - postop: Weight for post-operative care domain (0-100)
        hard_safety_gates: List of safety gate IDs that must pass (critical requirements)
    """
    
    def __init__(
        self,
        weights: Optional[Dict[str, float]] = None,
        hard_safety_gates: Optional[List[str]] = None
    ):
        # Default weights (must sum to 100)
        self.weights = weights or {
            "diagnosis": 20.0,
            "workup": 15.0,
            "op_plan": 20.0,
            "technique": 15.0,
            "complication": 15.0,
            "postop": 15.0
        }
        self.hard_safety_gates = hard_safety_gates or []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "weights": self.weights,
            "hard_safety_gates": self.hard_safety_gates
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Rubric":
        """Create from dictionary"""
        return cls(
            weights=data.get("weights"),
            hard_safety_gates=data.get("hard_safety_gates", [])
        )


class GoldenResponses:
    """
    Reference answers for evaluation (pearls and pitfalls).
    
    These are used by the LLM judge during evaluation to provide consistent
    and educational feedback. Shown to candidates after case completion.
    
    Attributes:
        pearls: List of key learning points (what candidates should know)
        pitfalls: List of common mistakes to avoid
    """
    
    def __init__(
        self,
        pearls: Optional[List[str]] = None,
        pitfalls: Optional[List[str]] = None
    ):
        self.pearls = pearls or []
        self.pitfalls = pitfalls or []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "pearls": self.pearls,
            "pitfalls": self.pitfalls
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GoldenResponses":
        """Create from dictionary"""
        return cls(
            pearls=data.get("pearls", []),
            pitfalls=data.get("pitfalls", [])
        )


class Case:
    """
    Case model for oral boards simulation.
    
    A Case represents one complete oral boards simulation. Each case contains
    all phases from Case Intro to Debrief, along with evaluation criteria and
    reference answers.
    
    Attributes:
        id: Unique identifier (MongoDB ObjectId as string)
        title: Case title (e.g., "Infected Knee Wound")
        vignette_one_liner: Brief case description (one-liner)
        tags: List of tags for filtering (e.g., ["trauma", "infection", "wound"])
        specialty: Medical specialty (e.g., "Surgery", "Dermatology")
        difficulty: Difficulty level ("Beginner", "Intermediate", "Advanced", "Expert")
        background: Patient background information (CaseBackground)
        phases: List of Phase objects (7 phases: Case Intro, Workup, Op Plan, Intraop, Complication, Post-op, Debrief)
        complication_branches: Optional list of ComplicationBranch objects (for complication scenarios)
        rubric: Evaluation rubric with domain weights (Rubric)
        golden_responses: Reference answers for evaluation (GoldenResponses)
        created_by: User ID of creator
        created_at: Creation timestamp
        updated_at: Last update timestamp
        is_active: Whether case is active (visible)
        is_published: Whether case is published (visible to users)
        metadata: Additional metadata for extensibility
    """
    
    def __init__(
        self,
        id: Optional[str] = None,
        title: str = "",
        vignette_one_liner: str = "",
        tags: Optional[List[str]] = None,
        specialty: Specialty = Specialty.SURGERY,
        difficulty: DifficultyLevel = DifficultyLevel.INTERMEDIATE,
        background: Optional[CaseBackground] = None,
        phases: Optional[List[Dict[str, Any]]] = None,  # Will be Phase objects, stored as dicts
        complication_branches: Optional[List[Dict[str, Any]]] = None,  # Will be ComplicationBranch objects
        rubric: Optional[Rubric] = None,
        golden_responses: Optional[GoldenResponses] = None,
        created_by: str = "",
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        is_active: bool = True,
        is_published: bool = False,
        metadata: Optional[Dict[str, Any]] = None,
        **kwargs
    ):
        self.id = str(id) if id else None
        self.title = title
        self.vignette_one_liner = vignette_one_liner
        self.tags = tags or []
        self.specialty = specialty if isinstance(specialty, Specialty) else Specialty(specialty)
        self.difficulty = difficulty if isinstance(difficulty, DifficultyLevel) else DifficultyLevel(difficulty)
        self.background = background or CaseBackground()
        self.phases = phases or []  # List of phase dictionaries
        self.complication_branches = complication_branches or []  # List of complication branch dictionaries
        self.rubric = rubric or Rubric()
        self.golden_responses = golden_responses or GoldenResponses()
        self.created_by = created_by
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
        self.is_active = is_active
        self.is_published = is_published
        self.metadata = metadata or {}
    
    @classmethod
    def from_dict(cls, data: dict) -> "Case":
        """
        Create Case instance from dictionary (MongoDB document).
        
        Args:
            data: Dictionary from MongoDB document
            
        Returns:
            Case instance
        """
        if "_id" in data:
            data["id"] = str(data.pop("_id"))
        
        # Handle nested objects
        if "background" in data and isinstance(data["background"], dict):
            data["background"] = CaseBackground.from_dict(data["background"])
        
        if "rubric" in data and isinstance(data["rubric"], dict):
            data["rubric"] = Rubric.from_dict(data["rubric"])
        
        if "golden_responses" in data and isinstance(data["golden_responses"], dict):
            data["golden_responses"] = GoldenResponses.from_dict(data["golden_responses"])
        
        # Handle optional fields with defaults
        if "tags" not in data:
            data["tags"] = []
        if "phases" not in data:
            data["phases"] = []
        if "complication_branches" not in data:
            data["complication_branches"] = []
        if "metadata" not in data:
            data["metadata"] = {}
        if "is_active" not in data:
            data["is_active"] = True
        if "is_published" not in data:
            data["is_published"] = False
        
        return cls(**data)
    
    def to_dict(self) -> dict:
        """
        Convert Case instance to dictionary (MongoDB document).
        
        Returns:
            Dictionary ready for MongoDB insert/update
        """
        case_dict = {
            "title": self.title,
            "vignette_one_liner": self.vignette_one_liner,
            "tags": self.tags,
            "specialty": self.specialty.value,
            "difficulty": self.difficulty.value,
            "background": self.background.to_dict() if self.background else CaseBackground().to_dict(),
            "phases": self.phases,  # List of phase dictionaries
            "complication_branches": self.complication_branches,  # List of complication branch dictionaries
            "rubric": self.rubric.to_dict() if self.rubric else Rubric().to_dict(),
            "golden_responses": self.golden_responses.to_dict() if self.golden_responses else GoldenResponses().to_dict(),
            "created_by": self.created_by,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "is_active": self.is_active,
            "is_published": self.is_published,
            "metadata": self.metadata,
        }
        
        # Only include _id if id exists (for inserts/updates)
        if self.id:
            case_dict["_id"] = ObjectId(self.id)
        
        return case_dict
    
    @staticmethod
    def get_indexes() -> List[IndexModel]:
        """
        Get MongoDB indexes for cases collection.
        
        Indexes optimize queries for:
        - Filtering by creator
        - Filtering by specialty and difficulty
        - Filtering by active/published status
        - Tag-based search
        - Sorting by creation date
        
        Returns:
            List of IndexModel objects
        """
        return [
            IndexModel([("created_by", 1)]),  # Filter by creator
            IndexModel([("specialty", 1)]),  # Filter by specialty
            IndexModel([("difficulty", 1)]),  # Filter by difficulty
            IndexModel([("is_active", 1)]),  # Filter by active status
            IndexModel([("is_published", 1)]),  # Filter by published status
            IndexModel([("created_at", -1)]),  # Sort by creation date (newest first)
            IndexModel([("created_by", 1), ("is_published", 1)]),  # Compound: creator + published
            IndexModel([("specialty", 1), ("difficulty", 1)]),  # Compound: specialty + difficulty
            IndexModel([("tags", 1)]),  # Tag-based search
        ]

