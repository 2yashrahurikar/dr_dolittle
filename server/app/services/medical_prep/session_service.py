"""
Session Service: Session management for oral boards simulation

This service handles all session-related operations including:
- Starting a new session for a case
- Getting session details
- Tracking session state (phase, turn count)
- Enforcing turn limits (warning at 15, hard stop at 18)
- Updating session state
- Auto-triggering evaluation on completion
"""
import asyncio
import logging
from typing import Optional
from datetime import datetime
from bson import ObjectId
from fastapi import HTTPException, status
from app.core.database import get_database
from app.models.medical_prep.session import Session, SessionStatus, EvaluationStatus
from app.models.medical_prep.case import Case
from app.models.medical_prep.turn_log import TurnLog
from app.services.medical_prep.case_service import CaseService
from app.services.medical_prep.examiner_service import ExaminerService
from app.models.user import User

logger = logging.getLogger(__name__)


class SessionService:
    """Service for oral boards session operations"""
    
    # Turn limit constants
    MAX_TURNS = 18  # Hard stop at 18 turns
    WARNING_TURNS = 15  # Warning at 15 turns
    
    @staticmethod
    async def start_session(case_id: str, user: User) -> Session:
        """
        Start a new session for a case.
        
        This method creates a new session for a candidate to attempt a case.
        It initializes the session with the first phase (Case Intro) and sets
        up the initial state.
        
        Args:
            case_id: Case ID to start
            user: Current user starting the session
            
        Returns:
            Created Session instance
            
        Raises:
            HTTPException: If case not found or session creation fails
        """
        db = get_database()
        
        # Get case to ensure it exists and is published
        case = await CaseService.get_case(case_id, user)
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found"
            )
        
        # Check if case is published (or user is owner/admin)
        if not case.is_published:
            if case.created_by != str(user.id) and user.role.value != "admin":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Case is not published. Only the owner or admin can start unpublished cases."
                )
        
        # Mark any existing active sessions for this case as abandoned
        # This ensures each test attempt is a fresh session
        existing_sessions = await db.sessions.find({
            "user_id": str(user.id),
            "case_id": case_id,
            "status": SessionStatus.IN_PROGRESS.value
        }).to_list(length=None)
        
        if existing_sessions:
            # Mark all existing active sessions as abandoned
            session_ids = [ObjectId(session["_id"]) for session in existing_sessions]
            await db.sessions.update_many(
                {"_id": {"$in": session_ids}},
                {
                    "$set": {
                        "status": SessionStatus.ABANDONED.value,
                        "completed_at": datetime.utcnow(),
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            logger.info(f"Marked {len(existing_sessions)} existing active session(s) as abandoned for user {user.id} and case {case_id}")
        
        # Get first phase name (Case Intro)
        first_phase = "Case Intro"
        if case.phases and len(case.phases) > 0:
            first_phase = case.phases[0].get("name", "Case Intro")
        
        # Generate initial examiner prompt
        examiner_service = ExaminerService()
        initial_prompt = await examiner_service.generate_initial_prompt(
            case=case,
            current_phase=first_phase
        )
        
        # Create initial turn log (turn_number = 0, doesn't count toward turn limit)
        initial_turn_log = TurnLog(
            turn_number=0,  # Special turn number for initial prompt (not counted)
            phase=first_phase,
            examiner_message=initial_prompt,
            candidate_message="",  # No candidate message yet
            timestamp=datetime.utcnow(),
            emitted_signals={"initial_prompt": True},
            heuristic_hits=[]
        )
        
        # Create session object with initial examiner prompt
        session = Session(
            user_id=str(user.id),
            case_id=case_id,
            current_phase=first_phase,
            turn_count=0,  # No candidate turns yet
            max_turns=SessionService.MAX_TURNS,
            dialogue_history=[initial_turn_log.to_dict()],  # Include initial prompt
            disclosed_information={},
            phase_history=[],
            started_at=datetime.utcnow(),
            status=SessionStatus.IN_PROGRESS,
            evaluation_status=EvaluationStatus.PENDING,
        )
        
        # Save to database
        session_dict = session.to_dict()
        result = await db.sessions.insert_one(session_dict)
        
        # Set session ID
        session.id = str(result.inserted_id)
        
        # Create indexes if they don't exist
        await db.sessions.create_indexes(Session.get_indexes())
        
        return session
    
    @staticmethod
    async def get_session(session_id: str, user: User) -> Optional[Session]:
        """
        Get session by ID.
        
        This method retrieves a session by its ID. Only the session owner
        or admin can access a session.
        
        Args:
            session_id: Session ID
            user: Current user
            
        Returns:
            Session instance or None if not found
            
        Raises:
            HTTPException: If permission denied
        """
        db = get_database()
        
        try:
            session_doc = await db.sessions.find_one({"_id": ObjectId(session_id)})
            if not session_doc:
                return None
            
            # Check permission (owner or admin)
            if session_doc.get("user_id") != str(user.id) and user.role.value != "admin":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You do not have permission to access this session"
                )
            
            return Session.from_dict(session_doc)
        except HTTPException:
            raise
        except Exception:
            return None
    
    @staticmethod
    async def update_turn_count(session_id: str, turn_count: int, user: User) -> Optional[Session]:
        """
        Update turn count for a session.
        
        This method updates the turn count and enforces turn limits:
        - Warning at 15 turns
        - Hard stop at 18 turns
        
        Args:
            session_id: Session ID
            turn_count: New turn count
            user: Current user
            
        Returns:
            Updated Session instance
            
        Raises:
            HTTPException: If session not found, permission denied, or turn limit exceeded
        """
        db = get_database()
        
        # Get existing session
        session = await SessionService.get_session(session_id, user)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Check if session is still in progress
        if session.status != SessionStatus.IN_PROGRESS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Session is {session.status.value}. Cannot update turn count."
            )
        
        # Enforce turn limits
        if turn_count >= SessionService.MAX_TURNS:
            # Hard stop at 18 turns
            await db.sessions.update_one(
                {"_id": ObjectId(session_id)},
                {
                    "$set": {
                        "turn_count": SessionService.MAX_TURNS,
                        "status": SessionStatus.TURN_LIMIT_REACHED.value,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            session.turn_count = SessionService.MAX_TURNS
            session.status = SessionStatus.TURN_LIMIT_REACHED
            return session
        
        # Update turn count
        await db.sessions.update_one(
            {"_id": ObjectId(session_id)},
            {
                "$set": {
                    "turn_count": turn_count,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        session.turn_count = turn_count
        return session
    
    @staticmethod
    async def update_phase(
        session_id: str,
        new_phase: str,
        transition_method: str,
        user: User
    ) -> Optional[Session]:
        """
        Update current phase for a session.
        
        This method updates the current phase and records the phase transition
        in the phase history.
        
        Args:
            session_id: Session ID
            new_phase: New phase name
            transition_method: How transition occurred ("explicit", "nlp_detected", "time_limit", "examiner_determined")
            user: Current user
            
        Returns:
            Updated Session instance
            
        Raises:
            HTTPException: If session not found or permission denied
        """
        db = get_database()
        
        # Get existing session
        session = await SessionService.get_session(session_id, user)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Check if session is still in progress
        if session.status != SessionStatus.IN_PROGRESS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Session is {session.status.value}. Cannot update phase."
            )
        
        # Record phase transition
        from app.models.medical_prep.session import PhaseTransition
        
        phase_transition = PhaseTransition(
            from_phase=session.current_phase,
            to_phase=new_phase,
            transition_method=transition_method,
            timestamp=datetime.utcnow(),
            turn_number=session.turn_count
        )
        
        # Update session
        session.phase_history.append(phase_transition.to_dict())
        
        await db.sessions.update_one(
            {"_id": ObjectId(session_id)},
            {
                "$set": {
                    "current_phase": new_phase,
                    "phase_history": session.phase_history,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        session.current_phase = new_phase
        return session
    
    @staticmethod
    async def complete_session(session_id: str, user: User) -> Optional[Session]:
        """
        Complete a session.
        
        This method marks a session as completed and records the completion time.
        
        Args:
            session_id: Session ID
            user: Current user
            
        Returns:
            Updated Session instance
            
        Raises:
            HTTPException: If session not found or permission denied
        """
        db = get_database()
        
        # Get existing session
        session = await SessionService.get_session(session_id, user)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Calculate time spent
        if session.started_at:
            time_spent = int((datetime.utcnow() - session.started_at).total_seconds())
        else:
            time_spent = 0
        
        # Update session
        await db.sessions.update_one(
            {"_id": ObjectId(session_id)},
            {
                "$set": {
                    "status": SessionStatus.COMPLETED.value,
                    "completed_at": datetime.utcnow(),
                    "time_spent": time_spent,
                    "evaluation_status": EvaluationStatus.PENDING.value,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        session.status = SessionStatus.COMPLETED
        session.completed_at = datetime.utcnow()
        session.time_spent = time_spent
        session.evaluation_status = EvaluationStatus.PENDING
        
        # Auto-trigger evaluation in background (don't wait)
        asyncio.create_task(SessionService._auto_evaluate_session(session_id, user))
        
        return session
    
    @staticmethod
    async def _auto_evaluate_session(session_id: str, user: User):
        """
        Auto-evaluate session in background.
        
        This method is called automatically when a session is completed.
        It runs evaluation asynchronously and updates the session status.
        
        Args:
            session_id: Session ID to evaluate
            user: User who completed the session
        """
        db = get_database()
        
        try:
            logger.info(f"Auto-evaluating session {session_id}")
            
            # Update evaluation status to EVALUATING
            await db.sessions.update_one(
                {"_id": ObjectId(session_id)},
                {
                    "$set": {
                        "evaluation_status": EvaluationStatus.EVALUATING.value,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            # Get session and case
            session = await SessionService.get_session(session_id, user)
            if not session:
                logger.error(f"Session {session_id} not found for auto-evaluation")
                await db.sessions.update_one(
                    {"_id": ObjectId(session_id)},
                    {
                        "$set": {
                            "evaluation_status": EvaluationStatus.FAILED.value,
                            "updated_at": datetime.utcnow()
                        }
                    }
                )
                return
            
            case = await CaseService.get_case(session.case_id, user)
            if not case:
                logger.error(f"Case {session.case_id} not found for auto-evaluation")
                await db.sessions.update_one(
                    {"_id": ObjectId(session_id)},
                    {
                        "$set": {
                            "evaluation_status": EvaluationStatus.FAILED.value,
                            "updated_at": datetime.utcnow()
                        }
                    }
                )
                return
            
            # Run evaluation
            from app.adapters.evaluation_service_adapter import EvaluationServiceAdapter
            evaluation_service = EvaluationServiceAdapter()
            score_report = await evaluation_service.evaluate_session(
                case=case,
                session=session,
                user=user
            )
            
            # Update session with score report
            await db.sessions.update_one(
                {"_id": ObjectId(session_id)},
                {
                    "$set": {
                        "evaluation_status": EvaluationStatus.COMPLETED.value,
                        "score_report_id": score_report.id,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            logger.info(f"Auto-evaluation completed for session {session_id}, score report: {score_report.id}")
            
        except Exception as e:
            logger.error(f"Error in auto-evaluation for session {session_id}: {e}", exc_info=True)
            # Update status to FAILED
            try:
                await db.sessions.update_one(
                    {"_id": ObjectId(session_id)},
                    {
                        "$set": {
                            "evaluation_status": EvaluationStatus.FAILED.value,
                            "updated_at": datetime.utcnow()
                        }
                    }
                )
            except Exception as update_error:
                logger.error(f"Failed to update evaluation status to FAILED: {update_error}", exc_info=True)
    
    @staticmethod
    def get_turn_warning(turn_count: int) -> Optional[str]:
        """
        Get turn warning message if applicable.
        
        This method returns a warning message if the turn count is at or above
        the warning threshold (15 turns).
        
        Args:
            turn_count: Current turn count
            
        Returns:
            Warning message or None if no warning needed
        """
        if turn_count >= SessionService.MAX_TURNS:
            return f"You have reached the maximum of {SessionService.MAX_TURNS} turns. The session will end."
        elif turn_count >= SessionService.WARNING_TURNS:
            remaining = SessionService.MAX_TURNS - turn_count
            return f"Warning: You have {remaining} turn(s) remaining. Maximum is {SessionService.MAX_TURNS} turns."
        return None

