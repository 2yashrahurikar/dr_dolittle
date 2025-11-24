"""
User Management Routes - Admin only
"""
import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from app.api.dependencies import get_current_active_user
from app.models.user import User
from app.models.role import RoleName
from app.schemas.user_schemas import UserResponse
from app.services.user_service import UserService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/admin/users", tags=["User Management"])


@router.get("", response_model=dict)
async def list_users(
    search: Optional[str] = Query(None, description="Search in email and full name"),
    role: Optional[RoleName] = Query(None, description="Filter by role"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    limit: int = Query(50, ge=1, le=100, description="Maximum number of results"),
    skip: int = Query(0, ge=0, description="Number of results to skip"),
    current_user: User = Depends(get_current_active_user)
):
    """
    List all users (Admin only)
    
    Args:
        search: Search in email and full name
        role: Filter by role
        is_active: Filter by active status
        limit: Maximum number of results
        skip: Number of results to skip
        current_user: Current authenticated user
        
    Returns:
        List of users with pagination
    """
    logger.info(f"Listing users: search={search}, role={role}, limit={limit}, skip={skip}")
    
    # Check if user is admin
    if current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can view all users"
        )
    
    try:
        users, total = await UserService.list_users(
            limit=limit,
            skip=skip,
            search=search,
            role=role,
            is_active=is_active,
        )
        
        # Convert to response models
        user_responses = []
        for user in users:
            user_responses.append(
                UserResponse(
                    id=user.id,
                    email=user.email,
                    full_name=user.full_name,
                    role=user.role,
                    is_active=user.is_active,
                    email_verified=user.email_verified,
                    created_at=user.created_at,
                    updated_at=user.updated_at,
                )
            )
        
        return {
            "users": user_responses,
            "total": total,
            "limit": limit,
            "skip": skip,
            "has_more": (skip + limit) < total,
        }
    except Exception as e:
        logger.error(f"Error listing users: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list users: {str(e)}"
        )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get user by ID (Admin only)
    
    Args:
        user_id: User ID
        current_user: Current authenticated user
        
    Returns:
        User details
    """
    logger.info(f"Getting user: {user_id}")
    
    # Check if user is admin
    if current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can view user details"
        )
    
    user = await UserService.get_user(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
        email_verified=user.email_verified,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    full_name: Optional[str] = None,
    role: Optional[RoleName] = None,
    is_active: Optional[bool] = None,
    email_verified: Optional[bool] = None,
    current_user: User = Depends(get_current_active_user)
):
    """
    Update user (Admin only)
    
    Args:
        user_id: User ID
        full_name: New full name
        role: New role
        is_active: New active status
        email_verified: New email verified status
        current_user: Current authenticated user
        
    Returns:
        Updated user
    """
    logger.info(f"Updating user: {user_id}")
    
    # Check if user is admin
    if current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can update users"
        )
    
    try:
        user = await UserService.update_user(
            user_id=user_id,
            full_name=full_name,
            role=role,
            is_active=is_active,
            email_verified=email_verified,
        )
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return UserResponse(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            role=user.role,
            is_active=user.is_active,
            email_verified=user.email_verified,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating user: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update user: {str(e)}"
        )


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete user (Admin only) - Soft delete
    
    Args:
        user_id: User ID
        current_user: Current authenticated user
    """
    logger.info(f"Deleting user: {user_id}")
    
    # Check if user is admin
    if current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can delete users"
        )
    
    try:
        deleted = await UserService.delete_user(user_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting user: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete user: {str(e)}"
        )

