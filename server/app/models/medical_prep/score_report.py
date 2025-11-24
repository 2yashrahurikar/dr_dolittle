"""
ScoreReport Model for Oral Boards Simulation

A ScoreReport contains the evaluation results for a completed session.
It includes:
- Overall score (0-100)
- Domain scores (diagnosis, workup, op_plan, technique, complication, postop)
- Safety gate results (hard safety gates that must pass)
- Heuristic check hits
- Detailed feedback (strengths, gaps, action items, critical errors, pearls, pitfalls)

Usage:
    score_report = ScoreReport(
        session_id="session123",
        case_id="case456",
        user_id="user789",
        overall_score=85.5,
        by_domain={"diagnosis": 90, "workup": 80, ...},
        hard_safety_gates=SafetyGateStatus(passed=True, failed=[]),
        feedback=Feedback(...)
    )
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from bson import ObjectId
from pymongo import IndexModel
from enum import Enum


class SafetyGateStatus:
    """
    Hard safety gate results.
    
    Hard safety gates are critical requirements that must pass. If any gate
    fails, the candidate fails the case regardless of other scores.
    
    Attributes:
        passed: Whether all safety gates passed (True = passed, False = failed)
        failed: List of failed gate IDs (empty if all passed)
        details: Dictionary of explanations for each gate
            Key: gate ID
            Value: explanation (e.g., "Candidate did not mention IV antibiotics within first 2 turns")
    """
    
    def __init__(
        self,
        passed: bool = True,
        failed: Optional[List[str]] = None,
        details: Optional[Dict[str, str]] = None
    ):
        self.passed = passed
        self.failed = failed or []
        self.details = details or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "passed": self.passed,
            "failed": self.failed,
            "details": self.details
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SafetyGateStatus":
        """Create from dictionary"""
        return cls(
            passed=data.get("passed", True),
            failed=data.get("failed", []),
            details=data.get("details", {})
        )


class HeuristicHit:
    """
    Heuristic check hit record.
    
    Records when a heuristic check matched during the dialogue.
    
    Attributes:
        check_id: Heuristic check ID that matched
        turn_number: Turn number when check matched
        phase: Phase when check matched
        description: Human-readable description of the check
        safety_gate: Whether this is a hard safety gate
    """
    
    def __init__(
        self,
        check_id: str = "",
        turn_number: int = 0,
        phase: str = "",
        description: str = "",
        safety_gate: bool = False
    ):
        self.check_id = check_id
        self.turn_number = turn_number
        self.phase = phase
        self.description = description
        self.safety_gate = safety_gate
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "check_id": self.check_id,
            "turn_number": self.turn_number,
            "phase": self.phase,
            "description": self.description,
            "safety_gate": self.safety_gate
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "HeuristicHit":
        """Create from dictionary"""
        return cls(
            check_id=data.get("check_id", ""),
            turn_number=data.get("turn_number", 0),
            phase=data.get("phase", ""),
            description=data.get("description", ""),
            safety_gate=data.get("safety_gate", False)
        )


class Feedback:
    """
    Detailed feedback for candidate.
    
    Provides educational feedback to help the candidate learn and improve.
    Shown to candidate after case completion.
    
    Attributes:
        strengths: List of what candidate did well
        gaps: List of areas for improvement
        action_items: List of specific actions to take
        critical_errors: List of critical mistakes made
        pearls: List of key learning points (from golden_responses)
        pitfalls: List of common mistakes to avoid (from golden_responses)
    """
    
    def __init__(
        self,
        strengths: Optional[List[str]] = None,
        gaps: Optional[List[str]] = None,
        action_items: Optional[List[str]] = None,
        critical_errors: Optional[List[str]] = None,
        pearls: Optional[List[str]] = None,
        pitfalls: Optional[List[str]] = None
    ):
        self.strengths = strengths or []
        self.gaps = gaps or []
        self.action_items = action_items or []
        self.critical_errors = critical_errors or []
        self.pearls = pearls or []
        self.pitfalls = pitfalls or []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "strengths": self.strengths,
            "gaps": self.gaps,
            "action_items": self.action_items,
            "critical_errors": self.critical_errors,
            "pearls": self.pearls,
            "pitfalls": self.pitfalls
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Feedback":
        """Create from dictionary"""
        return cls(
            strengths=data.get("strengths", []),
            gaps=data.get("gaps", []),
            action_items=data.get("action_items", []),
            critical_errors=data.get("critical_errors", []),
            pearls=data.get("pearls", []),
            pitfalls=data.get("pitfalls", [])
        )


class ScoreReport:
    """
    ScoreReport model for oral boards simulation.
    
    A ScoreReport contains the evaluation results for a completed session.
    It includes overall score, domain scores, safety gate results, heuristic
    check hits, and detailed feedback.
    
    Attributes:
        id: Unique score report ID (MongoDB ObjectId as string)
        session_id: Session that was evaluated
        case_id: Case that was evaluated
        user_id: Candidate user ID
        
        # Scores
        overall_score: Overall score (0-100)
        by_domain: Dictionary of domain scores (0-100 each)
            - diagnosis: Diagnosis domain score
            - workup: Workup domain score
            - op_plan: Operative plan domain score
            - technique: Technique domain score
            - complication: Complication handling score
            - postop: Post-operative care score
        
        # Safety Gates
        hard_safety_gates: Hard safety gate results (SafetyGateStatus)
        heuristic_hits: List of heuristic checks that matched (List[HeuristicHit])
        
        # Feedback
        feedback: Detailed feedback (Feedback)
        
        # Metadata
        evaluated_at: When evaluation occurred
        grading_model_version: LLM model version used
        consistency_score: Evaluation consistency score (0-1.0, optional)
    """
    
    def __init__(
        self,
        id: Optional[str] = None,
        session_id: str = "",
        case_id: str = "",
        user_id: str = "",
        overall_score: float = 0.0,
        by_domain: Optional[Dict[str, float]] = None,
        hard_safety_gates: Optional[SafetyGateStatus] = None,
        heuristic_hits: Optional[List[Dict[str, Any]]] = None,  # List of HeuristicHit dicts
        feedback: Optional[Feedback] = None,
        evaluated_at: Optional[datetime] = None,
        grading_model_version: str = "",
        consistency_score: Optional[float] = None,
        **kwargs
    ):
        self.id = str(id) if id else None
        self.session_id = session_id
        self.case_id = case_id
        self.user_id = user_id
        self.overall_score = overall_score
        self.by_domain = by_domain or {
            "diagnosis": 0.0,
            "workup": 0.0,
            "op_plan": 0.0,
            "technique": 0.0,
            "complication": 0.0,
            "postop": 0.0
        }
        self.hard_safety_gates = hard_safety_gates or SafetyGateStatus()
        self.heuristic_hits = heuristic_hits or []  # List of heuristic hit dictionaries
        self.feedback = feedback or Feedback()
        self.evaluated_at = evaluated_at or datetime.utcnow()
        self.grading_model_version = grading_model_version
        self.consistency_score = consistency_score
    
    @classmethod
    def from_dict(cls, data: dict) -> "ScoreReport":
        """
        Create ScoreReport instance from dictionary (MongoDB document).
        
        Args:
            data: Dictionary from MongoDB document
            
        Returns:
            ScoreReport instance
        """
        if "_id" in data:
            data["id"] = str(data.pop("_id"))
        
        # Handle nested objects
        if "hard_safety_gates" in data and isinstance(data["hard_safety_gates"], dict):
            data["hard_safety_gates"] = SafetyGateStatus.from_dict(data["hard_safety_gates"])
        
        if "feedback" in data and isinstance(data["feedback"], dict):
            data["feedback"] = Feedback.from_dict(data["feedback"])
        
        # Handle optional fields with defaults
        if "by_domain" not in data:
            data["by_domain"] = {}
        if "heuristic_hits" not in data:
            data["heuristic_hits"] = []
        if "overall_score" not in data:
            data["overall_score"] = 0.0
        
        return cls(**data)
    
    def to_dict(self) -> dict:
        """
        Convert ScoreReport instance to dictionary (MongoDB document).
        
        Returns:
            Dictionary ready for MongoDB insert/update
        """
        report_dict = {
            "session_id": self.session_id,
            "case_id": self.case_id,
            "user_id": self.user_id,
            "overall_score": self.overall_score,
            "by_domain": self.by_domain,
            "hard_safety_gates": self.hard_safety_gates.to_dict() if self.hard_safety_gates else SafetyGateStatus().to_dict(),
            "heuristic_hits": self.heuristic_hits,  # List of heuristic hit dictionaries
            "feedback": self.feedback.to_dict() if self.feedback else Feedback().to_dict(),
            "evaluated_at": self.evaluated_at,
            "grading_model_version": self.grading_model_version,
            "consistency_score": self.consistency_score,
        }
        
        # Only include _id if id exists (for inserts/updates)
        if self.id:
            report_dict["_id"] = ObjectId(self.id)
        
        return report_dict
    
    @staticmethod
    def get_indexes() -> List[IndexModel]:
        """
        Get MongoDB indexes for score_reports collection.
        
        Indexes optimize queries for:
        - Filtering by session (session's report)
        - Filtering by case (case's reports)
        - Filtering by user (user's reports)
        - Sorting by evaluation date
        
        Returns:
            List of IndexModel objects
        """
        return [
            IndexModel([("session_id", 1)]),  # Filter by session
            IndexModel([("case_id", 1)]),  # Filter by case
            IndexModel([("user_id", 1)]),  # Filter by user
            IndexModel([("evaluated_at", -1)]),  # Sort by evaluation date (newest first)
            IndexModel([("user_id", 1), ("case_id", 1)]),  # Compound: user + case
        ]

