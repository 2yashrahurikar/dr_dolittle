"""
User Service: CRUD operations for user management (Admin only)
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId
from fastapi import HTTPException, status
from app.core.database import get_database
from app.models.user import User
from app.models.role import RoleName
from app.schemas.user_schemas import UserResponse


class UserService:
    """Service for user management operations"""
    
    @staticmethod
    async def list_users(
        limit: int = 20,
        skip: int = 0,
        search: Optional[str] = None,
        role: Optional[RoleName] = None,
        is_active: Optional[bool] = None,
    ) -> tuple[List[User], int]:
        """
        List users with filters
        
        Args:
            limit: Maximum number of results
            skip: Number of results to skip
            search: Search in email and full_name
            role: Filter by role
            is_active: Filter by active status
            
        Returns:
            Tuple of (list of users, total count)
        """
        db = get_database()
        
        # Build query
        query: Dict[str, Any] = {}
        
        # Role filter
        if role:
            query["role"] = role.value
        
        # Active status filter
        if is_active is not None:
            query["is_active"] = is_active
        
        # Search filter
        if search:
            query["$or"] = [
                {"email": {"$regex": search, "$options": "i"}},
                {"full_name": {"$regex": search, "$options": "i"}},
            ]
        
        # Get total count
        total = await db.users.count_documents(query)
        
        # Get users
        cursor = db.users.find(query).sort("created_at", -1).skip(skip).limit(limit)
        user_docs = await cursor.to_list(length=limit)
        
        users = [User.from_dict(doc) for doc in user_docs]
        
        return users, total
    
    @staticmethod
    async def get_user(user_id: str) -> Optional[User]:
        """
        Get user by ID
        
        Args:
            user_id: User ID
            
        Returns:
            User instance or None if not found
        """
        db = get_database()
        
        try:
            user_doc = await db.users.find_one({"_id": ObjectId(user_id)})
            if not user_doc:
                return None
            
            return User.from_dict(user_doc)
        except Exception:
            return None
    
    @staticmethod
    async def update_user(
        user_id: str,
        full_name: Optional[str] = None,
        role: Optional[RoleName] = None,
        is_active: Optional[bool] = None,
        email_verified: Optional[bool] = None,
    ) -> Optional[User]:
        """
        Update user information
        
        Args:
            user_id: User ID
            full_name: New full name
            role: New role
            is_active: New active status
            email_verified: New email verified status
            
        Returns:
            Updated User instance or None if not found
        """
        db = get_database()
        
        try:
            # Get user
            user_doc = await db.users.find_one({"_id": ObjectId(user_id)})
            if not user_doc:
                return None
            
            # Build update dict
            update_dict: Dict[str, Any] = {"updated_at": datetime.utcnow()}
            
            if full_name is not None:
                update_dict["full_name"] = full_name
            if role is not None:
                update_dict["role"] = role.value if isinstance(role, RoleName) else role
            if is_active is not None:
                update_dict["is_active"] = is_active
            if email_verified is not None:
                update_dict["email_verified"] = email_verified
            
            # Update user
            await db.users.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": update_dict}
            )
            
            # Get updated user
            updated_doc = await db.users.find_one({"_id": ObjectId(user_id)})
            if not updated_doc:
                return None
            
            return User.from_dict(updated_doc)
        except Exception:
            return None
    
    @staticmethod
    async def delete_user(user_id: str) -> bool:
        """
        Delete user (soft delete - set is_active to False)
        
        Args:
            user_id: User ID
            
        Returns:
            True if deleted, False if not found
        """
        db = get_database()
        
        try:
            result = await db.users.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": {"is_active": False, "updated_at": datetime.utcnow()}}
            )
            
            return result.modified_count > 0
        except Exception:
            return False

