"""
Phase State Machine: LangGraph workflow for phase transitions

This workflow explicitly models the phase progression as a state machine:
Case Intro → Workup → Op Plan → Intraop → [Complication?] → Post-op → Debrief → End

Usage:
    workflow = create_phase_state_machine()
    result = await workflow.ainvoke(initial_state)
"""
import logging
from typing import TypedDict, List, Dict, Any, Optional, Literal
from langgraph.graph import StateGraph, END
from app.models.medical_prep.session import Session
from app.models.medical_prep.case import Case
from app.models.user import User
from app.services.medical_prep.session_service import SessionService
from app.core.database import get_database
from datetime import datetime
from bson import ObjectId

logger = logging.getLogger(__name__)


class PhaseState(TypedDict):
    """State for phase state machine workflow"""
    # Input
    session: Session
    case: Case
    user: User
    target_phase: Optional[str]  # Phase to transition to (if explicit)
    
    # Intermediate state
    current_phase: str
    phase_transitions: List[Dict[str, Any]]
    time_remaining: Optional[int]  # Time remaining in current phase (minutes)
    turn_count: int
    
    # Output
    transition_result: Dict[str, Any]
    can_transition: bool
    next_phase: Optional[str]
    warning: Optional[str]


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


def create_phase_state_machine():
    """Create LangGraph workflow for phase state machine"""
    
    workflow = StateGraph(PhaseState)
    session_service = SessionService()
    
    # Helper function to get phase index
    def get_phase_index(phase_name: str) -> int:
        """Get index of phase in phase order"""
        try:
            return PHASE_ORDER.index(phase_name)
        except ValueError:
            return -1
    
    # Helper function to get next phase
    def get_next_phase(current_phase: str, case: Case) -> Optional[str]:
        """Get next phase in sequence"""
        current_index = get_phase_index(current_phase)
        if current_index == -1:
            return None
        
        # Check if next phase exists in case
        if current_index + 1 < len(PHASE_ORDER):
            next_phase_name = PHASE_ORDER[current_index + 1]
            # Check if this phase exists in case
            case_phases = [p.get("name") if isinstance(p, dict) else p.name for p in (case.phases or [])]
            if next_phase_name in case_phases:
                return next_phase_name
        
        return None
    
    # Helper function to check if phase transition is allowed
    def can_transition_to(current_phase: str, target_phase: str, case: Case) -> bool:
        """Check if transition from current to target phase is allowed"""
        current_index = get_phase_index(current_phase)
        target_index = get_phase_index(target_phase)
        
        if current_index == -1 or target_index == -1:
            return False
        
        # Can only move forward (or stay in same phase)
        if target_index < current_index:
            return False
        
        # Check if target phase exists in case
        case_phases = [p.get("name") if isinstance(p, dict) else p.name for p in (case.phases or [])]
        if target_phase not in case_phases:
            return False
        
        return True
    
    # Node functions for each phase
    async def case_intro_node(state: PhaseState) -> PhaseState:
        """Handle Case Intro phase"""
        state["current_phase"] = "Case Intro"
        state["next_phase"] = get_next_phase("Case Intro", state["case"])
        return state
    
    async def workup_node(state: PhaseState) -> PhaseState:
        """Handle Workup phase"""
        state["current_phase"] = "Workup"
        state["next_phase"] = get_next_phase("Workup", state["case"])
        return state
    
    async def op_plan_node(state: PhaseState) -> PhaseState:
        """Handle Op Plan phase"""
        state["current_phase"] = "Op Plan"
        state["next_phase"] = get_next_phase("Op Plan", state["case"])
        return state
    
    async def intraop_node(state: PhaseState) -> PhaseState:
        """Handle Intraop phase"""
        state["current_phase"] = "Intraop"
        state["next_phase"] = get_next_phase("Intraop", state["case"])
        return state
    
    async def complication_node(state: PhaseState) -> PhaseState:
        """Handle Complication phase (optional)"""
        state["current_phase"] = "Complication"
        state["next_phase"] = get_next_phase("Complication", state["case"])
        return state
    
    async def post_op_node(state: PhaseState) -> PhaseState:
        """Handle Post-op phase"""
        state["current_phase"] = "Post-op"
        state["next_phase"] = get_next_phase("Post-op", state["case"])
        return state
    
    async def debrief_node(state: PhaseState) -> PhaseState:
        """Handle Debrief phase (final phase)"""
        state["current_phase"] = "Debrief"
        state["next_phase"] = None  # No next phase
        return state
    
    async def transition_handler_node(state: PhaseState) -> PhaseState:
        """Handle phase transition"""
        try:
            session = state["session"]
            case = state["case"]
            user = state["user"]
            target_phase = state.get("target_phase")
            current_phase = session.current_phase
            
            # If no target phase specified, get next phase
            if not target_phase:
                target_phase = get_next_phase(current_phase, case)
            
            # Check if transition is allowed
            if target_phase and can_transition_to(current_phase, target_phase, case):
                # Update session phase
                old_phase = current_phase
                session.current_phase = target_phase
                
                # Record transition
                if not session.phase_history:
                    session.phase_history = []
                
                transition_record = {
                    "from_phase": old_phase,
                    "to_phase": target_phase,
                    "transition_method": "state_machine",
                    "timestamp": datetime.utcnow(),
                    "turn_number": session.turn_count
                }
                session.phase_history.append(transition_record)
                
                # Update session in database
                db = get_database()
                await db.sessions.update_one(
                    {"_id": ObjectId(session.id)},
                    {
                        "$set": {
                            "current_phase": target_phase,
                            "phase_history": session.phase_history,
                            "updated_at": datetime.utcnow()
                        }
                    }
                )
                
                state["current_phase"] = target_phase
                state["can_transition"] = True
                state["transition_result"] = {
                    "from_phase": old_phase,
                    "to_phase": target_phase,
                    "success": True
                }
            else:
                state["can_transition"] = False
                state["transition_result"] = {
                    "from_phase": current_phase,
                    "to_phase": target_phase,
                    "success": False,
                    "reason": "Transition not allowed"
                }
            
            return state
            
        except Exception as e:
            logger.error(f"Error in transition handler node: {e}", exc_info=True)
            state["can_transition"] = False
            state["transition_result"] = {
                "success": False,
                "error": str(e)
            }
            return state
    
    # Conditional routing function
    def route_by_phase(state: PhaseState) -> str:
        """Route to appropriate phase node"""
        current_phase = state.get("current_phase", state["session"].current_phase)
        
        # Map phase names to node names
        phase_to_node = {
            "Case Intro": "case_intro",
            "Workup": "workup",
            "Op Plan": "op_plan",
            "Intraop": "intraop",
            "Complication": "complication",
            "Post-op": "post_op",
            "Debrief": "debrief"
        }
        
        return phase_to_node.get(current_phase, "case_intro")
    
    # Add phase nodes
    workflow.add_node("case_intro", case_intro_node)
    workflow.add_node("workup", workup_node)
    workflow.add_node("op_plan", op_plan_node)
    workflow.add_node("intraop", intraop_node)
    workflow.add_node("complication", complication_node)
    workflow.add_node("post_op", post_op_node)
    workflow.add_node("debrief", debrief_node)
    workflow.add_node("transition_handler", transition_handler_node)
    
    # Set entry point
    workflow.set_entry_point("transition_handler")
    
    # After transition handler, route to appropriate phase node
    workflow.add_conditional_edges(
        "transition_handler",
        route_by_phase,
        {
            "case_intro": "case_intro",
            "workup": "workup",
            "op_plan": "op_plan",
            "intraop": "intraop",
            "complication": "complication",
            "post_op": "post_op",
            "debrief": "debrief"
        }
    )
    
    # All phase nodes end
    workflow.add_edge("case_intro", END)
    workflow.add_edge("workup", END)
    workflow.add_edge("op_plan", END)
    workflow.add_edge("intraop", END)
    workflow.add_edge("complication", END)
    workflow.add_edge("post_op", END)
    workflow.add_edge("debrief", END)
    
    return workflow.compile()

