"""
Role model and permission definitions
"""
from enum import Enum
from typing import List, Dict


class RoleName(str, Enum):
    """User roles in the system"""
    USER = "user"
    EDUCATOR = "educator"
    ADMIN = "admin"


# Permission definitions by role
ROLE_PERMISSIONS: Dict[RoleName, List[str]] = {
    RoleName.USER: [
        "tests:read",
        "responses:submit",
        "responses:read_own",
        "results:read_own",
        "rankings:view",
        "analytics:view_own",
    ],
    RoleName.EDUCATOR: [
        # Inherit all USER permissions
        "tests:read",
        "tests:create",
        "tests:update",  # own only, checked in service
        "tests:delete",  # own drafts only
        "scenarios:create",
        "scenarios:read",
        "scenarios:update",
        "scenarios:delete",
        "responses:submit",
        "responses:read_own",
        "results:read_own",
        "rankings:view",
        "analytics:view_own",
    ],
    RoleName.ADMIN: [
        # All permissions (wildcard handled in has_permission)
        "*",
    ],
}


def get_permissions_for_role(role: RoleName) -> List[str]:
    """Get permissions for a given role"""
    return ROLE_PERMISSIONS.get(role, [])

