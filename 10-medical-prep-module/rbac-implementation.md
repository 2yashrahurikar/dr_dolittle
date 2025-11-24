# Role-Based Access Control (RBAC) - Implementation Guide

**Version:** 1.0  
**Last Updated:** January 2025

---

## Table of Contents

1. [RBAC Overview](#rbac-overview)
2. [Role Definitions](#role-definitions)
3. [Permission System](#permission-system)
4. [Implementation Architecture](#implementation-architecture)
5. [Backend Implementation](#backend-implementation)
6. [Frontend Implementation](#frontend-implementation)
7. [API Endpoint Protection](#api-endpoint-protection)
8. [UI Component Protection](#ui-component-protection)
9. [Testing RBAC](#testing-rbac)

---

## RBAC Overview

### What is RBAC?

Role-Based Access Control (RBAC) is a security mechanism that restricts access to resources based on user roles. In this platform, we implement a hierarchical RBAC system where:

- **Users** are assigned **Roles**
- **Roles** have associated **Permissions**
- **Permissions** control access to **Resources** and **Actions**

### RBAC Principles

1. **Principle of Least Privilege**: Users get minimum permissions needed
2. **Separation of Duties**: Critical operations require multiple approvals
3. **Hierarchical Roles**: Higher roles inherit lower role permissions
4. **Audit Trail**: All access attempts are logged

---

## Role Definitions

### Role Hierarchy

```
Admin (Highest)
  ├── Educator
  │   └── User (Lowest)
```

### Role Details

#### 1. User (Base Role)
**Description**: Default role for all registered users (surgeons, medical students, residents)

**Capabilities**:
- Take medical tests
- View own test results and analytics
- View global rankings
- Update own profile
- Submit responses to scenarios

**Restrictions**:
- Cannot create or edit tests/scenarios
- Cannot view other users' results
- Cannot access admin functions

#### 2. Educator
**Description**: Medical educators who can create and manage content

**Capabilities**: All User capabilities, plus:
- Create medical tests
- Create medical scenarios
- Edit own tests/scenarios
- View analytics for own content
- Submit content for expert review
- Manage draft content

**Restrictions**:
- Cannot delete published content (unless own)
- Cannot modify other educators' content
- Cannot access user management
- Cannot access system settings

#### 3. Admin (System Administrator)
**Description**: Platform administrators with full system access

**Capabilities**: All Educator capabilities, plus:
- User management (view, edit, delete users)
- Role assignment and management
- System configuration
- Content moderation (edit/delete any content)
- Expert validation workflow management
- System analytics and reporting
- Access audit logs
- Manage all tests and scenarios

**Restrictions**:
- Should follow platform policies
- Critical operations require confirmation

---

## Permission System

### Permission Structure

```python
# Permission = Resource:Action
# Examples:
# - tests:create
# - tests:read
# - tests:update
# - tests:delete
# - users:manage
# - analytics:view_all
```

### Resource Categories

| Resource | Description | Actions |
|----------|-------------|---------|
| `tests` | Medical tests | `create`, `read`, `update`, `delete`, `publish` |
| `scenarios` | Medical scenarios | `create`, `read`, `update`, `delete` |
| `responses` | User responses | `read`, `read_own`, `submit` |
| `results` | Grading results | `read`, `read_own`, `view_all` |
| `rankings` | User rankings | `view`, `view_all` |
| `analytics` | Analytics data | `view_own`, `view_all` |
| `users` | User management | `view`, `manage`, `assign_roles` |
| `content` | Content moderation | `moderate`, `validate`, `approve` |
| `system` | System settings | `configure`, `view_logs` |

### Permission Matrix

| Permission | User | Educator | Admin |
|------------|------|----------|-------|
| `tests:read` | ✓ | ✓ | ✓ |
| `tests:create` | ✗ | ✓ | ✓ |
| `tests:update` | ✗ | ✓ (own) | ✓ (all) |
| `tests:delete` | ✗ | ✓ (own drafts) | ✓ (all) |
| `scenarios:create` | ✗ | ✓ | ✓ |
| `responses:submit` | ✓ | ✓ | ✓ |
| `responses:read_own` | ✓ | ✓ | ✓ |
| `results:read_own` | ✓ | ✓ | ✓ |
| `results:view_all` | ✗ | ✗ | ✓ |
| `rankings:view` | ✓ | ✓ | ✓ |
| `analytics:view_own` | ✓ | ✓ | ✓ |
| `analytics:view_all` | ✗ | ✗ | ✓ |
| `users:view` | ✗ | ✗ | ✓ |
| `users:manage` | ✗ | ✗ | ✓ |
| `users:assign_roles` | ✗ | ✗ | ✓ |
| `content:moderate` | ✗ | ✗ | ✓ |
| `system:configure` | ✗ | ✗ | ✓ |

---

## Implementation Architecture

### Backend RBAC Flow

```
Request → Authentication Middleware → RBAC Middleware → Permission Check → Route Handler
```

### Components

1. **Role Model**: Stores role definitions
2. **Permission Model**: Maps roles to permissions
3. **RBAC Middleware**: Checks permissions for routes
4. **Permission Decorators**: Easy-to-use route protection
5. **Permission Utilities**: Helper functions for permission checks

---

## Backend Implementation

### 1. Role Model

```python
# server/app/models/role.py
from beanie import Document
from enum import Enum
from typing import List

class RoleName(str, Enum):
    USER = "user"
    EDUCATOR = "educator"
    ADMIN = "admin"

class Role(Document):
    name: RoleName
    display_name: str
    description: str
    permissions: List[str]  # List of permission strings
    
    class Settings:
        name = "roles"

# Default role permissions
ROLE_PERMISSIONS = {
    RoleName.USER: [
        "tests:read",
        "responses:submit",
        "responses:read_own",
        "results:read_own",
        "rankings:view",
        "analytics:view_own"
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
        "analytics:view_own"
    ],
    RoleName.ADMIN: [
        # All permissions
        "*"  # Special wildcard for all permissions
    ]
}
```

### 2. User Model Update

```python
# server/app/models/user.py
from typing import Optional
from app.models.role import RoleName

class User(Document):
    email: str
    password_hash: str
    full_name: str
    role: RoleName = RoleName.USER
    is_active: bool = True
    created_at: datetime
    updated_at: datetime
    
    @property
    def permissions(self) -> List[str]:
        """Get user's permissions based on role"""
        from app.models.role import ROLE_PERMISSIONS
        return ROLE_PERMISSIONS.get(self.role, [])
    
    def has_permission(self, permission: str) -> bool:
        """Check if user has specific permission"""
        user_perms = self.permissions
        # Admin has all permissions
        if "*" in user_perms:
            return True
        return permission in user_perms
    
    def can_access_resource(self, resource: str, action: str, resource_owner_id: Optional[str] = None) -> bool:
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
            if resource_owner_id and resource_owner_id == str(self.id):
                return True  # Owner can update/delete
            if self.role == RoleName.ADMIN:
                return True  # Admin can update/delete any
            return False
        
        return True
```

### 3. Permission Utilities

```python
# server/app/utils/permissions.py
from typing import List, Optional
from app.models.user import User
from app.models.role import RoleName

def check_permission(user: User, permission: str) -> bool:
    """Check if user has permission"""
    return user.has_permission(permission)

def require_permission(permission: str):
    """Decorator factory for permission checks"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            # Get current user from kwargs or request context
            user = kwargs.get('current_user')
            if not user:
                raise HTTPException(status_code=401, detail="Not authenticated")
            
            if not user.has_permission(permission):
                raise HTTPException(
                    status_code=403,
                    detail=f"Permission denied. Required: {permission}"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator

def require_any_permission(permissions: List[str]):
    """Require at least one of the listed permissions"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            user = kwargs.get('current_user')
            if not user:
                raise HTTPException(status_code=401, detail="Not authenticated")
            
            has_any = any(user.has_permission(perm) for perm in permissions)
            if not has_any:
                raise HTTPException(
                    status_code=403,
                    detail=f"Permission denied. Required one of: {permissions}"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator

def require_all_permissions(permissions: List[str]):
    """Require all listed permissions"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            user = kwargs.get('current_user')
            if not user:
                raise HTTPException(status_code=401, detail="Not authenticated")
            
            has_all = all(user.has_permission(perm) for perm in permissions)
            if not has_all:
                raise HTTPException(
                    status_code=403,
                    detail=f"Permission denied. Required all: {permissions}"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator

def require_role(*roles: RoleName):
    """Require specific role(s)"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            user = kwargs.get('current_user')
            if not user:
                raise HTTPException(status_code=401, detail="Not authenticated")
            
            if user.role not in roles:
                raise HTTPException(
                    status_code=403,
                    detail=f"Access denied. Required role(s): {[r.value for r in roles]}"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator
```

### 4. RBAC Dependency Injection

```python
# server/app/api/dependencies.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.utils.security import verify_token
from app.models.user import User
from app.core.database import get_database

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> User:
    """Get current authenticated user"""
    token = credentials.credentials
    payload = verify_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
    
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
    
    db = get_database()
    user = await db.users.find_one({"_id": user_id})
    
    if user is None or not user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    return User(**user)

async def require_permission_dependency(
    permission: str,
    current_user: User = Depends(get_current_user)
) -> User:
    """Dependency to require specific permission"""
    if not current_user.has_permission(permission):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Permission denied. Required: {permission}"
        )
    return current_user

async def require_role_dependency(
    *roles: RoleName,
    current_user: User = Depends(get_current_user)
) -> User:
    """Dependency to require specific role(s)"""
    if current_user.role not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied. Required role(s): {[r.value for r in roles]}"
        )
    return current_user
```

### 5. Protected Route Examples

```python
# server/app/api/routes/medical_prep/tests.py
from fastapi import APIRouter, Depends, HTTPException
from app.api.dependencies import (
    get_current_user,
    require_permission_dependency,
    require_role_dependency
)
from app.models.user import User
from app.models.role import RoleName

router = APIRouter()

@router.get("/tests")
async def get_tests(
    current_user: User = Depends(get_current_user)
):
    """Get available tests - All authenticated users"""
    # Permission check: tests:read
    if not current_user.has_permission("tests:read"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    # ... implementation

@router.post("/tests")
async def create_test(
    test_data: TestCreate,
    current_user: User = Depends(require_permission_dependency("tests:create"))
):
    """Create new test - Educators and Admins only"""
    # current_user is already validated to have tests:create permission
    # ... implementation

@router.put("/tests/{test_id}")
async def update_test(
    test_id: str,
    test_data: TestUpdate,
    current_user: User = Depends(get_current_user),
    db = Depends(get_database)
):
    """Update test - Owner, Educators, or Admins"""
    # Check permission
    if not current_user.has_permission("tests:update"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    # Get test to check ownership
    test = await db.medical_tests.find_one({"_id": test_id})
    if not test:
        raise HTTPException(status_code=404, detail="Test not found")
    
    # Check ownership or admin role
    test_owner_id = test.get("created_by")
    if not current_user.can_access_resource("tests", "update", test_owner_id):
        raise HTTPException(status_code=403, detail="Cannot update this test")
    
    # ... implementation

@router.delete("/tests/{test_id}")
async def delete_test(
    test_id: str,
    current_user: User = Depends(require_role_dependency(RoleName.ADMIN))
):
    """Delete test - Admins only"""
    # Only admins can delete (via role requirement)
    # ... implementation
```

### 6. Service Layer Permission Checks

```python
# server/app/services/medical_prep/test_service.py
from app.models.user import User
from app.core.database import get_database

class TestService:
    async def create_test(self, test_data: dict, user: User) -> dict:
        """Create test with permission check"""
        # Permission check at service level
        if not user.has_permission("tests:create"):
            raise PermissionError("User does not have permission to create tests")
        
        # ... create test logic
        test_data["created_by"] = str(user.id)
        # ...
    
    async def update_test(self, test_id: str, test_data: dict, user: User) -> dict:
        """Update test with ownership check"""
        if not user.has_permission("tests:update"):
            raise PermissionError("User does not have permission to update tests")
        
        db = get_database()
        test = await db.medical_tests.find_one({"_id": test_id})
        
        if not test:
            raise ValueError("Test not found")
        
        # Ownership check
        if not user.can_access_resource("tests", "update", test.get("created_by")):
            raise PermissionError("Cannot update this test")
        
        # ... update logic
```

---

## Frontend Implementation

### 1. Permission Hook

```typescript
// client/hooks/usePermissions.ts
import { useAuthStore } from '@/store/authStore';
import { RoleName } from '@/types/user';

export const usePermissions = () => {
  const { user } = useAuthStore();

  const hasPermission = (permission: string): boolean => {
    if (!user) return false;
    
    // Admin has all permissions
    if (user.role === 'admin') return true;
    
    // Check user's permissions
    const permissions = getUserPermissions(user.role);
    return permissions.includes(permission);
  };

  const hasAnyPermission = (permissions: string[]): boolean => {
    return permissions.some(perm => hasPermission(perm));
  };

  const hasAllPermissions = (permissions: string[]): boolean => {
    return permissions.every(perm => hasPermission(perm));
  };

  const hasRole = (...roles: RoleName[]): boolean => {
    if (!user) return false;
    return roles.includes(user.role);
  };

  return {
    hasPermission,
    hasAnyPermission,
    hasAllPermissions,
    hasRole,
    user
  };
};

// Helper function to get permissions by role
function getUserPermissions(role: RoleName): string[] {
  const rolePermissions: Record<RoleName, string[]> = {
    user: [
      'tests:read',
      'responses:submit',
      'responses:read_own',
      'results:read_own',
      'rankings:view',
      'analytics:view_own'
    ],
    educator: [
      'tests:read',
      'tests:create',
      'tests:update',
      'scenarios:create',
      'responses:submit',
      'results:read_own',
      'rankings:view',
      'analytics:view_own'
    ],
    admin: ['*'] // All permissions
  };

  return rolePermissions[role] || [];
}
```

### 2. Protected Component

```typescript
// client/components/shared/ProtectedComponent.tsx
import { ReactNode } from 'react';
import { usePermissions } from '@/hooks/usePermissions';
import { Unauthorized } from '@/components/shared/Unauthorized';

interface ProtectedComponentProps {
  permission?: string;
  permissions?: string[];
  requireAll?: boolean;
  role?: RoleName | RoleName[];
  fallback?: ReactNode;
  children: ReactNode;
}

export const ProtectedComponent = ({
  permission,
  permissions,
  requireAll = false,
  role,
  fallback,
  children
}: ProtectedComponentProps) => {
  const { hasPermission, hasAnyPermission, hasAllPermissions, hasRole } = usePermissions();

  // Role check
  if (role) {
    const roles = Array.isArray(role) ? role : [role];
    if (!hasRole(...roles)) {
      return fallback || <Unauthorized />;
    }
  }

  // Single permission check
  if (permission && !hasPermission(permission)) {
    return fallback || <Unauthorized />;
  }

  // Multiple permissions check
  if (permissions) {
    const hasAccess = requireAll
      ? hasAllPermissions(permissions)
      : hasAnyPermission(permissions);

    if (!hasAccess) {
      return fallback || <Unauthorized />;
    }
  }

  return <>{children}</>;
};
```

### 3. Usage Examples

```typescript
// client/app/medical-prep/page.tsx
import { ProtectedComponent } from '@/components/shared/ProtectedComponent';

export default function MedicalPrepPage() {
  return (
    <div>
      <h1>Medical Tests</h1>
      
      {/* Only show create button to educators and admins */}
      <ProtectedComponent permission="tests:create">
        <Button onClick={handleCreateTest}>Create Test</Button>
      </ProtectedComponent>
      
      {/* Test list - visible to all */}
      <TestList />
    </div>
  );
}

// client/components/admin/UserManagement.tsx
<ProtectedComponent role="admin">
  <UserManagementPanel />
</ProtectedComponent>
```

### 4. Route Protection

```typescript
// client/middleware.ts (Next.js middleware)
import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

export function middleware(request: NextRequest) {
  const token = request.cookies.get('auth-token');
  const { pathname } = request.nextUrl;

  // Protected routes
  const protectedRoutes = ['/medical-prep', '/admin'];
  const adminRoutes = ['/admin'];

  const isProtectedRoute = protectedRoutes.some(route => pathname.startsWith(route));
  const isAdminRoute = adminRoutes.some(route => pathname.startsWith(route));

  if (isProtectedRoute && !token) {
    return NextResponse.redirect(new URL('/login', request.url));
  }

  // Additional role check for admin routes would go here
  // (requires decoding JWT to check role)

  return NextResponse.next();
}

export const config = {
  matcher: ['/medical-prep/:path*', '/admin/:path*']
};
```

---

## Testing RBAC

### Unit Tests

```python
# server/tests/unit/test_permissions.py
def test_user_permissions():
    user = User(role=RoleName.USER)
    assert user.has_permission("tests:read")
    assert not user.has_permission("tests:create")

def test_educator_permissions():
    educator = User(role=RoleName.EDUCATOR)
    assert educator.has_permission("tests:read")
    assert educator.has_permission("tests:create")
    assert not educator.has_permission("users:manage")

def test_admin_permissions():
    admin = User(role=RoleName.ADMIN)
    assert admin.has_permission("tests:read")
    assert admin.has_permission("tests:create")
    assert admin.has_permission("users:manage")
    assert admin.has_permission("any:permission")  # Admin has all
```

### Integration Tests

```python
# server/tests/integration/test_rbac.py
@pytest.mark.asyncio
async def test_user_cannot_create_test(test_client, user_token):
    response = await test_client.post(
        "/api/v1/medical-prep/tests",
        json={"title": "Test"},
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 403

@pytest.mark.asyncio
async def test_educator_can_create_test(test_client, educator_token):
    response = await test_client.post(
        "/api/v1/medical-prep/tests",
        json={"title": "Test"},
        headers={"Authorization": f"Bearer {educator_token}"}
    )
    assert response.status_code == 201
```

---

**Document Status**: Ready for Implementation  
**Next Steps**: Implement RBAC alongside authentication system

