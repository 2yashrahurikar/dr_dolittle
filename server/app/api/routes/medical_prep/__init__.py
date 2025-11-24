"""
Medical Prep API Routes
"""
from app.api.routes.medical_prep.tests import router as tests_router
from app.api.routes.medical_prep.scenarios import router as scenarios_router
from app.api.routes.medical_prep.cases import router as cases_router
from app.api.routes.medical_prep.sessions import router as sessions_router
from app.api.routes.medical_prep.dialogue import router as dialogue_router
from app.api.routes.medical_prep.disclosure import router as disclosure_router
from app.api.routes.medical_prep.evaluation import router as evaluation_router

__all__ = ["tests_router", "scenarios_router", "cases_router", "sessions_router", "dialogue_router", "disclosure_router", "evaluation_router"]

