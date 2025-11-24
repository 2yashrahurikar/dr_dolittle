"""
TurnLog Model for Oral Boards Simulation

A TurnLog records one exchange in the dialogue:
- Examiner prompt/message
- Candidate response
- Turn number (1-18)
- Phase when turn occurred
- Signals emitted (phase transitions, safety flags, etc.)
- Heuristic checks that matched

Usage:
    turn_log = TurnLog(
        turn_number=5,
        phase="Workup",
        examiner_message="What would you like to know about this patient?",
        candidate_message="I'd like to see the physical exam findings.",
        emitted_signals={"info_requested": "PE"},
        heuristic_hits=["check_pe_requested"]
    )
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from bson import ObjectId


class TurnLog:
    """
    TurnLog model for oral boards simulation.
    
    A TurnLog records one exchange (examiner prompt + candidate response) in
    the dialogue. It tracks the turn number, phase, messages, and any signals
    or heuristic checks that matched.
    
    Attributes:
        id: Unique turn log ID (MongoDB ObjectId as string, optional)
        turn_number: Candidate turn number (1-18)
        phase: Phase name when turn occurred (e.g., "Workup", "Op Plan")
        examiner_message: Examiner's message/prompt
        candidate_message: Candidate's response
        timestamp: When turn occurred
        emitted_signals: Dictionary of signals emitted during this turn
            Examples:
                - {"phase_entered": "Workup"}
                - {"info_requested": "PE"}
                - {"safety_flag": ["no_antibiotics"]}
                - {"phase_transition": "Op Plan"}
        heuristic_hits: List of heuristic check IDs that matched this turn
    """
    
    def __init__(
        self,
        id: Optional[str] = None,
        turn_number: int = 0,
        phase: str = "",
        examiner_message: str = "",
        candidate_message: str = "",
        timestamp: Optional[datetime] = None,
        emitted_signals: Optional[Dict[str, Any]] = None,
        heuristic_hits: Optional[List[str]] = None,
        **kwargs
    ):
        self.id = str(id) if id else None
        self.turn_number = turn_number
        self.phase = phase
        self.examiner_message = examiner_message
        self.candidate_message = candidate_message
        self.timestamp = timestamp or datetime.utcnow()
        self.emitted_signals = emitted_signals or {}
        self.heuristic_hits = heuristic_hits or []
    
    @classmethod
    def from_dict(cls, data: dict) -> "TurnLog":
        """
        Create TurnLog instance from dictionary.
        
        Args:
            data: Dictionary representation of turn log
            
        Returns:
            TurnLog instance
        """
        if "_id" in data:
            data["id"] = str(data.pop("_id"))
        
        # Handle optional fields with defaults
        if "emitted_signals" not in data:
            data["emitted_signals"] = {}
        if "heuristic_hits" not in data:
            data["heuristic_hits"] = []
        if "timestamp" not in data:
            data["timestamp"] = datetime.utcnow()
        
        return cls(**data)
    
    def to_dict(self) -> dict:
        """
        Convert TurnLog instance to dictionary.
        
        Returns:
            Dictionary representation of turn log
        """
        turn_dict = {
            "turn_number": self.turn_number,
            "phase": self.phase,
            "examiner_message": self.examiner_message,
            "candidate_message": self.candidate_message,
            "timestamp": self.timestamp,
            "emitted_signals": self.emitted_signals,
            "heuristic_hits": self.heuristic_hits,
        }
        
        # Only include _id if id exists (for inserts/updates)
        if self.id:
            turn_dict["_id"] = ObjectId(self.id)
        
        return turn_dict

