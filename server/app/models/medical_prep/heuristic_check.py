"""
HeuristicCheck Model for Oral Boards Simulation

A HeuristicCheck is a fast, deterministic pattern-matching rule used for:
- Safety gates (hard requirements that must pass)
- Early detection of key actions (e.g., "Did candidate mention IV antibiotics?")
- Pattern matching on candidate responses

Heuristic checks use regex patterns, keyword matching, or value lists to
detect specific patterns in candidate responses.

Usage:
    check = HeuristicCheck(
        case_id="case123",
        phase="Workup",
        check_type="regex",
        pattern=r"IV\s+antibiotic",
        description="Candidate mentions IV antibiotics",
        safety_gate=True,
        within_turns=2
    )
"""
from typing import Optional, List
from bson import ObjectId
from pymongo import IndexModel
from enum import Enum


class HeuristicCheckType(str, Enum):
    """Heuristic check types"""
    REGEX = "regex"  # Regular expression pattern matching
    ANY_OF = "any_of"  # Match if any value in list is found
    INCLUDES = "includes"  # Match if all values in list are found
    NEGATIVE_REGEX = "negative_regex"  # Match if pattern is NOT found (for safety gates)


class HeuristicCheck:
    """
    HeuristicCheck model for oral boards simulation.
    
    A HeuristicCheck is a fast, deterministic pattern-matching rule used for
    safety gates and early detection of key actions. These checks run on every
    candidate turn to detect specific patterns.
    
    Attributes:
        id: Unique heuristic check ID (MongoDB ObjectId as string)
        case_id: Case this check belongs to
        phase: Phase this check applies to (e.g., "Workup", "Op Plan")
        check_type: Check type ("regex", "any_of", "includes", "negative_regex")
        pattern: Regex pattern (for regex checks)
        values: List of values to check (for any_of, includes checks)
        within_turns: Must occur within N turns (None = no limit)
        condition: Optional conditional check (e.g., "if tetanus_status != 'up_to_date'")
        description: Human-readable description of the check
        safety_gate: Whether this is a hard safety gate (must pass)
    """
    
    def __init__(
        self,
        id: Optional[str] = None,
        case_id: str = "",
        phase: str = "",
        check_type: HeuristicCheckType = HeuristicCheckType.REGEX,
        pattern: Optional[str] = None,
        values: Optional[List[str]] = None,
        within_turns: Optional[int] = None,
        condition: Optional[str] = None,
        description: str = "",
        safety_gate: bool = False,
        **kwargs
    ):
        self.id = str(id) if id else None
        self.case_id = case_id
        self.phase = phase
        self.check_type = check_type if isinstance(check_type, HeuristicCheckType) else HeuristicCheckType(check_type)
        self.pattern = pattern
        self.values = values or []
        self.within_turns = within_turns
        self.condition = condition
        self.description = description
        self.safety_gate = safety_gate
    
    @classmethod
    def from_dict(cls, data: dict) -> "HeuristicCheck":
        """
        Create HeuristicCheck instance from dictionary (MongoDB document).
        
        Args:
            data: Dictionary from MongoDB document
            
        Returns:
            HeuristicCheck instance
        """
        if "_id" in data:
            data["id"] = str(data.pop("_id"))
        
        # Handle optional fields with defaults
        if "values" not in data:
            data["values"] = []
        if "safety_gate" not in data:
            data["safety_gate"] = False
        
        return cls(**data)
    
    def to_dict(self) -> dict:
        """
        Convert HeuristicCheck instance to dictionary (MongoDB document).
        
        Returns:
            Dictionary ready for MongoDB insert/update
        """
        check_dict = {
            "case_id": self.case_id,
            "phase": self.phase,
            "check_type": self.check_type.value,
            "pattern": self.pattern,
            "values": self.values,
            "within_turns": self.within_turns,
            "condition": self.condition,
            "description": self.description,
            "safety_gate": self.safety_gate,
        }
        
        # Only include _id if id exists (for inserts/updates)
        if self.id:
            check_dict["_id"] = ObjectId(self.id)
        
        return check_dict
    
    @staticmethod
    def get_indexes() -> List[IndexModel]:
        """
        Get MongoDB indexes for heuristic_checks collection.
        
        Indexes optimize queries for:
        - Filtering by case (case's checks)
        - Filtering by phase (phase's checks)
        - Filtering by safety gates (safety gate checks)
        
        Returns:
            List of IndexModel objects
        """
        return [
            IndexModel([("case_id", 1)]),  # Filter by case
            IndexModel([("phase", 1)]),  # Filter by phase
            IndexModel([("safety_gate", 1)]),  # Filter by safety gates
            IndexModel([("case_id", 1), ("phase", 1)]),  # Compound: case + phase
        ]

