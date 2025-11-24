"""
MedicalTest model for MongoDB
"""
from datetime import datetime
from typing import Optional, List
from bson import ObjectId
from pymongo import IndexModel
from enum import Enum


class TestCategory(str, Enum):
    """Medical test categories"""
    EMERGENCY_MEDICINE = "Emergency Medicine"
    INTERNAL_MEDICINE = "Internal Medicine"
    SURGERY = "Surgery"
    PEDIATRICS = "Pediatrics"
    PSYCHIATRY = "Psychiatry"
    RADIOLOGY = "Radiology"


class DifficultyLevel(str, Enum):
    """Test difficulty levels"""
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"
    EXPERT = "Expert"


class MedicalTest:
    """Medical test model"""
    
    def __init__(
        self,
        id: Optional[str] = None,
        title: str = "",
        description: str = "",
        category: TestCategory = TestCategory.INTERNAL_MEDICINE,
        difficulty: DifficultyLevel = DifficultyLevel.INTERMEDIATE,
        time_limit: int = 60,  # minutes
        passing_score: float = 70.0,  # percentage
        max_attempts: int = 3,
        scenarios: Optional[List[str]] = None,  # List of scenario IDs
        prerequisites: Optional[List[str]] = None,  # List of test IDs
        tags: Optional[List[str]] = None,
        created_by: str = "",
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        is_active: bool = True,
        is_published: bool = False,
        metadata: Optional[dict] = None,  # For future extensibility
        **kwargs
    ):
        self.id = str(id) if id else None
        self.title = title
        self.description = description
        self.category = category if isinstance(category, TestCategory) else TestCategory(category)
        self.difficulty = difficulty if isinstance(difficulty, DifficultyLevel) else DifficultyLevel(difficulty)
        self.time_limit = time_limit
        self.passing_score = passing_score
        self.max_attempts = max_attempts
        self.scenarios = scenarios or []
        self.prerequisites = prerequisites or []
        self.tags = tags or []
        self.created_by = created_by
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
        self.is_active = is_active
        self.is_published = is_published
        self.metadata = metadata or {}
    
    @classmethod
    def from_dict(cls, data: dict) -> "MedicalTest":
        """Create MedicalTest instance from dictionary"""
        if "_id" in data:
            data["id"] = str(data.pop("_id"))
        
        # Handle optional fields with defaults
        if "scenarios" not in data:
            data["scenarios"] = []
        if "prerequisites" not in data:
            data["prerequisites"] = []
        if "tags" not in data:
            data["tags"] = []
        if "metadata" not in data:
            data["metadata"] = {}
        if "is_active" not in data:
            data["is_active"] = True
        if "is_published" not in data:
            data["is_published"] = False
        
        return cls(**data)
    
    def to_dict(self) -> dict:
        """Convert MedicalTest instance to dictionary"""
        test_dict = {
            "title": self.title,
            "description": self.description,
            "category": self.category.value,
            "difficulty": self.difficulty.value,
            "time_limit": self.time_limit,
            "passing_score": self.passing_score,
            "max_attempts": self.max_attempts,
            "scenarios": self.scenarios,
            "prerequisites": self.prerequisites,
            "tags": self.tags,
            "created_by": self.created_by,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "is_active": self.is_active,
            "is_published": self.is_published,
            "metadata": self.metadata,
        }
        
        # Only include _id if id exists (for inserts/updates)
        if self.id:
            test_dict["_id"] = ObjectId(self.id)
        
        return test_dict
    
    @staticmethod
    def get_indexes() -> List[IndexModel]:
        """Get MongoDB indexes for medical tests"""
        return [
            IndexModel([("created_by", 1)]),
            IndexModel([("category", 1)]),
            IndexModel([("difficulty", 1)]),
            IndexModel([("is_active", 1)]),
            IndexModel([("is_published", 1)]),
            IndexModel([("created_at", -1)]),
            IndexModel([("created_by", 1), ("is_published", 1)]),
            IndexModel([("category", 1), ("difficulty", 1)]),
            IndexModel([("tags", 1)]),
        ]

