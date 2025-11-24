"""
Evaluation Service Adapter: Routes to workflow or old service

This adapter maintains backward compatibility by routing to either:
- New LangGraph workflow (if feature flag enabled)
- Old EvaluationService (if feature flag disabled)

Usage:
    adapter = EvaluationServiceAdapter()
    score_report = await adapter.evaluate_session(
        case=case,
        session=session,
        user=user
    )
"""
import logging
from app.core.config import settings
from app.services.medical_prep.evaluation_service import EvaluationService
from app.models.medical_prep.case import Case
from app.models.medical_prep.session import Session
from app.models.medical_prep.score_report import ScoreReport
from app.models.user import User

logger = logging.getLogger(__name__)


class EvaluationServiceAdapter:
    """Adapter that routes to workflow or old service"""
    
    def __init__(self):
        """Initialize adapter"""
        self.old_service = EvaluationService()
        self.workflow = None
        
        # Only create workflow if feature flag is enabled
        if settings.USE_LANGGRAPH_WORKFLOWS:
            try:
                from app.workflows.evaluation_workflow import create_evaluation_workflow
                self.workflow = create_evaluation_workflow()
                logger.info("LangGraph evaluation workflow initialized")
            except Exception as e:
                logger.error(f"Error initializing LangGraph workflow: {e}", exc_info=True)
                logger.warning("Falling back to old EvaluationService")
                self.workflow = None
    
    async def evaluate_session(
        self,
        case: Case,
        session: Session,
        user: User
    ) -> ScoreReport:
        """
        Evaluate session using workflow or old service.
        
        Args:
            case: Case that was completed
            session: Session to evaluate
            user: User who completed the session
            
        Returns:
            ScoreReport with evaluation results
        """
        # Use new workflow if enabled and available
        if settings.USE_LANGGRAPH_WORKFLOWS and self.workflow:
            try:
                return await self._evaluate_with_workflow(
                    case, session, user
                )
            except Exception as e:
                logger.error(f"Error evaluating with workflow: {e}", exc_info=True)
                logger.warning("Falling back to old EvaluationService")
                # Fall back to old service on error
                return await self.old_service.evaluate_session(
                    case, session, user
                )
        else:
            # Use old service
            return await self.old_service.evaluate_session(
                case, session, user
            )
    
    async def _evaluate_with_workflow(
        self,
        case: Case,
        session: Session,
        user: User
    ) -> ScoreReport:
        """Evaluate using LangGraph workflow"""
        
        # Convert to workflow state
        initial_state = {
            "case": case,
            "session": session,
            "user": user,
            "heuristic_hits": [],
            "llm_result": {},
            "safety_gates": None,
            "overall_score": 0.0,
            "feedback": None,
            "score_report": None
        }
        
        # Execute workflow
        result = await self.workflow.ainvoke(initial_state)
        
        # Extract score report from result
        score_report = result.get("score_report")
        
        if not score_report:
            # Fallback: create minimal score report
            logger.warning("Workflow did not return score report, creating minimal report")
            from app.models.medical_prep.score_report import ScoreReport, Feedback, SafetyGateStatus
            score_report = ScoreReport(
                session_id=session.id,
                case_id=case.id,
                user_id=user.id,
                overall_score=result.get("overall_score", 0.0),
                by_domain=result.get("llm_result", {}).get("by_domain", {}),
                hard_safety_gates=result.get("safety_gates") or SafetyGateStatus(passed=True, failed=[], details={}),
                heuristic_hits=result.get("heuristic_hits", []),
                feedback=result.get("feedback") or Feedback(
                    strengths=[],
                    gaps=[],
                    action_items=[],
                    critical_errors=[],
                    pearls=[],
                    pitfalls=[]
                ),
                evaluated_at=result.get("evaluated_at"),
                grading_model_version=settings.LLM_MODEL
            )
        
        return score_report

