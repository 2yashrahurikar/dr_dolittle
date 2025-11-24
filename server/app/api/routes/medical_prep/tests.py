"""
Medical Test Management Routes
"""
import logging
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from app.api.dependencies import get_current_active_user
from app.models.user import User
from app.models.medical_prep.medical_test import TestCategory, DifficultyLevel
from app.schemas.medical_prep.test_schemas import (
    TestCreate,
    TestUpdate,
    TestResponse,
    TestListResponse,
)
from app.services.medical_prep.test_service import TestService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/medical-prep/tests", tags=["Medical Tests"])


@router.post("", response_model=TestResponse, status_code=status.HTTP_201_CREATED)
async def create_test(
    test_data: TestCreate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a new medical test
    
    Args:
        test_data: Test creation data
        current_user: Current authenticated user
        
    Returns:
        Created test
    """
    logger.info(f"Creating test: {test_data.title} by user {current_user.id}")
    
    try:
        test = await TestService.create_test(test_data, current_user)
        
        # Get scenario count
        scenario_count = len(test.scenarios)
        
        return TestResponse(
            id=test.id,
            title=test.title,
            description=test.description,
            category=test.category,
            difficulty=test.difficulty,
            time_limit=test.time_limit,
            passing_score=test.passing_score,
            max_attempts=test.max_attempts,
            scenarios=test.scenarios,
            prerequisites=test.prerequisites,
            tags=test.tags,
            created_by=test.created_by,
            created_at=test.created_at,
            updated_at=test.updated_at,
            is_active=test.is_active,
            is_published=test.is_published,
            scenarios_count=scenario_count,
            metadata=test.metadata,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating test: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create test: {str(e)}"
        )


@router.get("", response_model=TestListResponse)
async def list_tests(
    category: Optional[TestCategory] = Query(None, description="Filter by category"),
    difficulty: Optional[DifficultyLevel] = Query(None, description="Filter by difficulty"),
    tags: Optional[List[str]] = Query(None, description="Filter by tags"),
    search: Optional[str] = Query(None, description="Search in title and description"),
    is_published: Optional[bool] = Query(None, description="Filter by published status"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of results"),
    skip: int = Query(0, ge=0, description="Number of results to skip"),
    current_user: Optional[User] = Depends(get_current_active_user)
):
    """
    List medical tests with filters
    
    Args:
        category: Filter by category
        difficulty: Filter by difficulty
        tags: Filter by tags
        search: Search in title and description
        is_published: Filter by published status
        limit: Maximum number of results
        skip: Number of results to skip
        current_user: Current authenticated user
        
    Returns:
        List of tests with pagination
    """
    logger.info(f"Listing tests: category={category}, difficulty={difficulty}, limit={limit}, skip={skip}")
    
    try:
        tests, total = await TestService.list_tests(
            user=current_user,
            category=category,
            difficulty=difficulty,
            tags=tags,
            is_published=is_published,
            search=search,
            limit=limit,
            skip=skip,
        )
        
        # Convert to response models
        test_responses = []
        for test in tests:
            scenario_count = len(test.scenarios)
            test_responses.append(
                TestResponse(
                    id=test.id,
                    title=test.title,
                    description=test.description,
                    category=test.category,
                    difficulty=test.difficulty,
                    time_limit=test.time_limit,
                    passing_score=test.passing_score,
                    max_attempts=test.max_attempts,
                    scenarios=test.scenarios,
                    prerequisites=test.prerequisites,
                    tags=test.tags,
                    created_by=test.created_by,
                    created_at=test.created_at,
                    updated_at=test.updated_at,
                    is_active=test.is_active,
                    is_published=test.is_published,
                    scenarios_count=scenario_count,
                    metadata=test.metadata,
                )
            )
        
        return TestListResponse(
            tests=test_responses,
            total=total,
            limit=limit,
            skip=skip,
            has_more=(skip + limit) < total,
        )
    except Exception as e:
        logger.error(f"Error listing tests: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list tests: {str(e)}"
        )


@router.get("/{test_id}", response_model=TestResponse)
async def get_test(
    test_id: str,
    current_user: Optional[User] = Depends(get_current_active_user)
):
    """
    Get test by ID
    
    Args:
        test_id: Test ID
        current_user: Current authenticated user
        
    Returns:
        Test details
    """
    logger.info(f"Getting test: {test_id}")
    
    test = await TestService.get_test(test_id, current_user)
    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )
    
    scenario_count = len(test.scenarios)
    
    return TestResponse(
        id=test.id,
        title=test.title,
        description=test.description,
        category=test.category,
        difficulty=test.difficulty,
        time_limit=test.time_limit,
        passing_score=test.passing_score,
        max_attempts=test.max_attempts,
        scenarios=test.scenarios,
        prerequisites=test.prerequisites,
        tags=test.tags,
        created_by=test.created_by,
        created_at=test.created_at,
        updated_at=test.updated_at,
        is_active=test.is_active,
        is_published=test.is_published,
        scenarios_count=scenario_count,
        metadata=test.metadata,
    )


@router.put("/{test_id}", response_model=TestResponse)
async def update_test(
    test_id: str,
    test_data: TestUpdate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Update test
    
    Args:
        test_id: Test ID
        test_data: Test update data
        current_user: Current authenticated user
        
    Returns:
        Updated test
    """
    logger.info(f"Updating test: {test_id} by user {current_user.id}")
    
    try:
        test = await TestService.update_test(test_id, test_data, current_user)
        
        scenario_count = len(test.scenarios)
        
        return TestResponse(
            id=test.id,
            title=test.title,
            description=test.description,
            category=test.category,
            difficulty=test.difficulty,
            time_limit=test.time_limit,
            passing_score=test.passing_score,
            max_attempts=test.max_attempts,
            scenarios=test.scenarios,
            prerequisites=test.prerequisites,
            tags=test.tags,
            created_by=test.created_by,
            created_at=test.created_at,
            updated_at=test.updated_at,
            is_active=test.is_active,
            is_published=test.is_published,
            scenarios_count=scenario_count,
            metadata=test.metadata,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating test: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update test: {str(e)}"
        )


@router.delete("/{test_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_test(
    test_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete test
    
    Args:
        test_id: Test ID
        current_user: Current authenticated user
    """
    logger.info(f"Deleting test: {test_id} by user {current_user.id}")
    
    try:
        deleted = await TestService.delete_test(test_id, current_user)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Test not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting test: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete test: {str(e)}"
        )


@router.post("/{test_id}/publish", response_model=TestResponse)
async def publish_test(
    test_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Publish test (make it available to all users)
    
    Args:
        test_id: Test ID
        current_user: Current authenticated user
        
    Returns:
        Updated test
    """
    logger.info(f"Publishing test: {test_id} by user {current_user.id}")
    
    try:
        test = await TestService.publish_test(test_id, current_user)
        
        scenario_count = len(test.scenarios)
        
        return TestResponse(
            id=test.id,
            title=test.title,
            description=test.description,
            category=test.category,
            difficulty=test.difficulty,
            time_limit=test.time_limit,
            passing_score=test.passing_score,
            max_attempts=test.max_attempts,
            scenarios=test.scenarios,
            prerequisites=test.prerequisites,
            tags=test.tags,
            created_by=test.created_by,
            created_at=test.created_at,
            updated_at=test.updated_at,
            is_active=test.is_active,
            is_published=test.is_published,
            scenarios_count=scenario_count,
            metadata=test.metadata,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error publishing test: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to publish test: {str(e)}"
        )


@router.post("/{test_id}/scenarios/{scenario_id}", response_model=TestResponse)
async def add_scenario_to_test(
    test_id: str,
    scenario_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Add scenario to test
    
    Args:
        test_id: Test ID
        scenario_id: Scenario ID
        current_user: Current authenticated user
        
    Returns:
        Updated test
    """
    logger.info(f"Adding scenario {scenario_id} to test {test_id} by user {current_user.id}")
    
    try:
        test = await TestService.add_scenario_to_test(test_id, scenario_id, current_user)
        
        scenario_count = len(test.scenarios)
        
        return TestResponse(
            id=test.id,
            title=test.title,
            description=test.description,
            category=test.category,
            difficulty=test.difficulty,
            time_limit=test.time_limit,
            passing_score=test.passing_score,
            max_attempts=test.max_attempts,
            scenarios=test.scenarios,
            prerequisites=test.prerequisites,
            tags=test.tags,
            created_by=test.created_by,
            created_at=test.created_at,
            updated_at=test.updated_at,
            is_active=test.is_active,
            is_published=test.is_published,
            scenarios_count=scenario_count,
            metadata=test.metadata,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding scenario to test: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add scenario to test: {str(e)}"
        )


@router.delete("/{test_id}/scenarios/{scenario_id}", response_model=TestResponse)
async def remove_scenario_from_test(
    test_id: str,
    scenario_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Remove scenario from test
    
    Args:
        test_id: Test ID
        scenario_id: Scenario ID
        current_user: Current authenticated user
        
    Returns:
        Updated test
    """
    logger.info(f"Removing scenario {scenario_id} from test {test_id} by user {current_user.id}")
    
    try:
        test = await TestService.remove_scenario_from_test(test_id, scenario_id, current_user)
        
        scenario_count = len(test.scenarios)
        
        return TestResponse(
            id=test.id,
            title=test.title,
            description=test.description,
            category=test.category,
            difficulty=test.difficulty,
            time_limit=test.time_limit,
            passing_score=test.passing_score,
            max_attempts=test.max_attempts,
            scenarios=test.scenarios,
            prerequisites=test.prerequisites,
            tags=test.tags,
            created_by=test.created_by,
            created_at=test.created_at,
            updated_at=test.updated_at,
            is_active=test.is_active,
            is_published=test.is_published,
            scenarios_count=scenario_count,
            metadata=test.metadata,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error removing scenario from test: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to remove scenario from test: {str(e)}"
        )

