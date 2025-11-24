"""
Oral Boards Case Management Routes

These routes handle CRUD operations for oral boards cases.
Cases represent complete oral boards simulations with phases, rubric, and golden responses.
"""
import logging
import uuid
from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from app.api.dependencies import get_current_active_user
from app.models.user import User
from app.models.medical_prep.case import Specialty, DifficultyLevel
from app.schemas.medical_prep.case_schemas import (
    CaseCreate,
    CaseUpdate,
    CaseResponse,
    CaseListResponse,
    CaseGenerationRequest,
    ScenarioGenerationRequest,
    ScenarioGenerationResponse,
)
from app.services.medical_prep.case_service import CaseService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/medical-prep/cases", tags=["Oral Boards Cases"])


@router.post("", response_model=CaseResponse, status_code=status.HTTP_201_CREATED)
async def create_case(
    case_data: CaseCreate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a new oral boards case.
    
    This endpoint creates a complete case with all phases, rubric, and golden responses.
    Only educators and admins can create cases.
    
    Args:
        case_data: Case creation data (includes phases, rubric, golden_responses)
        current_user: Current authenticated user
        
    Returns:
        Created case
    """
    logger.info(f"Creating case: {case_data.title} by user {current_user.id}")
    
    try:
        case = await CaseService.create_case(case_data, current_user)
        
        # Convert to response schema
        from app.schemas.medical_prep.case_schemas import (
            CaseBackgroundResponse,
            RubricResponse,
            GoldenResponsesResponse,
        )
        
        return CaseResponse(
            id=case.id,
            title=case.title,
            vignette_one_liner=case.vignette_one_liner,
            tags=case.tags,
            specialty=case.specialty,
            difficulty=case.difficulty,
            background=CaseBackgroundResponse(**case.background.to_dict()),
            phases=case.phases,
            complication_branches=case.complication_branches,
            rubric=RubricResponse(**case.rubric.to_dict()),
            golden_responses=GoldenResponsesResponse(**case.golden_responses.to_dict()),
            created_by=case.created_by,
            created_at=case.created_at,
            updated_at=case.updated_at,
            is_active=case.is_active,
            is_published=case.is_published,
            metadata=case.metadata,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating case: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create case: {str(e)}"
        )


@router.get("", response_model=CaseListResponse)
async def list_cases(
    specialty: Optional[Specialty] = Query(None, description="Filter by specialty"),
    difficulty: Optional[DifficultyLevel] = Query(None, description="Filter by difficulty"),
    tags: Optional[List[str]] = Query(None, description="Filter by tags"),
    search: Optional[str] = Query(None, description="Search in title and vignette"),
    is_published: Optional[bool] = Query(None, description="Filter by published status"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of results"),
    skip: int = Query(0, ge=0, description="Number of results to skip"),
    current_user: Optional[User] = Depends(get_current_active_user)
):
    """
    List oral boards cases with filters.
    
    This endpoint lists cases with optional filters for specialty, difficulty,
    tags, and search. Regular users only see published cases.
    
    Args:
        specialty: Filter by specialty
        difficulty: Filter by difficulty
        tags: Filter by tags
        search: Search in title and vignette_one_liner
        is_published: Filter by published status
        limit: Maximum number of results
        skip: Number of results to skip
        current_user: Current authenticated user (optional)
        
    Returns:
        List of cases with pagination
    """
    try:
        cases, total = await CaseService.list_cases(
            user=current_user,
            specialty=specialty,
            difficulty=difficulty,
            tags=tags,
            is_published=is_published,
            search=search,
            limit=limit,
            skip=skip,
        )
        
        # Convert to response schemas
        from app.schemas.medical_prep.case_schemas import (
            CaseBackgroundResponse,
            RubricResponse,
            GoldenResponsesResponse,
        )
        
        case_responses = []
        for case in cases:
            case_responses.append(
                CaseResponse(
                    id=case.id,
                    title=case.title,
                    vignette_one_liner=case.vignette_one_liner,
                    tags=case.tags,
                    specialty=case.specialty,
                    difficulty=case.difficulty,
                    background=CaseBackgroundResponse(**case.background.to_dict()),
                    phases=case.phases,
                    complication_branches=case.complication_branches,
                    rubric=RubricResponse(**case.rubric.to_dict()),
                    golden_responses=GoldenResponsesResponse(**case.golden_responses.to_dict()),
                    created_by=case.created_by,
                    created_at=case.created_at,
                    updated_at=case.updated_at,
                    is_active=case.is_active,
                    is_published=case.is_published,
                    metadata=case.metadata,
                )
            )
        
        return CaseListResponse(
            cases=case_responses,
            total=total,
            limit=limit,
            skip=skip,
            has_more=(skip + limit) < total,
        )
    except Exception as e:
        logger.error(f"Error listing cases: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list cases: {str(e)}"
        )


@router.get("/{case_id}", response_model=CaseResponse)
async def get_case(
    case_id: str,
    current_user: Optional[User] = Depends(get_current_active_user)
):
    """
    Get case by ID.
    
    This endpoint retrieves a case by its ID. If the case is not published,
    only the owner or admin can access it.
    
    Args:
        case_id: Case ID
        current_user: Current authenticated user (optional)
        
    Returns:
        Case details
    """
    try:
        case = await CaseService.get_case(case_id, current_user)
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found"
            )
        
        # Convert to response schema
        from app.schemas.medical_prep.case_schemas import (
            CaseBackgroundResponse,
            RubricResponse,
            GoldenResponsesResponse,
        )
        
        return CaseResponse(
            id=case.id,
            title=case.title,
            vignette_one_liner=case.vignette_one_liner,
            tags=case.tags,
            specialty=case.specialty,
            difficulty=case.difficulty,
            background=CaseBackgroundResponse(**case.background.to_dict()),
            phases=case.phases,
            complication_branches=case.complication_branches,
            rubric=RubricResponse(**case.rubric.to_dict()),
            golden_responses=GoldenResponsesResponse(**case.golden_responses.to_dict()),
            created_by=case.created_by,
            created_at=case.created_at,
            updated_at=case.updated_at,
            is_active=case.is_active,
            is_published=case.is_published,
            metadata=case.metadata,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting case: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get case: {str(e)}"
        )


@router.put("/{case_id}", response_model=CaseResponse)
async def update_case(
    case_id: str,
    case_data: CaseUpdate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Update case.
    
    This endpoint updates a case. Only the owner or admin can update a case.
    
    Args:
        case_id: Case ID
        case_data: Case update data
        current_user: Current authenticated user
        
    Returns:
        Updated case
    """
    logger.info(f"Updating case {case_id} by user {current_user.id}")
    
    try:
        case = await CaseService.update_case(case_id, case_data, current_user)
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found"
            )
        
        # Convert to response schema
        from app.schemas.medical_prep.case_schemas import (
            CaseBackgroundResponse,
            RubricResponse,
            GoldenResponsesResponse,
        )
        
        return CaseResponse(
            id=case.id,
            title=case.title,
            vignette_one_liner=case.vignette_one_liner,
            tags=case.tags,
            specialty=case.specialty,
            difficulty=case.difficulty,
            background=CaseBackgroundResponse(**case.background.to_dict()),
            phases=case.phases,
            complication_branches=case.complication_branches,
            rubric=RubricResponse(**case.rubric.to_dict()),
            golden_responses=GoldenResponsesResponse(**case.golden_responses.to_dict()),
            created_by=case.created_by,
            created_at=case.created_at,
            updated_at=case.updated_at,
            is_active=case.is_active,
            is_published=case.is_published,
            metadata=case.metadata,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating case: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update case: {str(e)}"
        )


@router.delete("/{case_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_case(
    case_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete case (soft delete).
    
    This endpoint soft-deletes a case by setting is_active=False.
    Only the owner or admin can delete a case.
    
    Args:
        case_id: Case ID
        current_user: Current authenticated user
    """
    logger.info(f"Deleting case {case_id} by user {current_user.id}")
    
    try:
        await CaseService.delete_case(case_id, current_user)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting case: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete case: {str(e)}"
        )


@router.post("/{case_id}/publish", response_model=CaseResponse)
async def publish_case(
    case_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Publish case (make it visible to all users).
    
    This endpoint publishes a case, making it visible to all users.
    Only the owner or admin can publish a case.
    
    Args:
        case_id: Case ID
        current_user: Current authenticated user
        
    Returns:
        Updated case
    """
    logger.info(f"Publishing case {case_id} by user {current_user.id}")
    
    try:
        case = await CaseService.publish_case(case_id, current_user)
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found"
            )
        
        # Convert to response schema
        from app.schemas.medical_prep.case_schemas import (
            CaseBackgroundResponse,
            RubricResponse,
            GoldenResponsesResponse,
        )
        
        return CaseResponse(
            id=case.id,
            title=case.title,
            vignette_one_liner=case.vignette_one_liner,
            tags=case.tags,
            specialty=case.specialty,
            difficulty=case.difficulty,
            background=CaseBackgroundResponse(**case.background.to_dict()),
            phases=case.phases,
            complication_branches=case.complication_branches,
            rubric=RubricResponse(**case.rubric.to_dict()),
            golden_responses=GoldenResponsesResponse(**case.golden_responses.to_dict()),
            created_by=case.created_by,
            created_at=case.created_at,
            updated_at=case.updated_at,
            is_active=case.is_active,
            is_published=case.is_published,
            metadata=case.metadata,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error publishing case: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to publish case: {str(e)}"
        )


@router.post("/{case_id}/unpublish", response_model=CaseResponse)
async def unpublish_case(
    case_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Unpublish case (make it visible only to owner/admin).
    
    This endpoint unpublishes a case, making it visible only to the owner and admin.
    Only the owner or admin can unpublish a case.
    
    Args:
        case_id: Case ID
        current_user: Current authenticated user
        
    Returns:
        Updated case
    """
    logger.info(f"Unpublishing case {case_id} by user {current_user.id}")
    
    try:
        case = await CaseService.unpublish_case(case_id, current_user)
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found"
            )
        
        # Convert to response schema
        from app.schemas.medical_prep.case_schemas import (
            CaseBackgroundResponse,
            RubricResponse,
            GoldenResponsesResponse,
        )
        
        return CaseResponse(
            id=case.id,
            title=case.title,
            vignette_one_liner=case.vignette_one_liner,
            tags=case.tags,
            specialty=case.specialty,
            difficulty=case.difficulty,
            background=CaseBackgroundResponse(**case.background.to_dict()),
            phases=case.phases,
            complication_branches=case.complication_branches,
            rubric=RubricResponse(**case.rubric.to_dict()),
            golden_responses=GoldenResponsesResponse(**case.golden_responses.to_dict()),
            created_by=case.created_by,
            created_at=case.created_at,
            updated_at=case.updated_at,
            is_active=case.is_active,
            is_published=case.is_published,
            metadata=case.metadata,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error unpublishing case: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to unpublish case: {str(e)}"
        )


@router.post("/generate", response_model=CaseListResponse, status_code=status.HTTP_201_CREATED)
async def generate_case_from_scenario(
    request: CaseGenerationRequest,
    current_user: User = Depends(get_current_active_user)
):
    """
    Generate a case from scenario using LLM (Admin only).
    
    This endpoint generates a complete medical case from a simple scenario description.
    The LLM generates all phases, disclosures, rubric, and golden responses.
    Returns list of all cases after generation.
    
    Args:
        request: Case generation request with scenario, specialty, and difficulty
        current_user: Current authenticated user (must be admin)
        
    Returns:
        List of all cases (including the newly generated one)
    """
    # Check if user is admin
    if current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can generate cases"
        )
    
    logger.info(f"Generating case from scenario: {request.scenario} by admin {current_user.id}")
    
    try:
        # Generate case using LLM
        from app.services.medical_prep.llm_case_generator_service import LLMCaseGeneratorService
        generator_service = LLMCaseGeneratorService()
        
        generated_case = await generator_service.generate_case_from_scenario(
            scenario=request.scenario,
            specialty=request.specialty.value if request.specialty else None,
            difficulty=request.difficulty.value if request.difficulty else None,
            user_id=str(current_user.id)
        )
        
        # Save case to database
        case = await CaseService.create_case_from_model(generated_case, current_user)
        
        logger.info(f"Generated case: {case.title} (ID: {case.id})")
        
        # Return list of all cases
        cases, total = await CaseService.list_cases(
            user=current_user,
            specialty=None,
            difficulty=None,
            tags=None,
            is_published=None,  # Admin can see all cases
            search=None,
            limit=100,  # Get all cases
            skip=0,
        )
        
        # Convert to response schemas
        from app.schemas.medical_prep.case_schemas import (
            CaseBackgroundResponse,
            RubricResponse,
            GoldenResponsesResponse,
        )
        
        case_responses = []
        for c in cases:
            case_responses.append(
                CaseResponse(
                    id=c.id,
                    title=c.title,
                    vignette_one_liner=c.vignette_one_liner,
                    tags=c.tags,
                    specialty=c.specialty,
                    difficulty=c.difficulty,
                    background=CaseBackgroundResponse(**c.background.to_dict()),
                    phases=c.phases,
                    complication_branches=c.complication_branches,
                    rubric=RubricResponse(**c.rubric.to_dict()),
                    golden_responses=GoldenResponsesResponse(**c.golden_responses.to_dict()),
                    created_by=c.created_by,
                    created_at=c.created_at,
                    updated_at=c.updated_at,
                    is_active=c.is_active,
                    is_published=c.is_published,
                    metadata=c.metadata,
                )
            )
        
        return CaseListResponse(
            cases=case_responses,
            total=total,
            limit=100,
            skip=0,
            has_more=False,
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating case: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate case: {str(e)}"
        )


@router.post("/generate-preview", response_model=CaseResponse, status_code=status.HTTP_200_OK)
async def generate_case_preview(
    request: CaseGenerationRequest,
    current_user: User = Depends(get_current_active_user)
):
    """
    Generate a case preview from scenario using LLM (without saving to database).
    
    This endpoint generates a complete medical case from a simple scenario description
    but does NOT save it to the database. It returns the generated case for preview/editing.
    The user can then edit and submit it using the regular create endpoint.
    
    Args:
        request: Case generation request with scenario, specialty, and difficulty
        current_user: Current authenticated user (must be admin or educator)
        
    Returns:
        Generated case (not saved to database)
    """
    # Check if user has permission (educator or admin)
    if current_user.role.value not in ["educator", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only educators and admins can generate cases"
        )
    
    logger.info(f"Generating case preview from scenario: {request.scenario} by user {current_user.id}")
    
    try:
        # Generate case using LLM (without saving)
        from app.services.medical_prep.llm_case_generator_service import LLMCaseGeneratorService
        generator_service = LLMCaseGeneratorService()
        
        generated_case = await generator_service.generate_case_from_scenario(
            scenario=request.scenario,
            specialty=request.specialty.value if request.specialty else None,
            difficulty=request.difficulty.value if request.difficulty else None,
            user_id=str(current_user.id)
        )
        
        # Convert to response schema (without saving to database)
        from app.schemas.medical_prep.case_schemas import (
            CaseBackgroundResponse,
            RubricResponse,
            GoldenResponsesResponse,
        )
        
        # Create a temporary ID for preview (won't be saved)
        preview_id = str(uuid.uuid4())
        
        return CaseResponse(
            id=preview_id,  # Temporary ID
            title=generated_case.title,
            vignette_one_liner=generated_case.vignette_one_liner,
            tags=generated_case.tags,
            specialty=generated_case.specialty,
            difficulty=generated_case.difficulty,
            background=CaseBackgroundResponse(**generated_case.background.to_dict()),
            phases=generated_case.phases,
            complication_branches=generated_case.complication_branches,
            rubric=RubricResponse(**generated_case.rubric.to_dict()),
            golden_responses=GoldenResponsesResponse(**generated_case.golden_responses.to_dict()),
            created_by=str(current_user.id),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            is_active=True,
            is_published=False,  # Preview cases are not published
            metadata={"is_preview": True},  # Mark as preview
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating case preview: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate case preview: {str(e)}"
        )


@router.post("/generate-scenario", response_model=ScenarioGenerationResponse, status_code=status.HTTP_200_OK)
async def generate_scenario(
    request: ScenarioGenerationRequest,
    current_user: User = Depends(get_current_active_user)
):
    """
    Generate a medical case scenario using LLM.
    
    This endpoint generates a realistic medical case scenario that can be used
    as a starting point for case creation. The scenario is a brief one-liner
    description suitable for oral boards simulation.
    
    Args:
        request: Scenario generation request with optional specialty and difficulty
        current_user: Current authenticated user (must be admin or educator)
        
    Returns:
        Generated scenario string
    """
    # Check if user has permission (educator or admin)
    if current_user.role.value not in ["educator", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only educators and admins can generate scenarios"
        )
    
    logger.info(f"Generating scenario by user {current_user.id} (specialty={request.specialty}, difficulty={request.difficulty})")
    
    try:
        # Generate scenario using LLM
        from app.services.medical_prep.llm_case_generator_service import LLMCaseGeneratorService
        generator_service = LLMCaseGeneratorService()
        
        generated_scenario = await generator_service.generate_scenario(
            specialty=request.specialty.value if request.specialty else None,
            difficulty=request.difficulty.value if request.difficulty else None
        )
        
        return ScenarioGenerationResponse(scenario=generated_scenario)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating scenario: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate scenario: {str(e)}"
        )

