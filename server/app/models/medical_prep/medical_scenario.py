"""
MedicalScenario model for MongoDB
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from bson import ObjectId
from pymongo import IndexModel


class MedicalScenario:
    """Medical scenario model"""
    
    def __init__(
        self,
        id: Optional[str] = None,
        test_id: Optional[str] = None,  # Optional, if part of a test
        title: str = "",
        description: str = "",
        patient_info: Optional[Dict[str, Any]] = None,
        clinical_data: Optional[Dict[str, Any]] = None,
        question: str = "",
        expected_answer: Optional[Dict[str, Any]] = None,
        grading_criteria: Optional[Dict[str, Any]] = None,
        time_limit: int = 720,  # seconds (12 minutes default)
        difficulty_score: float = 5.0,  # 1.0 - 10.0
        created_by: str = "",
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        metadata: Optional[dict] = None,  # For future extensibility
        **kwargs
    ):
        self.id = str(id) if id else None
        self.test_id = test_id
        self.title = title
        self.description = description
        
        # Patient information structure
        self.patient_info = patient_info or {
            "age": None,
            "gender": None,
            "chief_complaint": "",
            "vital_signs": {},
            "medical_history": [],
            "current_medications": [],
            "allergies": [],
        }
        
        # Clinical data structure
        self.clinical_data = clinical_data or {
            "lab_results": [],
            "imaging": [],
            "physical_exam": [],
            "additional_history": "",
        }
        
        self.question = question
        
        # Expected answer structure
        self.expected_answer = expected_answer or {
            "primary_diagnosis": "",
            "differential_diagnoses": [],
            "treatment_plan": [],
            "reasoning": "",
            "key_points": [],
            "critical_actions": [],
            "contraindications": [],
            "follow_up": [],
        }
        
        # Grading criteria structure
        self.grading_criteria = grading_criteria or {
            "diagnostic_accuracy_weight": 0.30,
            "treatment_appropriateness_weight": 0.25,
            "clinical_reasoning_weight": 0.20,
            "completeness_weight": 0.15,
            "safety_weight": 0.10,
        }
        
        self.time_limit = time_limit
        self.difficulty_score = difficulty_score
        self.created_by = created_by
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
        self.metadata = metadata or {}
    
    @classmethod
    def from_dict(cls, data: dict) -> "MedicalScenario":
        """Create MedicalScenario instance from dictionary"""
        if "_id" in data:
            data["id"] = str(data.pop("_id"))
        
        # Handle optional fields with defaults
        if "patient_info" not in data:
            data["patient_info"] = {}
        if "clinical_data" not in data:
            data["clinical_data"] = {}
        if "expected_answer" not in data:
            data["expected_answer"] = {}
        if "grading_criteria" not in data:
            data["grading_criteria"] = {}
        if "metadata" not in data:
            data["metadata"] = {}
        
        return cls(**data)
    
    def to_dict(self) -> dict:
        """Convert MedicalScenario instance to dictionary"""
        scenario_dict = {
            "test_id": self.test_id,
            "title": self.title,
            "description": self.description,
            "patient_info": self.patient_info,
            "clinical_data": self.clinical_data,
            "question": self.question,
            "expected_answer": self.expected_answer,
            "grading_criteria": self.grading_criteria,
            "time_limit": self.time_limit,
            "difficulty_score": self.difficulty_score,
            "created_by": self.created_by,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "metadata": self.metadata,
        }
        
        # Only include _id if id exists (for inserts/updates)
        if self.id:
            scenario_dict["_id"] = ObjectId(self.id)
        
        return scenario_dict
    
    @staticmethod
    def get_indexes() -> List[IndexModel]:
        """Get MongoDB indexes for medical scenarios"""
        return [
            IndexModel([("test_id", 1)]),
            IndexModel([("created_by", 1)]),
            IndexModel([("difficulty_score", 1)]),
            IndexModel([("created_at", -1)]),
            IndexModel([("test_id", 1), ("created_at", -1)]),
        ]

