"""
Phase State Machine: Manages phase transitions in oral boards simulation

This utility manages phase transitions based on:
- Explicit user requests
- NLP detection of phase transition intent
- Time limits
- Examiner determination

Usage:
    state_machine = PhaseStateMachine(case=case, session=session)
    can_transition, next_phase = await state_machine.can_transition_to("Op Plan")
    if can_transition:
        await state_machine.transition_to("Op Plan", "explicit")
"""
import logging
from typing import Optional, Tuple, Dict, Any
from app.models.medical_prep.case import Case
from app.models.medical_prep.session import Session

logger = logging.getLogger(__name__)


class PhaseStateMachine:
    """State machine for managing phase transitions"""
    
    # Standard phase order
    PHASE_ORDER = [
        "Case Intro",
        "Workup",
        "Op Plan",
        "Intraop",
        "Complication",  # Optional
        "Post-op",
        "Debrief"
    ]
    
    def __init__(self, case: Case, session: Session):
        """
        Initialize phase state machine.
        
        Args:
            case: Case being simulated
            session: Current session
        """
        self.case = case
        self.session = session
        self.phases = case.phases or []
    
    def get_current_phase_index(self) -> int:
        """
        Get index of current phase in phase order.
        
        Returns:
            Phase index or -1 if not found
        """
        try:
            return self.PHASE_ORDER.index(self.session.current_phase)
        except ValueError:
            return -1
    
    def get_next_phase(self) -> Optional[str]:
        """
        Get next phase in sequence.
        
        Returns:
            Next phase name or None if at last phase
        """
        current_index = self.get_current_phase_index()
        if current_index < 0 or current_index >= len(self.PHASE_ORDER) - 1:
            return None
        
        next_phase_name = self.PHASE_ORDER[current_index + 1]
        
        # Check if next phase exists in case
        if self._phase_exists_in_case(next_phase_name):
            return next_phase_name
        
        # Skip to next available phase
        for i in range(current_index + 1, len(self.PHASE_ORDER)):
            if self._phase_exists_in_case(self.PHASE_ORDER[i]):
                return self.PHASE_ORDER[i]
        
        return None
    
    def can_transition_to(self, target_phase: str) -> Tuple[bool, str]:
        """
        Check if transition to target phase is allowed.
        
        Args:
            target_phase: Target phase name
            
        Returns:
            Tuple of (can_transition, reason)
        """
        # Check if target phase exists in case
        if not self._phase_exists_in_case(target_phase):
            return False, f"Phase '{target_phase}' does not exist in this case"
        
        # Check if target phase is next in sequence
        next_phase = self.get_next_phase()
        if target_phase == next_phase:
            return True, "Next phase in sequence"
        
        # Check if target phase is later in sequence (allow skipping)
        current_index = self.get_current_phase_index()
        try:
            target_index = self.PHASE_ORDER.index(target_phase)
            if target_index > current_index:
                return True, "Later phase in sequence"
            else:
                return False, f"Cannot transition backwards from {self.session.current_phase} to {target_phase}"
        except ValueError:
            return False, f"Unknown phase: {target_phase}"
    
    def _phase_exists_in_case(self, phase_name: str) -> bool:
        """
        Check if phase exists in case.
        
        Args:
            phase_name: Phase name to check
            
        Returns:
            True if phase exists, False otherwise
        """
        if not self.phases:
            return False
        
        for phase in self.phases:
            if phase.get("name") == phase_name:
                return True
        
        return False
    
    def get_phase_config(self, phase_name: str) -> Optional[Dict[str, Any]]:
        """
        Get phase configuration.
        
        Args:
            phase_name: Phase name
            
        Returns:
            Phase configuration dictionary or None if not found
        """
        if not self.phases:
            return None
        
        for phase in self.phases:
            if phase.get("name") == phase_name:
                return phase
        
        return None

