"""
Session Model for Oral Boards Simulation

A Session tracks a candidate's attempt at a case. It records:
- Current phase and phase history
- Turn count (0-18, with warning at 15, hard stop at 18)
- Dialogue history (all turns)
- Disclosed information (what has been revealed)
- Timing information
- Status (in_progress, completed, timeout, turn_limit_reached)
- Evaluation results (after completion)

Usage:
    session = Session(
        user_id="user123",
        case_id="case456",
        current_phase="Workup",
        turn_count=5,
        max_turns=18
    )
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from bson import ObjectId
from pymongo import IndexModel
from enum import Enum


class SessionStatus(str, Enum):
    """Session status values"""
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    TIMEOUT = "timeout"
    TURN_LIMIT_REACHED = "turn_limit_reached"
    ABANDONED = "abandoned"


class EvaluationStatus(str, Enum):
    """Evaluation status values"""
    PENDING = "pending"
    EVALUATING = "evaluating"
    COMPLETED = "completed"
    FAILED = "failed"


class PhaseTransition:
    """
    Phase transition record.
    
    Tracks when and how the session transitioned between phases.
    
    Attributes:
        from_phase: Phase name transitioned from
        to_phase: Phase name transitioned to
        transition_method: How transition occurred ("explicit", "nlp_detected", "time_limit", "examiner_determined")
        timestamp: When transition occurred
        turn_number: Turn number when transition occurred
    """
    
    def __init__(
        self,
        from_phase: str = "",
        to_phase: str = "",
        transition_method: str = "examiner_determined",
        timestamp: Optional[datetime] = None,
        turn_number: int = 0
    ):
        self.from_phase = from_phase
        self.to_phase = to_phase
        self.transition_method = transition_method
        self.timestamp = timestamp or datetime.utcnow()
        self.turn_number = turn_number
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "from_phase": self.from_phase,
            "to_phase": self.to_phase,
            "transition_method": self.transition_method,
            "timestamp": self.timestamp,
            "turn_number": self.turn_number
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PhaseTransition":
        """Create from dictionary"""
        return cls(
            from_phase=data.get("from_phase", ""),
            to_phase=data.get("to_phase", ""),
            transition_method=data.get("transition_method", "examiner_determined"),
            timestamp=data.get("timestamp"),
            turn_number=data.get("turn_number", 0)
        )


class Session:
    """
    Session model for oral boards simulation.
    
    A Session tracks a candidate's attempt at a case. It records all dialogue,
    phase transitions, disclosed information, and evaluation results.
    
    Attributes:
        id: Unique session ID (MongoDB ObjectId as string)
        user_id: Candidate user ID
        case_id: Case being attempted
        
        # Session State
        current_phase: Current phase name (e.g., "Workup", "Op Plan")
        phase_history: List of phase transitions (List[PhaseTransition])
        turn_count: Number of candidate turns (0-18)
        max_turns: Maximum turns allowed (18)
        
        # Dialogue
        dialogue_history: List of all turns in the dialogue (List[TurnLog])
        disclosed_information: Dictionary tracking what information has been disclosed
            Key: disclosure type (e.g., "HPI", "PE", "Labs")
            Value: disclosed information
        
        # Timing
        started_at: Session start time
        completed_at: Session completion time (None if in progress)
        time_spent: Total time spent in seconds
        
        # Status
        status: Session status ("in_progress", "completed", "timeout", "turn_limit_reached")
        
        # Evaluation
        score_report_id: ID of score report (if evaluated)
        evaluation_status: Evaluation status ("pending", "evaluating", "completed", "failed")
    """
    
    def __init__(
        self,
        id: Optional[str] = None,
        user_id: str = "",
        case_id: str = "",
        current_phase: str = "Case Intro",
        phase_history: Optional[List[Dict[str, Any]]] = None,  # List of PhaseTransition dicts
        turn_count: int = 0,
        max_turns: int = 18,
        dialogue_history: Optional[List[Dict[str, Any]]] = None,  # List of TurnLog dicts
        disclosed_information: Optional[Dict[str, Any]] = None,
        started_at: Optional[datetime] = None,
        completed_at: Optional[datetime] = None,
        time_spent: int = 0,
        status: SessionStatus = SessionStatus.IN_PROGRESS,
        score_report_id: Optional[str] = None,
        evaluation_status: EvaluationStatus = EvaluationStatus.PENDING,
        **kwargs
    ):
        self.id = str(id) if id else None
        self.user_id = user_id
        self.case_id = case_id
        self.current_phase = current_phase
        self.phase_history = phase_history or []  # List of phase transition dictionaries
        self.turn_count = turn_count
        self.max_turns = max_turns
        self.dialogue_history = dialogue_history or []  # List of turn log dictionaries
        self.disclosed_information = disclosed_information or {}  # Dict of disclosed info
        self.started_at = started_at or datetime.utcnow()
        self.completed_at = completed_at
        self.time_spent = time_spent
        self.status = status if isinstance(status, SessionStatus) else SessionStatus(status)
        self.score_report_id = score_report_id
        self.evaluation_status = evaluation_status if isinstance(evaluation_status, EvaluationStatus) else EvaluationStatus(evaluation_status)
    
    @classmethod
    def from_dict(cls, data: dict) -> "Session":
        """
        Create Session instance from dictionary (MongoDB document).
        
        Args:
            data: Dictionary from MongoDB document
            
        Returns:
            Session instance
        """
        if "_id" in data:
            data["id"] = str(data.pop("_id"))
        
        # Handle optional fields with defaults
        if "phase_history" not in data:
            data["phase_history"] = []
        if "dialogue_history" not in data:
            data["dialogue_history"] = []
        if "disclosed_information" not in data:
            data["disclosed_information"] = {}
        if "turn_count" not in data:
            data["turn_count"] = 0
        if "max_turns" not in data:
            data["max_turns"] = 18
        if "time_spent" not in data:
            data["time_spent"] = 0
        if "status" not in data:
            data["status"] = SessionStatus.IN_PROGRESS.value
        if "evaluation_status" not in data:
            data["evaluation_status"] = EvaluationStatus.PENDING.value
        
        return cls(**data)
    
    def to_dict(self) -> dict:
        """
        Convert Session instance to dictionary (MongoDB document).
        
        Returns:
            Dictionary ready for MongoDB insert/update
        """
        session_dict = {
            "user_id": self.user_id,
            "case_id": self.case_id,
            "current_phase": self.current_phase,
            "phase_history": self.phase_history,  # List of phase transition dictionaries
            "turn_count": self.turn_count,
            "max_turns": self.max_turns,
            "dialogue_history": self.dialogue_history,  # List of turn log dictionaries
            "disclosed_information": self.disclosed_information,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "time_spent": self.time_spent,
            "status": self.status.value,
            "score_report_id": self.score_report_id,
            "evaluation_status": self.evaluation_status.value,
        }
        
        # Only include _id if id exists (for inserts/updates)
        if self.id:
            session_dict["_id"] = ObjectId(self.id)
        
        return session_dict
    
    @staticmethod
    def get_indexes() -> List[IndexModel]:
        """
        Get MongoDB indexes for sessions collection.
        
        Indexes optimize queries for:
        - Filtering by user (user's sessions)
        - Filtering by case (case's sessions)
        - Filtering by status
        - Sorting by start time
        
        Returns:
            List of IndexModel objects
        """
        return [
            IndexModel([("user_id", 1)]),  # Filter by user
            IndexModel([("case_id", 1)]),  # Filter by case
            IndexModel([("status", 1)]),  # Filter by status
            IndexModel([("started_at", -1)]),  # Sort by start time (newest first)
            IndexModel([("user_id", 1), ("status", 1)]),  # Compound: user + status
            IndexModel([("case_id", 1), ("status", 1)]),  # Compound: case + status
        ]

