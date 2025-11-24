"""
Evaluation Workflow: LangGraph workflow for evaluation orchestration

This workflow orchestrates the evaluation process using LangGraph:
1. Run heuristic checks
2. Run LLM evaluation (parallel with heuristic)
3. Check safety gates (after heuristic)
4. Calculate overall score (after LLM)
5. Generate feedback (after score calculation)
6. Create and save score report

Usage:
    workflow = create_evaluation_workflow()
    result = await workflow.ainvoke(initial_state)
"""
import logging
from datetime import datetime
from typing import TypedDict, List, Dict, Any, Optional
from langgraph.graph import StateGraph, END
from app.agents.evaluation import (
    HeuristicEvaluatorAgent,
    LLMJudgeAgent,
    SafetyGateAgent,
    FeedbackGeneratorAgent,
)
from app.models.medical_prep.case import Case
from app.models.medical_prep.session import Session
from app.models.medical_prep.score_report import ScoreReport, Feedback
from app.models.user import User
from app.services.medical_prep.scoring_service import ScoringService
from app.core.database import get_database
from app.core.config import settings
from bson import ObjectId

logger = logging.getLogger(__name__)


class EvaluationState(TypedDict):
    """State for evaluation workflow"""
    # Input
    case: Case
    session: Session
    user: User
    
    # Intermediate state
    heuristic_hits: List[Dict[str, Any]]
    llm_result: Dict[str, Any]
    safety_gates: Any  # SafetyGateStatus
    overall_score: float
    feedback: Feedback
    
    # Output
    score_report: ScoreReport


def create_evaluation_workflow():
    """Create LangGraph workflow for evaluation"""
    
    workflow = StateGraph(EvaluationState)
    
    # Create agents and services
    heuristic_agent = HeuristicEvaluatorAgent()
    llm_agent = LLMJudgeAgent()
    safety_agent = SafetyGateAgent()
    feedback_agent = FeedbackGeneratorAgent()
    scoring_service = ScoringService()
    
    # Create node functions
    async def heuristic_evaluator_node(state: EvaluationState) -> EvaluationState:
        """Run heuristic checks"""
        try:
            case = state["case"]
            session = state["session"]
            
            logger.info(f"Running heuristic checks for session {session.id}")
            heuristic_hits = await heuristic_agent.evaluate(
                case=case,
                session=session
            )
            
            state["heuristic_hits"] = heuristic_hits
            return state
            
        except Exception as e:
            logger.error(f"Error in heuristic evaluator node: {e}", exc_info=True)
            state["heuristic_hits"] = []
            return state
    
    async def llm_evaluator_node(state: EvaluationState) -> EvaluationState:
        """Run LLM evaluation"""
        try:
            case = state["case"]
            session = state["session"]
            
            logger.info(f"Running LLM evaluation for session {session.id}")
            llm_result = await llm_agent.evaluate(
                case=case,
                session=session
            )
            
            state["llm_result"] = llm_result
            return state
            
        except Exception as e:
            logger.error(f"Error in LLM evaluator node: {e}", exc_info=True)
            state["llm_result"] = {
                "overall_score": 0.0,
                "by_domain": {},
                "feedback": {
                    "strengths": [],
                    "gaps": [],
                    "action_items": [],
                    "critical_errors": []
                }
            }
            return state
    
    async def safety_gate_checker_node(state: EvaluationState) -> EvaluationState:
        """Check safety gates"""
        try:
            case = state["case"]
            session = state["session"]
            heuristic_hits = state.get("heuristic_hits", [])
            
            logger.info(f"Checking safety gates for session {session.id}")
            safety_gates = await safety_agent.check_safety_gates(
                case=case,
                session=session,
                heuristic_hits=heuristic_hits
            )
            
            state["safety_gates"] = safety_gates
            return state
            
        except Exception as e:
            logger.error(f"Error in safety gate checker node: {e}", exc_info=True)
            from app.models.medical_prep.score_report import SafetyGateStatus
            state["safety_gates"] = SafetyGateStatus(passed=True, failed=[], details={})
            return state
    
    async def score_calculator_node(state: EvaluationState) -> EvaluationState:
        """Calculate overall score"""
        try:
            case = state["case"]
            llm_result = state.get("llm_result", {})
            by_domain = llm_result.get("by_domain", {})
            
            logger.info(f"Calculating overall score for session {state['session'].id}")
            overall_score = scoring_service.calculate_overall_score(
                by_domain=by_domain,
                rubric=case.rubric
            )
            
            state["overall_score"] = overall_score
            return state
            
        except Exception as e:
            logger.error(f"Error in score calculator node: {e}", exc_info=True)
            state["overall_score"] = 0.0
            return state
    
    async def feedback_generator_node(state: EvaluationState) -> EvaluationState:
        """Generate feedback and create score report"""
        try:
            case = state["case"]
            session = state["session"]
            user = state["user"]
            llm_result = state.get("llm_result", {})
            overall_score = state.get("overall_score", 0.0)
            by_domain = llm_result.get("by_domain", {})
            safety_gates = state.get("safety_gates")
            heuristic_hits = state.get("heuristic_hits", [])
            
            logger.info(f"Generating feedback for session {session.id}")
            
            # Generate feedback
            feedback = feedback_agent.generate_feedback(
                llm_result=llm_result,
                case=case
            )
            
            # Enhance feedback with score-based insights
            feedback = feedback_agent.enhance_feedback(
                feedback=feedback,
                domain_scores=by_domain,
                overall_score=overall_score
            )
            
            state["feedback"] = feedback
            
            # Create score report
            score_report = ScoreReport(
                session_id=session.id,
                case_id=case.id,
                user_id=user.id,
                overall_score=overall_score,
                by_domain=by_domain,
                hard_safety_gates=safety_gates,
                heuristic_hits=heuristic_hits,
                feedback=feedback,
                evaluated_at=datetime.utcnow(),
                grading_model_version=settings.LLM_MODEL
            )
            
            # Save score report to database
            logger.info(f"Saving score report for session {session.id}")
            db = get_database()
            report_dict = score_report.to_dict()
            result = await db.score_reports.insert_one(report_dict)
            score_report.id = str(result.inserted_id)
            
            state["score_report"] = score_report
            return state
            
        except Exception as e:
            logger.error(f"Error in feedback generator node: {e}", exc_info=True)
            # Create minimal score report on error
            from app.models.medical_prep.score_report import SafetyGateStatus
            score_report = ScoreReport(
                session_id=state["session"].id,
                case_id=state["case"].id,
                user_id=state["user"].id,
                overall_score=0.0,
                by_domain={},
                hard_safety_gates=SafetyGateStatus(passed=True, failed=[], details={}),
                heuristic_hits=[],
                feedback=Feedback(
                    strengths=[],
                    gaps=[],
                    action_items=[],
                    critical_errors=[],
                    pearls=[],
                    pitfalls=[]
                ),
                evaluated_at=datetime.utcnow(),
                grading_model_version=settings.LLM_MODEL
            )
            state["score_report"] = score_report
            return state
    
    # Add nodes
    workflow.add_node("heuristic_evaluator", heuristic_evaluator_node)
    workflow.add_node("llm_evaluator", llm_evaluator_node)
    workflow.add_node("safety_gate_checker", safety_gate_checker_node)
    workflow.add_node("score_calculator", score_calculator_node)
    workflow.add_node("feedback_generator", feedback_generator_node)
    
    # Set entry point
    workflow.set_entry_point("heuristic_evaluator")
    
    # Sequential flow:
    # 1. Run heuristic checks
    # 2. Check safety gates (depends on heuristic hits)
    # 3. Run LLM evaluation (can be parallel with safety gates, but sequential for simplicity)
    # 4. Calculate overall score (depends on LLM result)
    # 5. Generate feedback and save report (depends on score and safety gates)
    workflow.add_edge("heuristic_evaluator", "safety_gate_checker")
    workflow.add_edge("safety_gate_checker", "llm_evaluator")
    workflow.add_edge("llm_evaluator", "score_calculator")
    workflow.add_edge("score_calculator", "feedback_generator")
    workflow.add_edge("feedback_generator", END)
    
    return workflow.compile()

