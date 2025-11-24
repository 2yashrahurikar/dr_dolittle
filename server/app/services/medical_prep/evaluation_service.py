"""
Evaluation Service: Orchestrate evaluation process

This service orchestrates the complete evaluation process:
1. Heuristic evaluation (pattern matching)
2. LLM evaluation (LLM judge)
3. Safety gate checks
4. Score calculation
5. Score report creation

Usage:
    evaluation_service = EvaluationService()
    score_report = await evaluation_service.evaluate_session(
        case=case,
        session=session,
        user=user
    )
"""
import logging
from typing import Dict, Any
from app.models.medical_prep.case import Case
from app.models.medical_prep.session import Session
from app.models.medical_prep.score_report import ScoreReport, Feedback
from app.models.user import User
from app.services.medical_prep.heuristic_evaluation_service import HeuristicEvaluationService
from app.services.medical_prep.llm_evaluation_service import LLMEvaluationService
from app.services.medical_prep.safety_gate_service import SafetyGateService
from app.services.medical_prep.scoring_service import ScoringService
from app.core.database import get_database
from app.core.config import settings
from bson import ObjectId
from datetime import datetime

logger = logging.getLogger(__name__)


class EvaluationService:
    """Service for orchestrating evaluation"""
    
    def __init__(self):
        """Initialize evaluation service."""
        self.heuristic_service = HeuristicEvaluationService()
        self.llm_service = LLMEvaluationService()
        self.safety_service = SafetyGateService()
        self.scoring_service = ScoringService()
    
    async def evaluate_session(
        self,
        case: Case,
        session: Session,
        user: User
    ) -> ScoreReport:
        """
        Evaluate a completed session.
        
        This method orchestrates the complete evaluation process:
        1. Run heuristic checks
        2. Run LLM evaluation
        3. Check safety gates
        4. Calculate overall score
        5. Create and save score report
        
        Args:
            case: Case that was completed
            session: Session to evaluate
            user: User who completed the session
            
        Returns:
            ScoreReport with evaluation results
        """
        db = get_database()
        
        # Step 1: Run heuristic checks
        logger.info(f"Running heuristic checks for session {session.id}")
        heuristic_hits = await self.heuristic_service.evaluate(
            case=case,
            session=session
        )
        
        # Step 2: Run LLM evaluation
        logger.info(f"Running LLM evaluation for session {session.id}")
        llm_result = await self.llm_service.evaluate(
            case=case,
            session=session
        )
        
        # Step 3: Check safety gates
        logger.info(f"Checking safety gates for session {session.id}")
        safety_gates = await self.safety_service.check_safety_gates(
            case=case,
            session=session,
            heuristic_hits=heuristic_hits
        )
        
        # Step 4: Calculate overall score
        logger.info(f"Calculating overall score for session {session.id}")
        overall_score = self.scoring_service.calculate_overall_score(
            by_domain=llm_result["by_domain"],
            rubric=case.rubric
        )
        
        # Step 5: Prepare feedback
        feedback = Feedback(
            strengths=llm_result["feedback"].get("strengths", []),
            gaps=llm_result["feedback"].get("gaps", []),
            action_items=llm_result["feedback"].get("action_items", []),
            critical_errors=llm_result["feedback"].get("critical_errors", []),
            pearls=case.golden_responses.pearls if case.golden_responses else [],
            pitfalls=case.golden_responses.pitfalls if case.golden_responses else []
        )
        
        # Step 6: Create score report
        score_report = ScoreReport(
            session_id=session.id,
            case_id=case.id,
            user_id=user.id,
            overall_score=overall_score,
            by_domain=llm_result["by_domain"],
            hard_safety_gates=safety_gates,
            heuristic_hits=heuristic_hits,
            feedback=feedback,
            evaluated_at=datetime.utcnow(),
            grading_model_version=settings.LLM_MODEL
        )
        
        # Step 7: Save score report to database
        logger.info(f"Saving score report for session {session.id}")
        report_dict = score_report.to_dict()
        result = await db.score_reports.insert_one(report_dict)
        score_report.id = str(result.inserted_id)
        
        return score_report

