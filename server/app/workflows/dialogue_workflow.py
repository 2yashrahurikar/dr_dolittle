"""
Dialogue Workflow: LangGraph workflow for dialogue orchestration

This workflow orchestrates the dialogue flow using LangGraph:
1. Detect intent from candidate message
2. Handle information requests (if detected)
3. Handle phase transitions (if detected)
4. Generate examiner response
5. Create turn log and update session

Usage:
    workflow = create_dialogue_workflow()
    result = await workflow.ainvoke(initial_state)
"""
import logging
from datetime import datetime
from typing import TypedDict, List, Dict, Any, Optional, Literal
from langgraph.graph import StateGraph, END
from app.agents.dialogue import (
    IntentDetectorAgent,
    InformationDisclosureAgent,
    PhaseTransitionAgent,
    ExaminerAgent,
)
from app.agents.dialogue.phase_readiness_agent import PhaseReadinessAgent
from app.models.medical_prep.session import Session
from app.models.medical_prep.case import Case
from app.models.medical_prep.turn_log import TurnLog
from app.models.user import User
from app.services.medical_prep.session_service import SessionService
from app.utils.medical_prep.phase_state_machine import PhaseStateMachine
from app.core.database import get_database
from bson import ObjectId

logger = logging.getLogger(__name__)


class DialogueState(TypedDict):
    """State for dialogue workflow"""
    # Input
    candidate_message: str
    session: Session
    case: Case
    user: User
    
    # Intermediate state
    intent: str  # "information_request", "phase_transition", "regular_response"
    detected_value: Optional[str]  # Disclosure type or phase name
    information_result: Optional[Dict[str, Any]]  # Result from information disclosure
    phase_transition_result: Optional[Dict[str, Any]]  # Result from phase transition
    phase_readiness_result: Optional[Dict[str, Any]]  # Result from phase readiness evaluation
    
    # Output
    examiner_response: str
    turn_log: Dict[str, Any]
    warning: Optional[str]
    is_complete: bool
    signals: Dict[str, Any]


def create_dialogue_workflow():
    """Create LangGraph workflow for dialogue"""
    
    workflow = StateGraph(DialogueState)
    
    # Create agents (shared across nodes)
    intent_agent = IntentDetectorAgent()
    info_agent = InformationDisclosureAgent()
    transition_agent = PhaseTransitionAgent()
    examiner_agent = ExaminerAgent()
    readiness_agent = PhaseReadinessAgent()
    session_service = SessionService()
    
    # Create node functions
    async def intent_detector_node(state: DialogueState) -> DialogueState:
        """Detect intent from candidate message"""
        try:
            session = state["session"]
            case = state["case"]
            message = state["candidate_message"]
            
            # Get current phase configuration
            current_phase = session.current_phase
            phase_config = _get_phase_config(case, current_phase)
            allowed_disclosures = phase_config.get("allowed_disclosures", []) if phase_config else []
            available_phases = [phase.get("name") for phase in (case.phases or [])]
            
            # Detect intent (async method)
            intent_result = await intent_agent.detect(
                message=message,
                current_phase=current_phase,
                allowed_disclosures=allowed_disclosures,
                available_phases=available_phases
            )
            
            state["intent"] = intent_result["intent_type"]
            state["detected_value"] = intent_result.get("detected_value")
            
            return state
            
        except Exception as e:
            logger.error(f"Error in intent detector node: {e}", exc_info=True)
            state["intent"] = "regular_response"
            state["detected_value"] = None
            return state
    
    async def information_handler_node(state: DialogueState) -> DialogueState:
        """Handle information disclosure request"""
        try:
            session = state["session"]
            case = state["case"]
            user = state["user"]
            disclosure_type = state["detected_value"]
            
            if not disclosure_type:
                return state
            
            # Request information
            result = await info_agent.handle_request(
                session=session,
                case=case,
                disclosure_type=disclosure_type,
                user=user
            )
            
            state["information_result"] = result
            
            # Update disclosed information in session
            if result.get("is_allowed") and result.get("information"):
                if not session.disclosed_information:
                    session.disclosed_information = {}
                session.disclosed_information[disclosure_type] = result["information"]
            
            return state
            
        except Exception as e:
            logger.error(f"Error in information handler node: {e}", exc_info=True)
            state["information_result"] = {
                "is_allowed": False,
                "message": f"Error processing information request: {str(e)}"
            }
            return state
    
    async def transition_handler_node(state: DialogueState) -> DialogueState:
        """Handle phase transition"""
        try:
            session = state["session"]
            case = state["case"]
            user = state["user"]
            target_phase = state["detected_value"]
            
            if not target_phase:
                return state
            
            # Transition to target phase
            result = await transition_agent.transition_to(
                session=session,
                case=case,
                target_phase=target_phase,
                transition_method="nlp",
                user=user
            )
            
            state["phase_transition_result"] = result
            
            # Update session phase
            if result.get("is_successful"):
                session.current_phase = result["to_phase"]
            
            return state
            
        except Exception as e:
            logger.error(f"Error in transition handler node: {e}", exc_info=True)
            state["phase_transition_result"] = {
                "is_successful": False,
                "message": f"Error processing phase transition: {str(e)}"
            }
            return state
    
    async def examiner_generator_node(state: DialogueState) -> DialogueState:
        """Generate examiner response and create turn log"""
        try:
            session = state["session"]
            case = state["case"]
            user = state["user"]
            candidate_message = state["candidate_message"]
            
            # Check if session is still in progress
            if session.status.value != "in_progress":
                state["examiner_response"] = f"Session is {session.status.value}. Cannot process messages."
                state["is_complete"] = True
                return state
            
            # Check turn limit
            if session.turn_count >= session.max_turns:
                await session_service.complete_session(session.id, user)
                state["examiner_response"] = "You have reached the maximum number of turns. The session has ended."
                state["warning"] = "You have reached the maximum of 18 turns. The session will end."
                state["is_complete"] = True
                state["signals"] = {"turn_limit_reached": True}
                return state
            
            # Build examiner response context
            # Include information disclosure result if available
            disclosed_info = session.disclosed_information or {}
            if state.get("information_result") and state["information_result"].get("information"):
                # Information was just disclosed, include it in context
                disclosure_type = state["detected_value"]
                disclosed_info = disclosed_info.copy()
                disclosed_info[disclosure_type] = state["information_result"]["information"]
            
            # Generate examiner response
            examiner_response = await examiner_agent.generate_response(
                case=case,
                current_phase=session.current_phase,
                dialogue_history=session.dialogue_history,
                candidate_message=candidate_message,
                disclosed_information=disclosed_info
            )
            
            # Create turn log
            turn_number = session.turn_count + 1
            turn_log = TurnLog(
                turn_number=turn_number,
                phase=session.current_phase,
                examiner_message=examiner_response,
                candidate_message=candidate_message,
                timestamp=datetime.utcnow(),
                emitted_signals={},
                heuristic_hits=[]
            )
            
            # Update session turn count
            await session_service.update_turn_count(
                session.id,
                turn_number,
                user
            )
            
            # Add turn log to session
            session.dialogue_history.append(turn_log.to_dict())
            
            # Update session in database
            db = get_database()
            update_data = {
                "dialogue_history": session.dialogue_history,
                "turn_count": turn_number,
                "updated_at": datetime.utcnow()
            }
            
            # Update disclosed information if changed
            if session.disclosed_information:
                update_data["disclosed_information"] = session.disclosed_information
            
            # Update phase if transitioned
            if state.get("phase_transition_result") and state["phase_transition_result"].get("is_successful"):
                update_data["current_phase"] = session.current_phase
                # Update phase history
                if not session.phase_history:
                    session.phase_history = []
                from app.models.medical_prep.session import PhaseTransition
                phase_transition = PhaseTransition(
                    from_phase=state["phase_transition_result"]["from_phase"],
                    to_phase=state["phase_transition_result"]["to_phase"],
                    transition_method=state["phase_transition_result"]["transition_method"],
                    timestamp=datetime.utcnow(),
                    turn_number=turn_number
                )
                session.phase_history.append(phase_transition.to_dict())
                update_data["phase_history"] = session.phase_history
            
            await db.sessions.update_one(
                {"_id": ObjectId(session.id)},
                {"$set": update_data}
            )
            
            # Get turn warning
            warning = session_service.get_turn_warning(turn_number)
            
            # Check if session should be completed
            is_complete = turn_number >= session.max_turns
            
            # Emit signals
            signals = {
                "turn_count": turn_number,
                "max_turns": session.max_turns,
            }
            
            if warning:
                signals["turn_warning"] = warning
            
            if is_complete:
                signals["turn_limit_reached"] = True
            
            if state.get("phase_transition_result") and state["phase_transition_result"].get("is_successful"):
                signals["phase_transition"] = {
                    "from_phase": state["phase_transition_result"]["from_phase"],
                    "to_phase": state["phase_transition_result"]["to_phase"]
                }
            
            state["examiner_response"] = examiner_response
            state["turn_log"] = turn_log.to_dict()
            state["warning"] = warning
            state["is_complete"] = is_complete
            state["signals"] = signals
            
            # Check phase readiness for examiner-driven transitions
            # Only if no explicit transition was already triggered
            if not state.get("phase_transition_result"):
                try:
                    readiness_result = await readiness_agent.evaluate_readiness(
                        session=session,
                        case=case,
                        current_phase=session.current_phase,
                        dialogue_history=session.dialogue_history
                    )
                    state["phase_readiness_result"] = readiness_result
                except Exception as e:
                    logger.error(f"Error evaluating phase readiness: {e}", exc_info=True)
                    state["phase_readiness_result"] = {
                        "is_ready": False,
                        "confidence": 0.0,
                        "reason": f"Error: {str(e)}",
                        "next_phase": None
                    }
            
            return state
            
        except Exception as e:
            logger.error(f"Error in examiner generator node: {e}", exc_info=True)
            state["examiner_response"] = "I apologize, but I'm having trouble processing your request. Could you please rephrase?"
            state["warning"] = None
            state["is_complete"] = False
            state["signals"] = {}
            return state
    
    def route_by_intent(state: DialogueState) -> Literal["information_request", "phase_transition", "regular_response"]:
        """Route to next node based on detected intent"""
        intent = state.get("intent", "regular_response")
        
        if intent == "information_request":
            return "information_request"
        elif intent == "phase_transition":
            return "phase_transition"
        else:
            return "regular_response"
    
    async def phase_readiness_check_node(state: DialogueState) -> DialogueState:
        """Check if examiner should transition phase based on readiness"""
        try:
            session = state["session"]
            case = state["case"]
            user = state["user"]
            readiness_result = state.get("phase_readiness_result")
            
            if not readiness_result or not readiness_result.get("is_ready"):
                # Not ready for transition
                return state
            
            # Phase is ready - trigger transition
            next_phase = readiness_result.get("next_phase")
            if not next_phase:
                return state
            
            # Transition to next phase
            transition_result = await transition_agent.transition_to(
                session=session,
                case=case,
                target_phase=next_phase,
                transition_method="examiner_determined",
                user=user
            )
            
            state["phase_transition_result"] = transition_result
            
            # Update session phase
            if transition_result.get("is_successful"):
                from_phase = transition_result["from_phase"]
                to_phase = transition_result["to_phase"]
                session.current_phase = to_phase
                
                # Generate natural transition message for examiner
                # Get next phase configuration for context
                state_machine = PhaseStateMachine(case=case, session=session)
                next_phase_config = state_machine.get_phase_config(to_phase)
                next_phase_prompts = next_phase_config.get("examiner_prompts", []) if next_phase_config else []
                
                # Create transition message that feels natural
                if next_phase_prompts:
                    transition_message = f"\n\nLet's move on to the {to_phase} phase. {next_phase_prompts[0] if next_phase_prompts else 'How would you like to proceed?'}"
                else:
                    transition_message = f"\n\nLet's move on to the {to_phase} phase. How would you like to proceed?"
                
                # Update examiner response to include transition message
                current_response = state.get("examiner_response", "")
                state["examiner_response"] = current_response + transition_message
                
                # Update turn log phase
                if state.get("turn_log"):
                    state["turn_log"]["phase"] = to_phase
                    # Update the turn log in the dialogue history
                    turn_log_dict = state["turn_log"]
                    if session.dialogue_history:
                        # Update the last turn log (which was just added)
                        for i in range(len(session.dialogue_history) - 1, -1, -1):
                            if session.dialogue_history[i].get("turn_number") == turn_log_dict.get("turn_number"):
                                session.dialogue_history[i]["phase"] = to_phase
                                break
                
                # Update session in database with new phase
                db = get_database()
                update_data = {
                    "current_phase": to_phase,
                    "dialogue_history": session.dialogue_history,
                    "updated_at": datetime.utcnow()
                }
                
                # Update phase history
                if not session.phase_history:
                    session.phase_history = []
                from app.models.medical_prep.session import PhaseTransition
                phase_transition = PhaseTransition(
                    from_phase=from_phase,
                    to_phase=to_phase,
                    transition_method="examiner_determined",
                    timestamp=datetime.utcnow(),
                    turn_number=session.turn_count
                )
                session.phase_history.append(phase_transition.to_dict())
                update_data["phase_history"] = session.phase_history
                
                await db.sessions.update_one(
                    {"_id": ObjectId(session.id)},
                    {"$set": update_data}
                )
                
                # Update signals
                if state.get("signals"):
                    state["signals"]["phase_transition"] = {
                        "from_phase": from_phase,
                        "to_phase": to_phase,
                        "method": "examiner_determined"
                    }
            
            return state
            
        except Exception as e:
            logger.error(f"Error in phase readiness check node: {e}", exc_info=True)
            return state
    
    def route_after_examiner(state: DialogueState) -> Literal["phase_readiness_check", "end"]:
        """Route after examiner generates response"""
        # Check if phase readiness evaluation indicates transition needed
        readiness_result = state.get("phase_readiness_result")
        if readiness_result and readiness_result.get("is_ready"):
            return "phase_readiness_check"
        return "end"
    
    # Add nodes
    workflow.add_node("intent_detector", intent_detector_node)
    workflow.add_node("information_handler", information_handler_node)
    workflow.add_node("transition_handler", transition_handler_node)
    workflow.add_node("examiner_generator", examiner_generator_node)
    workflow.add_node("phase_readiness_check", phase_readiness_check_node)
    
    # Set entry point
    workflow.set_entry_point("intent_detector")
    
    # Add conditional edges
    workflow.add_conditional_edges(
        "intent_detector",
        route_by_intent,
        {
            "information_request": "information_handler",
            "phase_transition": "transition_handler",
            "regular_response": "examiner_generator"
        }
    )
    
    # Add edges
    workflow.add_edge("information_handler", "examiner_generator")
    workflow.add_edge("transition_handler", "examiner_generator")
    
    # After examiner generates response, check phase readiness
    workflow.add_conditional_edges(
        "examiner_generator",
        route_after_examiner,
        {
            "phase_readiness_check": "phase_readiness_check",
            "end": END
        }
    )
    
    # Phase readiness check ends
    workflow.add_edge("phase_readiness_check", END)
    
    return workflow.compile()


def _get_phase_config(case: Case, phase_name: str) -> Optional[Dict[str, Any]]:
    """Get phase configuration from case"""
    if not case.phases:
        return None
    
    for phase in case.phases:
        if phase.get("name") == phase_name:
            return phase
    
    return None

