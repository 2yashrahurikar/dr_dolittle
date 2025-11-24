"""
User model with RBAC support
"""
from datetime import datetime
from typing import Optional, List
from bson import ObjectId
from pymongo import IndexModel
from app.models.role import RoleName, get_permissions_for_role


class User:
    """User model with RBAC capabilities"""
    
    def __init__(
        self,
        id: Optional[str] = None,
        email: str = "",
        password_hash: str = "",
        full_name: str = "",
        role: RoleName = RoleName.USER,
        is_active: bool = True,
        email_verified: bool = False,
        otp: Optional[str] = None,
        otp_expires_at: Optional[datetime] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        **kwargs
    ):
        self.id = str(id) if id else None
        self.email = email
        self.password_hash = password_hash
        self.full_name = full_name
        self.role = role if isinstance(role, RoleName) else RoleName(role)
        self.is_active = is_active
        self.email_verified = email_verified
        self.otp = otp
        self.otp_expires_at = otp_expires_at
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
    
    @classmethod
    def from_dict(cls, data: dict) -> "User":
        """Create User instance from dictionary"""
        if "_id" in data:
            data["id"] = str(data.pop("_id"))
        # Handle email_verified field (default to False if not present)
        if "email_verified" not in data:
            data["email_verified"] = False
        # OTP fields are optional, so they can be None
        return cls(**data)
    
    def to_dict(self) -> dict:
        """Convert User instance to dictionary"""
        user_dict = {
            "email": self.email,
            "password_hash": self.password_hash,
            "full_name": self.full_name,
            "role": self.role.value,
            "is_active": self.is_active,
            "email_verified": self.email_verified,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
        # Include OTP fields if they exist
        if self.otp is not None:
            user_dict["otp"] = self.otp
        if self.otp_expires_at is not None:
            user_dict["otp_expires_at"] = self.otp_expires_at
        # Only include _id if id exists (for inserts)
        if self.id:
            user_dict["_id"] = ObjectId(self.id)
        return user_dict
    
    @property
    def permissions(self) -> List[str]:
        """Get user's permissions based on role"""
        return get_permissions_for_role(self.role)
    
    def has_permission(self, permission: str) -> bool:
        """Check if user has specific permission"""
        user_perms = self.permissions
        # Admin has all permissions (wildcard)
        if "*" in user_perms:
            return True
        return permission in user_perms
    
    def can_access_resource(
        self,
        resource: str,
        action: str,
        resource_owner_id: Optional[str] = None
    ) -> bool:
        """
        Check if user can perform action on resource
        
        Args:
            resource: Resource name (e.g., 'tests')
            action: Action name (e.g., 'update')
            resource_owner_id: ID of resource owner (for ownership checks)
        """
        permission = f"{resource}:{action}"
        
        # Check basic permission
        if not self.has_permission(permission):
            return False
        
        # Ownership checks for update/delete
        if action in ["update", "delete"]:
            if resource_owner_id and resource_owner_id == self.id:
                return True  # Owner can update/delete
            if self.role == RoleName.ADMIN:
                return True  # Admin can update/delete any
            return False
        
        return True
    
    @staticmethod
    def get_indexes() -> List[IndexModel]:
        """Get MongoDB indexes for User collection"""
        return [
            IndexModel([("email", 1)], unique=True),
            IndexModel([("role", 1)]),
            IndexModel([("is_active", 1)]),
        ]

