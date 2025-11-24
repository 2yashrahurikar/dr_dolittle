"""
Medical Scenario Management Routes
"""
import logging
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from app.api.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.medical_prep.scenario_schemas import (
    ScenarioCreate,
    ScenarioUpdate,
    ScenarioResponse,
    ScenarioListResponse,
)
from app.services.medical_prep.scenario_service import ScenarioService
from app.services.medical_prep.test_service import TestService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/medical-prep/scenarios", tags=["Medical Scenarios"])


@router.post("", response_model=ScenarioResponse, status_code=status.HTTP_201_CREATED)
async def create_scenario(
    scenario_data: ScenarioCreate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a new medical scenario
    
    Args:
        scenario_data: Scenario creation data
        current_user: Current authenticated user
        
    Returns:
        Created scenario
    """
    logger.info(f"Creating scenario: {scenario_data.title} by user {current_user.id}")
    
    try:
        scenario = await ScenarioService.create_scenario(scenario_data, current_user)
        
        # If scenario is part of a test, add it to test's scenarios list
        if scenario_data.test_id:
            try:
                await TestService.add_scenario_to_test(
                    scenario_data.test_id,
                    scenario.id,
                    current_user
                )
            except Exception as e:
                logger.warning(f"Failed to add scenario to test: {e}")
                # Continue anyway, scenario is created
        
        # Normalize expected_answer before creating response
        normalized_expected_answer = _normalize_expected_answer(scenario.expected_answer)
        
        return ScenarioResponse(
            id=scenario.id,
            test_id=scenario.test_id,
            title=scenario.title,
            description=scenario.description,
            patient_info=scenario.patient_info,
            clinical_data=scenario.clinical_data,
            question=scenario.question,
            expected_answer=normalized_expected_answer,
            grading_criteria=scenario.grading_criteria,
            time_limit=scenario.time_limit,
            difficulty_score=scenario.difficulty_score,
            created_by=scenario.created_by,
            created_at=scenario.created_at,
            updated_at=scenario.updated_at,
            metadata=scenario.metadata,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating scenario: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create scenario: {str(e)}"
        )


@router.get("", response_model=ScenarioListResponse)
async def list_scenarios(
    test_id: Optional[str] = Query(None, description="Filter by test ID"),
    created_by: Optional[str] = Query(None, description="Filter by creator"),
    difficulty_score_min: Optional[float] = Query(None, ge=1.0, le=10.0, description="Minimum difficulty score"),
    difficulty_score_max: Optional[float] = Query(None, ge=1.0, le=10.0, description="Maximum difficulty score"),
    search: Optional[str] = Query(None, description="Search in title, description, and question"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of results"),
    skip: int = Query(0, ge=0, description="Number of results to skip"),
    current_user: Optional[User] = Depends(get_current_active_user)
):
    """
    List medical scenarios with filters
    
    Args:
        test_id: Filter by test ID
        created_by: Filter by creator
        difficulty_score_min: Minimum difficulty score
        difficulty_score_max: Maximum difficulty score
        search: Search in title, description, and question
        limit: Maximum number of results
        skip: Number of results to skip
        current_user: Current authenticated user
        
    Returns:
        List of scenarios with pagination
    """
    logger.info(f"Listing scenarios: test_id={test_id}, limit={limit}, skip={skip}")
    
    try:
        scenarios, total = await ScenarioService.list_scenarios(
            user=current_user,
            test_id=test_id,
            created_by=created_by,
            difficulty_score_min=difficulty_score_min,
            difficulty_score_max=difficulty_score_max,
            search=search,
            limit=limit,
            skip=skip,
        )
        
        # Convert to response models
        scenario_responses = []
        for scenario in scenarios:
            # Normalize expected_answer before creating response
            normalized_expected_answer = _normalize_expected_answer(scenario.expected_answer)
            
            scenario_responses.append(
                ScenarioResponse(
                    id=scenario.id,
                    test_id=scenario.test_id,
                    title=scenario.title,
                    description=scenario.description,
                    patient_info=scenario.patient_info,
                    clinical_data=scenario.clinical_data,
                    question=scenario.question,
                    expected_answer=normalized_expected_answer,
                    grading_criteria=scenario.grading_criteria,
                    time_limit=scenario.time_limit,
                    difficulty_score=scenario.difficulty_score,
                    created_by=scenario.created_by,
                    created_at=scenario.created_at,
                    updated_at=scenario.updated_at,
                    metadata=scenario.metadata,
                )
            )
        
        return ScenarioListResponse(
            scenarios=scenario_responses,
            total=total,
            limit=limit,
            skip=skip,
            has_more=(skip + limit) < total,
        )
    except Exception as e:
        logger.error(f"Error listing scenarios: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list scenarios: {str(e)}"
        )


def _normalize_expected_answer(expected_answer: dict) -> dict:
    """
    Normalize expected_answer to match schema expectations.
    Converts follow_up from list of strings to list of dicts if needed.
    """
    if not expected_answer:
        return expected_answer
    
    normalized = expected_answer.copy()
    
    # Normalize follow_up: convert strings to dicts
    if "follow_up" in normalized and isinstance(normalized["follow_up"], list):
        normalized_follow_up = []
        for item in normalized["follow_up"]:
            if isinstance(item, str):
                # Convert string to dict
                normalized_follow_up.append({"action": item, "timing": ""})
            elif isinstance(item, dict):
                # Already a dict, keep as is
                normalized_follow_up.append(item)
            else:
                # Skip invalid items
                logger.warning(f"Skipping invalid follow_up item: {item}")
        normalized["follow_up"] = normalized_follow_up
    
    return normalized


@router.get("/{scenario_id}", response_model=ScenarioResponse)
async def get_scenario(
    scenario_id: str,
    current_user: Optional[User] = Depends(get_current_active_user)
):
    """
    Get scenario by ID
    
    Args:
        scenario_id: Scenario ID
        current_user: Current authenticated user
        
    Returns:
        Scenario details
    """
    logger.info(f"Getting scenario: {scenario_id}")
    
    scenario = await ScenarioService.get_scenario(scenario_id, current_user)
    if not scenario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scenario not found"
        )
    
    # Normalize expected_answer before creating response
    normalized_expected_answer = _normalize_expected_answer(scenario.expected_answer)
    
    return ScenarioResponse(
        id=scenario.id,
        test_id=scenario.test_id,
        title=scenario.title,
        description=scenario.description,
        patient_info=scenario.patient_info,
        clinical_data=scenario.clinical_data,
        question=scenario.question,
        expected_answer=normalized_expected_answer,
        grading_criteria=scenario.grading_criteria,
        time_limit=scenario.time_limit,
        difficulty_score=scenario.difficulty_score,
        created_by=scenario.created_by,
        created_at=scenario.created_at,
        updated_at=scenario.updated_at,
        metadata=scenario.metadata,
    )


@router.put("/{scenario_id}", response_model=ScenarioResponse)
async def update_scenario(
    scenario_id: str,
    scenario_data: ScenarioUpdate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Update scenario
    
    Args:
        scenario_id: Scenario ID
        scenario_data: Scenario update data
        current_user: Current authenticated user
        
    Returns:
        Updated scenario
    """
    logger.info(f"Updating scenario: {scenario_id} by user {current_user.id}")
    
    try:
        scenario = await ScenarioService.update_scenario(scenario_id, scenario_data, current_user)
        
        # Normalize expected_answer before creating response
        normalized_expected_answer = _normalize_expected_answer(scenario.expected_answer)
        
        return ScenarioResponse(
            id=scenario.id,
            test_id=scenario.test_id,
            title=scenario.title,
            description=scenario.description,
            patient_info=scenario.patient_info,
            clinical_data=scenario.clinical_data,
            question=scenario.question,
            expected_answer=normalized_expected_answer,
            grading_criteria=scenario.grading_criteria,
            time_limit=scenario.time_limit,
            difficulty_score=scenario.difficulty_score,
            created_by=scenario.created_by,
            created_at=scenario.created_at,
            updated_at=scenario.updated_at,
            metadata=scenario.metadata,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating scenario: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update scenario: {str(e)}"
        )


@router.delete("/{scenario_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_scenario(
    scenario_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete scenario
    
    Args:
        scenario_id: Scenario ID
        current_user: Current authenticated user
    """
    logger.info(f"Deleting scenario: {scenario_id} by user {current_user.id}")
    
    try:
        # Get scenario first to check if it's part of a test
        scenario = await ScenarioService.get_scenario(scenario_id, current_user)
        if scenario and scenario.test_id:
            # Remove scenario from test first
            try:
                await TestService.remove_scenario_from_test(
                    scenario.test_id,
                    scenario_id,
                    current_user
                )
            except Exception as e:
                logger.warning(f"Failed to remove scenario from test: {e}")
                # Continue with deletion anyway
        
        deleted = await ScenarioService.delete_scenario(scenario_id, current_user)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Scenario not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting scenario: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete scenario: {str(e)}"
        )

