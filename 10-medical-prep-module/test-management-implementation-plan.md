# Test Management & Generation Module - Implementation Plan

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Planning Phase

---

## Table of Contents

1. [Overview](#overview)
2. [Module Architecture](#module-architecture)
3. [Test Management Module](#test-management-module)
4. [Test Generation Module](#test-generation-module)
5. [User Management & Role Management](#user-management--role-management)
6. [Dashboard Implementation](#dashboard-implementation)
7. [Implementation Phases](#implementation-phases)
8. [API Endpoints](#api-endpoints)
9. [Database Schema](#database-schema)
10. [Frontend Components](#frontend-components)

---

## Overview

This document outlines the implementation plan for:
- **Test Management Module**: CRUD operations for medical tests and scenarios
- **Test Generation Module**: AI-powered test and scenario generation
- **User Management**: User CRUD, role assignment, user analytics
- **Role Management**: Permission management, role assignment
- **Test Generation Dashboard**: Interface for educators/admins to generate and manage tests
- **Test Giving Dashboard**: Interface for users to take tests and view results

---

## Module Architecture

### Backend Structure

```
server/app/
├── models/
│   ├── medical_prep/
│   │   ├── medical_test.py          # Test model
│   │   ├── medical_scenario.py      # Scenario model
│   │   ├── user_response.py          # User response model
│   │   ├── grading_result.py        # Grading result model
│   │   ├── test_session.py          # Test session model
│   │   └── user_ranking.py          # User ranking model
│   ├── user.py                      # Already exists
│   └── role.py                       # Already exists
│
├── services/
│   ├── medical_prep/
│   │   ├── test_service.py          # Test CRUD operations
│   │   ├── scenario_service.py      # Scenario CRUD operations
│   │   ├── test_generation_service.py # AI test generation
│   │   ├── test_session_service.py  # Test session management
│   │   └── response_service.py       # Response submission
│   ├── user_service.py              # User management
│   └── role_service.py               # Role management
│
├── api/routes/
│   ├── medical_prep/
│   │   ├── tests.py                  # Test management routes
│   │   ├── scenarios.py              # Scenario management routes
│   │   ├── test_generation.py        # Test generation routes
│   │   ├── test_sessions.py          # Test session routes
│   │   └── responses.py              # Response submission routes
│   ├── users.py                      # User management routes
│   └── roles.py                      # Role management routes
│
└── schemas/
    ├── medical_prep/
    │   ├── test_schemas.py
    │   ├── scenario_schemas.py
    │   ├── test_generation_schemas.py
    │   ├── session_schemas.py
    │   └── response_schemas.py
    ├── user_schemas.py               # Already exists
    └── role_schemas.py
```

### Frontend Structure

```
client/
├── app/
│   ├── medical-prep/
│   │   ├── page.tsx                  # Test selection dashboard
│   │   ├── tests/
│   │   │   ├── [id]/
│   │   │   │   └── page.tsx          # Test taking interface
│   │   │   └── results/
│   │   │       └── page.tsx          # Results display
│   │   ├── generate/                 # Test generation (Educator/Admin)
│   │   │   ├── page.tsx              # Test generation dashboard
│   │   │   ├── tests/
│   │   │   │   └── new/
│   │   │   │       └── page.tsx      # Create new test
│   │   │   └── scenarios/
│   │   │       └── new/
│   │   │           └── page.tsx      # Create new scenario
│   │   └── manage/                  # Test management (Educator/Admin)
│   │       ├── page.tsx              # Test management dashboard
│   │       └── tests/
│   │           └── [id]/
│   │               └── page.tsx      # Edit test
│   │
│   └── admin/                        # Admin dashboard
│       ├── users/
│       │   ├── page.tsx              # User management
│       │   └── [id]/
│       │       └── page.tsx          # Edit user
│       └── roles/
│           └── page.tsx              # Role management
│
├── components/
│   ├── medical-prep/
│   │   ├── TestCard.tsx              # Test card component
│   │   ├── TestFilters.tsx           # Filter component
│   │   ├── ScenarioInterface.tsx     # Test taking interface
│   │   ├── ResponseForm.tsx          # Response form
│   │   ├── GradingResults.tsx        # Results display
│   │   ├── TestGenerationForm.tsx   # Test generation form
│   │   ├── ScenarioGenerationForm.tsx # Scenario generation form
│   │   └── TestManagementTable.tsx   # Test management table
│   └── admin/
│       ├── UserManagementTable.tsx
│       ├── UserForm.tsx
│       └── RoleManagementPanel.tsx
│
├── lib/api/
│   ├── medical-prep/
│   │   ├── tests.ts                  # Test API client
│   │   ├── scenarios.ts              # Scenario API client
│   │   ├── test-generation.ts        # Test generation API
│   │   └── responses.ts               # Response API
│   ├── users.ts                      # User API client
│   └── roles.ts                      # Role API client
│
└── store/
    ├── testStore.ts                  # Test state management
    ├── testSessionStore.ts           # Test session state
    └── userManagementStore.ts         # User management state
```

---

## Test Management Module

### Backend Implementation

#### 1. Models

**MedicalTest Model** (`server/app/models/medical_prep/medical_test.py`):
```python
class MedicalTest:
    - id: str
    - title: str
    - description: str
    - category: TestCategory (Emergency Medicine, Internal Medicine, etc.)
    - difficulty: DifficultyLevel (Beginner, Intermediate, Advanced, Expert)
    - time_limit: int (minutes)
    - passing_score: float (percentage)
    - max_attempts: int
    - scenarios: List[str] (scenario IDs)
    - prerequisites: List[str] (test IDs)
    - tags: List[str]
    - created_by: str (user ID)
    - created_at: datetime
    - updated_at: datetime
    - is_active: bool
    - is_published: bool
```

**MedicalScenario Model** (`server/app/models/medical_prep/medical_scenario.py`):
```python
class MedicalScenario:
    - id: str
    - test_id: str (optional, if part of a test)
    - title: str
    - description: str
    - patient_info: dict
      - age: int
      - gender: str
      - chief_complaint: str
      - vital_signs: dict
      - medical_history: List[str]
      - medications: List[str]
      - allergies: List[str]
    - clinical_data: dict
      - lab_results: List[dict]
      - imaging: List[dict]
      - physical_exam: List[dict]
    - question: str
    - expected_answer: dict
      - primary_diagnosis: str
      - differential_diagnoses: List[str]
      - treatment_plan: List[dict]
      - reasoning: str
      - key_points: List[str]
    - grading_criteria: dict
    - time_limit: int (seconds)
    - difficulty_score: float (1.0-10.0)
    - created_by: str
    - created_at: datetime
    - updated_at: datetime
```

#### 2. Services

**TestService** (`server/app/services/medical_prep/test_service.py`):
- `create_test()` - Create new test
- `get_test()` - Get test by ID
- `list_tests()` - List tests with filters
- `update_test()` - Update test (with ownership check)
- `delete_test()` - Delete test (with ownership check)
- `publish_test()` - Publish test
- `add_scenario_to_test()` - Add scenario to test
- `remove_scenario_from_test()` - Remove scenario
- `get_user_progress()` - Get user's progress on test

**ScenarioService** (`server/app/services/medical_prep/scenario_service.py`):
- `create_scenario()` - Create new scenario
- `get_scenario()` - Get scenario by ID
- `list_scenarios()` - List scenarios with filters
- `update_scenario()` - Update scenario
- `delete_scenario()` - Delete scenario
- `validate_scenario()` - Validate scenario completeness

#### 3. API Routes

**Test Management Routes** (`server/app/api/routes/medical_prep/tests.py`):
- `POST /api/v1/medical-prep/tests` - Create test
- `GET /api/v1/medical-prep/tests` - List tests (with filters)
- `GET /api/v1/medical-prep/tests/{id}` - Get test details
- `PUT /api/v1/medical-prep/tests/{id}` - Update test
- `DELETE /api/v1/medical-prep/tests/{id}` - Delete test
- `POST /api/v1/medical-prep/tests/{id}/publish` - Publish test
- `POST /api/v1/medical-prep/tests/{id}/scenarios` - Add scenario
- `DELETE /api/v1/medical-prep/tests/{id}/scenarios/{scenario_id}` - Remove scenario

**Scenario Management Routes** (`server/app/api/routes/medical_prep/scenarios.py`):
- `POST /api/v1/medical-prep/scenarios` - Create scenario
- `GET /api/v1/medical-prep/scenarios` - List scenarios
- `GET /api/v1/medical-prep/scenarios/{id}` - Get scenario
- `PUT /api/v1/medical-prep/scenarios/{id}` - Update scenario
- `DELETE /api/v1/medical-prep/scenarios/{id}` - Delete scenario

---

## Test Generation Module

### AI-Powered Test Generation

#### 1. Test Generation Service

**TestGenerationService** (`server/app/services/medical_prep/test_generation_service.py`):
- `generate_test_from_prompt()` - Generate test from description
- `generate_scenario_from_prompt()` - Generate scenario from description
- `generate_scenarios_for_test()` - Generate multiple scenarios for a test
- `refine_test()` - Refine generated test
- `validate_generated_test()` - Validate AI-generated content

#### 2. Generation Flow

```
User Input (Prompt)
    ↓
LLM Processing (GPT-4/Claude)
    ↓
Generate Test Structure
    ↓
Generate Scenarios (parallel)
    ↓
Validate & Refine
    ↓
Save to Database
    ↓
Return to User for Review/Edit
```

#### 3. API Routes

**Test Generation Routes** (`server/app/api/routes/medical_prep/test_generation.py`):
- `POST /api/v1/medical-prep/generate/test` - Generate test
- `POST /api/v1/medical-prep/generate/scenario` - Generate scenario
- `POST /api/v1/medical-prep/generate/scenarios/batch` - Generate multiple scenarios
- `POST /api/v1/medical-prep/generate/refine` - Refine generated content

---

## User Management & Role Management

### User Management

#### 1. User Service

**UserService** (`server/app/services/user_service.py`):
- `list_users()` - List users with filters and pagination
- `get_user()` - Get user by ID
- `update_user()` - Update user (admin only)
- `delete_user()` - Delete user (admin only)
- `update_user_role()` - Change user role (admin only)
- `activate_user()` - Activate user account
- `deactivate_user()` - Deactivate user account
- `get_user_stats()` - Get user statistics
- `get_user_tests()` - Get user's test history
- `get_user_performance()` - Get user's performance analytics

#### 2. Role Service

**RoleService** (`server/app/services/role_service.py`):
- `list_roles()` - List all roles
- `get_role_permissions()` - Get permissions for role
- `assign_role_to_user()` - Assign role to user (admin only)
- `get_user_permissions()` - Get user's permissions

#### 3. API Routes

**User Management Routes** (`server/app/api/routes/users.py`):
- `GET /api/v1/admin/users` - List users (admin only)
- `GET /api/v1/admin/users/{id}` - Get user (admin only)
- `PUT /api/v1/admin/users/{id}` - Update user (admin only)
- `DELETE /api/v1/admin/users/{id}` - Delete user (admin only)
- `PUT /api/v1/admin/users/{id}/role` - Update user role (admin only)
- `PUT /api/v1/admin/users/{id}/activate` - Activate user (admin only)
- `PUT /api/v1/admin/users/{id}/deactivate` - Deactivate user (admin only)
- `GET /api/v1/admin/users/{id}/stats` - Get user stats (admin only)

**Role Management Routes** (`server/app/api/routes/roles.py`):
- `GET /api/v1/admin/roles` - List roles
- `GET /api/v1/admin/roles/{role}/permissions` - Get role permissions
- `GET /api/v1/users/{id}/permissions` - Get user permissions

---

## Dashboard Implementation

### 1. Test Generation Dashboard (Educator/Admin)

**Location**: `/medical-prep/generate`

**Features**:
- AI-powered test generation form
- Scenario generation interface
- Batch scenario generation
- Preview generated content
- Edit and refine generated tests
- Save as draft or publish
- Template selection
- Category and difficulty selection

**Components**:
- `TestGenerationForm` - Main generation form
- `ScenarioGenerationForm` - Scenario generation form
- `GeneratedTestPreview` - Preview generated content
- `TestEditor` - Edit generated test
- `TemplateSelector` - Select generation templates

### 2. Test Management Dashboard (Educator/Admin)

**Location**: `/medical-prep/manage`

**Features**:
- List all tests (own tests for educators, all for admin)
- Create new test manually
- Edit existing tests
- Delete tests
- Publish/unpublish tests
- View test statistics
- Manage scenarios
- Test analytics

**Components**:
- `TestManagementTable` - Table of tests
- `TestFilters` - Filter tests
- `TestEditor` - Edit test form
- `ScenarioManager` - Manage scenarios in test
- `TestStatistics` - Test performance stats

### 3. Test Giving Dashboard (All Users)

**Location**: `/medical-prep`

**Features**:
- Browse available tests
- Filter by category, difficulty, tags
- Search tests
- View test details
- See own progress
- Start test
- View results
- View analytics

**Components**:
- `TestCard` - Test card display
- `TestFilters` - Filter component
- `TestSearch` - Search component
- `TestDetailsModal` - Test details popup
- `ProgressIndicator` - User progress display

### 4. Test Taking Interface

**Location**: `/medical-prep/tests/[id]`

**Features**:
- Test session management
- Scenario display
- Response form
- Timer
- Progress tracking
- Auto-save
- Submit response
- View results

**Components**:
- `ScenarioInterface` - Main test interface
- `PatientInfo` - Patient information display
- `ClinicalData` - Clinical data display
- `ResponseForm` - Response input form
- `Timer` - Countdown timer
- `ProgressBar` - Progress indicator

### 5. Admin Dashboard

**Location**: `/admin`

**Features**:
- User management
- Role management
- System statistics
- Content moderation
- Analytics

**Components**:
- `UserManagementTable` - User list
- `UserForm` - User edit form
- `RoleManagementPanel` - Role management
- `SystemStats` - System statistics

---

## Implementation Phases

### Phase 1: Foundation (Week 1)

**Backend**:
- [ ] Create MedicalTest model
- [ ] Create MedicalScenario model
- [ ] Create TestService
- [ ] Create ScenarioService
- [ ] Create test management API routes
- [ ] Create scenario management API routes
- [ ] Add RBAC checks to routes

**Frontend**:
- [ ] Create test types
- [ ] Create test API client
- [ ] Create test store
- [ ] Create TestCard component
- [ ] Create TestFilters component
- [ ] Create test selection page

### Phase 2: Test Generation (Week 2)

**Backend**:
- [ ] Create TestGenerationService
- [ ] Integrate with LLM (GPT-4/Claude)
- [ ] Create test generation prompts
- [ ] Create test generation API routes
- [ ] Add validation for generated content

**Frontend**:
- [ ] Create test generation form
- [ ] Create generation dashboard
- [ ] Add preview component
- [ ] Add editor component

### Phase 3: Test Management (Week 3)

**Backend**:
- [ ] Create TestSession model
- [ ] Create TestSessionService
- [ ] Create test session API routes
- [ ] Add progress tracking

**Frontend**:
- [ ] Create test management dashboard
- [ ] Create test editor
- [ ] Create scenario manager
- [ ] Add test statistics

### Phase 4: Test Taking (Week 4)

**Backend**:
- [ ] Create UserResponse model
- [ ] Create ResponseService
- [ ] Create response submission routes
- [ ] Add auto-save functionality

**Frontend**:
- [ ] Create test taking interface
- [ ] Create response form
- [ ] Add timer component
- [ ] Add progress tracking
- [ ] Create results display

### Phase 5: User & Role Management (Week 5)

**Backend**:
- [ ] Create UserService
- [ ] Create RoleService
- [ ] Create user management API routes
- [ ] Create role management API routes

**Frontend**:
- [ ] Create admin dashboard
- [ ] Create user management table
- [ ] Create user form
- [ ] Create role management panel

### Phase 6: Polish & Testing (Week 6)

- [ ] Add comprehensive error handling
- [ ] Add loading states
- [ ] Add validation
- [ ] Write unit tests
- [ ] Write integration tests
- [ ] Performance optimization
- [ ] UI/UX improvements

---

## API Endpoints Summary

### Test Management
- `POST /api/v1/medical-prep/tests` - Create test
- `GET /api/v1/medical-prep/tests` - List tests
- `GET /api/v1/medical-prep/tests/{id}` - Get test
- `PUT /api/v1/medical-prep/tests/{id}` - Update test
- `DELETE /api/v1/medical-prep/tests/{id}` - Delete test
- `POST /api/v1/medical-prep/tests/{id}/publish` - Publish test
- `POST /api/v1/medical-prep/tests/{id}/start` - Start test session

### Scenario Management
- `POST /api/v1/medical-prep/scenarios` - Create scenario
- `GET /api/v1/medical-prep/scenarios` - List scenarios
- `GET /api/v1/medical-prep/scenarios/{id}` - Get scenario
- `PUT /api/v1/medical-prep/scenarios/{id}` - Update scenario
- `DELETE /api/v1/medical-prep/scenarios/{id}` - Delete scenario

### Test Generation
- `POST /api/v1/medical-prep/generate/test` - Generate test
- `POST /api/v1/medical-prep/generate/scenario` - Generate scenario
- `POST /api/v1/medical-prep/generate/scenarios/batch` - Batch generate
- `POST /api/v1/medical-prep/generate/refine` - Refine content

### Test Sessions
- `POST /api/v1/medical-prep/test-sessions` - Create session
- `GET /api/v1/medical-prep/test-sessions/{id}` - Get session
- `PUT /api/v1/medical-prep/test-sessions/{id}` - Update session
- `POST /api/v1/medical-prep/test-sessions/{id}/submit` - Submit response

### User Management (Admin)
- `GET /api/v1/admin/users` - List users
- `GET /api/v1/admin/users/{id}` - Get user
- `PUT /api/v1/admin/users/{id}` - Update user
- `DELETE /api/v1/admin/users/{id}` - Delete user
- `PUT /api/v1/admin/users/{id}/role` - Update role

---

## Database Schema

### Collections

1. **medical_tests**
   - Indexes: `created_by`, `category`, `difficulty`, `is_published`, `created_at`

2. **medical_scenarios**
   - Indexes: `test_id`, `created_by`, `difficulty_score`, `created_at`

3. **test_sessions**
   - Indexes: `user_id`, `test_id`, `status`, `created_at`

4. **user_responses**
   - Indexes: `user_id`, `test_id`, `scenario_id`, `submitted_at`

5. **users** (already exists)
   - Indexes: `email`, `role`, `is_active`

---

## Next Steps

1. Review and approve this plan
2. Set up database models
3. Implement backend services
4. Create API routes
5. Build frontend components
6. Integrate with existing auth system
7. Test and refine

---

**Document Status**: Ready for Implementation  
**Priority**: P0 (Critical)  
**Estimated Time**: 6 weeks  
**Team Size**: 2-3 developers

