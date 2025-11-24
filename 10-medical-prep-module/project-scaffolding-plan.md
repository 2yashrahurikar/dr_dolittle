# Medical Test Preparation Platform - Project Scaffolding Plan

**Version:** 1.0  
**Last Updated:** January 2025  
**Tech Stack:** Next.js, FastAPI, MongoDB, Qdrant, Langchain

---

## Table of Contents

1. [Product Modules Breakdown](#product-modules-breakdown)
2. [Engineering Architecture](#engineering-architecture)
3. [Directory Structure](#directory-structure)
4. [Dependencies and Configuration](#dependencies-and-configuration)
5. [Base Implementation Tasks](#base-implementation-tasks)

---

## Product Modules Breakdown

### Module 1: User Management & Authentication
**Purpose**: Handle user registration, authentication, and authorization

**Features**:
- User registration and login
- JWT-based authentication
- Role-based access control (User, Educator, Admin)
- User profile management
- Session management

**Product Requirements**:
- Secure authentication flow
- Password reset functionality
- Email verification (optional for MVP)
- User profile with medical credentials tracking

---

### Module 2: Test Management System
**Purpose**: Manage medical tests, scenarios, and test sessions

**Features**:
- Test CRUD operations
- Test browsing and filtering
- Test session management (start, pause, resume)
- Scenario display and navigation
- Test prerequisites validation

**Product Requirements**:
- Display available tests with filters (category, difficulty)
- Show user progress per test
- Start test sessions with prerequisites check
- Navigate between scenarios in a test
- Track test session state

---

### Module 3: Response Submission System
**Purpose**: Capture and store user responses to medical scenarios

**Features**:
- Structured response form (diagnosis, reasoning, treatment, etc.)
- Auto-save functionality
- Response validation
- Response submission queue
- Time tracking per scenario

**Product Requirements**:
- Multi-field response form
- Auto-save every 30 seconds
- Validate required fields
- Prevent duplicate submissions
- Track time spent per scenario

---

### Module 4: AI Grading Engine (Core Module)
**Purpose**: Evaluate user responses using AI/LLM with multi-dimensional scoring

**Features**:
- LLM integration (GPT-4/Claude via Langchain)
- Multi-dimensional scoring (5 dimensions)
- Weighted score calculation
- Consistency validation (dual LLM)
- Calibration system
- Statistical normalization

**Product Requirements**:
- Grade responses across 5 dimensions
- Calculate weighted overall score
- Ensure >95% grading consistency
- Generate detailed feedback
- Detect critical errors

---

### Module 5: Feedback Generation System
**Purpose**: Generate detailed, actionable feedback for users

**Features**:
- AI-powered feedback generation
- Strengths/weaknesses identification
- Improvement suggestions
- Critical error detection
- Medical evidence references

**Product Requirements**:
- Generate minimum 2 strengths
- Generate minimum 2 weaknesses
- Provide actionable suggestions
- Highlight critical safety errors
- Use educational tone

---

### Module 6: Results Display & Analytics
**Purpose**: Show grading results and performance analytics to users

**Features**:
- Grading results display
- Component score visualization
- Performance trends over time
- Category-based analytics
- Progress tracking
- Comparison metrics

**Product Requirements**:
- Display overall and component scores
- Show detailed feedback
- Visualize performance trends
- Category breakdown
- Percentile rank comparison

---

### Module 7: Ranking System
**Purpose**: Calculate and display global user rankings

**Features**:
- Global ranking calculation
- Tier system (Bronze to Diamond)
- Category-specific rankings
- Ranking updates (async)
- Ranking display UI

**Product Requirements**:
- Calculate weighted rankings
- Apply difficulty normalization
- Display rankings with filters
- Show user's rank prominently
- Update rankings within 5 minutes

---

### Module 8: Content Management System (Admin/Educator)
**Purpose**: Enable educators to create and manage medical content

**Features**:
- Scenario creation interface
- Test creation interface
- Content validation workflow
- Expert review system
- Content versioning

**Product Requirements**:
- Rich scenario creation form
- Test grouping and configuration
- Expert validation workflow
- Content approval process
- Draft management

---

### Module 9: Medical Knowledge Base (Optional Enhancement)
**Purpose**: Store and retrieve medical knowledge for grading validation

**Features**:
- Medical guidelines storage (vector DB)
- Evidence-based validation
- Reference linking in feedback
- Knowledge retrieval for grading

**Product Requirements**:
- Store medical guidelines in Qdrant
- Retrieve relevant guidelines during grading
- Reference guidelines in feedback
- Support evidence-based evaluation

---

## Engineering Architecture

### System Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                     Frontend (Next.js)                   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐ │
│  │  Pages   │  │Components│  │  Store   │  │  API    │ │
│  │ (Routes) │  │ (shadcn) │  │(Zustand) │  │(axios)  │ │
│  └──────────┘  └──────────┘  └──────────┘  └─────────┘ │
└─────────────────────────────────────────────────────────┘
                           │
                           │ HTTP/REST API
                           │
┌─────────────────────────────────────────────────────────┐
│              Backend API (FastAPI)                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐ │
│  │  Routes  │  │ Services │  │  Models  │  │  Utils  │ │
│  └──────────┘  └──────────┘  └──────────┘  └─────────┘ │
│  ┌───────────────────────────────────────────────────┐ │
│  │       AI Grading Engine (Langchain)               │ │
│  │  - LLM Integration                                │ │
│  │  - Prompt Engineering                             │ │
│  │  - Response Evaluation                            │ │
│  └───────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
                           │
            ┌──────────────┼──────────────┐
            │              │              │
    ┌───────▼──────┐ ┌─────▼─────┐ ┌─────▼─────┐
    │   MongoDB    │ │  Qdrant   │ │   Redis   │
    │  (Primary    │ │  (Vector  │ │  (Cache   │
    │   Database)  │ │   Store)  │ │  & Queue) │
    └──────────────┘ └───────────┘ └───────────┘
```

---

### Backend Architecture (FastAPI)

#### Layer 1: Routes/API Layer
**Location**: `server/app/api/routes/`
- Handles HTTP requests/responses
- Request validation using Pydantic
- Authentication/authorization middleware
- Error handling

#### Layer 2: Service Layer
**Location**: `server/app/services/`
- Business logic
- AI grading orchestration
- Ranking calculations
- Analytics processing

#### Layer 3: Data Access Layer
**Location**: `server/app/models/` and `server/app/repositories/`
- MongoDB models (using Beanie or Motor)
- Database operations
- Data validation

#### Layer 4: AI/LLM Layer
**Location**: `server/app/ai/`
- Langchain integration
- LLM client wrappers
- Prompt templates
- Grading orchestration

#### Layer 5: Utilities
**Location**: `server/app/utils/`
- Helper functions
- Validators
- Constants
- Config management

---

### Frontend Architecture (Next.js)

#### Pages/Routes
**Location**: `client/app/` (App Router)
- Server and client components
- Route handlers (API routes if needed)

#### Components
**Location**: `client/components/`
- Reusable UI components (shadcn)
- Feature-specific components
- Layout components

#### State Management
**Location**: `client/store/` (Zustand)
- User state
- Test session state
- UI state
- API state

#### API Integration
**Location**: `client/lib/api/`
- Axios client configuration
- API service functions
- Request interceptors
- Response handlers

#### Hooks
**Location**: `client/hooks/`
- Custom React hooks
- Data fetching hooks
- UI interaction hooks

---

## Directory Structure

### Complete Project Structure

```
drdolittle_poc/
├── client/                          # Next.js Frontend
│   ├── app/                         # Next.js App Router
│   │   ├── (auth)/                  # Auth routes group
│   │   │   ├── login/
│   │   │   └── register/
│   │   ├── medical-prep/            # Main feature routes
│   │   │   ├── page.tsx             # Test selection dashboard
│   │   │   ├── tests/
│   │   │   │   ├── [id]/
│   │   │   │   │   └── page.tsx     # Test taking interface
│   │   │   │   └── results/
│   │   │   │       └── page.tsx     # Results display
│   │   │   ├── rankings/
│   │   │   │   └── page.tsx         # Global rankings
│   │   │   └── analytics/
│   │   │       └── page.tsx         # User analytics
│   │   ├── admin/                   # Admin routes (future)
│   │   ├── api/                     # Next.js API routes (if needed)
│   │   ├── layout.tsx               # Root layout
│   │   └── page.tsx                 # Landing page
│   ├── components/                  # React components
│   │   ├── ui/                      # shadcn components
│   │   │   ├── button.tsx
│   │   │   ├── card.tsx
│   │   │   ├── input.tsx
│   │   │   ├── select.tsx
│   │   │   ├── table.tsx
│   │   │   ├── dialog.tsx
│   │   │   ├── toast.tsx
│   │   │   └── ...
│   │   ├── medical-prep/            # Feature-specific components
│   │   │   ├── TestCard.tsx
│   │   │   ├── TestFilters.tsx
│   │   │   ├── ScenarioInterface.tsx
│   │   │   ├── ResponseForm.tsx
│   │   │   ├── GradingResults.tsx
│   │   │   ├── RankingTable.tsx
│   │   │   ├── AnalyticsDashboard.tsx
│   │   │   └── ProgressTracker.tsx
│   │   ├── layout/                  # Layout components
│   │   │   ├── Header.tsx
│   │   │   ├── Footer.tsx
│   │   │   └── Sidebar.tsx
│   │   └── shared/                  # Shared components
│   │       ├── LoadingSpinner.tsx
│   │       ├── ErrorBoundary.tsx
│   │       └── ErrorMessage.tsx
│   ├── lib/                         # Utility libraries
│   │   ├── api/                     # API client
│   │   │   ├── client.ts            # Axios instance
│   │   │   ├── endpoints.ts         # API endpoints
│   │   │   ├── tests.ts             # Test-related APIs
│   │   │   ├── responses.ts         # Response APIs
│   │   │   ├── grading.ts           # Grading APIs
│   │   │   ├── rankings.ts          # Ranking APIs
│   │   │   └── analytics.ts         # Analytics APIs
│   │   ├── utils/                   # Utility functions
│   │   │   ├── formatters.ts
│   │   │   ├── validators.ts
│   │   │   └── helpers.ts
│   │   └── constants.ts             # Constants
│   ├── store/                       # Zustand stores
│   │   ├── authStore.ts             # Authentication state
│   │   ├── testSessionStore.ts      # Test session state
│   │   ├── uiStore.ts               # UI state
│   │   └── index.ts                 # Store exports
│   ├── hooks/                       # Custom hooks
│   │   ├── useAuth.ts
│   │   ├── useTestSession.ts
│   │   ├── useGradingStatus.ts
│   │   └── useRankings.ts
│   ├── types/                       # TypeScript types
│   │   ├── medical-prep.ts          # Medical prep types
│   │   ├── api.ts                   # API types
│   │   └── user.ts                  # User types
│   ├── styles/                      # Global styles
│   │   └── globals.css
│   ├── public/                      # Static assets
│   ├── .env.local                   # Environment variables
│   ├── .env.example
│   ├── next.config.js
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   └── package.json
│
├── server/                           # FastAPI Backend
│   ├── app/
│   │   ├── api/                     # API routes
│   │   │   ├── routes/
│   │   │   │   ├── auth.py          # Authentication routes
│   │   │   │   ├── medical_prep/    # Medical prep routes
│   │   │   │   │   ├── __init__.py
│   │   │   │   │   ├── tests.py     # Test management
│   │   │   │   │   ├── responses.py # Response submission
│   │   │   │   │   ├── grading.py   # Grading status/results
│   │   │   │   │   ├── rankings.py  # Rankings
│   │   │   │   │   └── analytics.py # Analytics
│   │   │   │   └── admin.py         # Admin routes (future)
│   │   │   └── dependencies.py     # Route dependencies
│   │   ├── services/                # Business logic
│   │   │   ├── medical_prep/       # Medical prep services
│   │   │   │   ├── __init__.py
│   │   │   │   ├── test_service.py
│   │   │   │   ├── response_service.py
│   │   │   │   ├── grading_service.py
│   │   │   │   ├── ranking_service.py
│   │   │   │   ├── analytics_service.py
│   │   │   │   └── feedback_service.py
│   │   │   └── auth_service.py
│   │   ├── ai/                      # AI/LLM layer
│   │   │   ├── __init__.py
│   │   │   ├── llm_client.py        # LLM client wrapper
│   │   │   ├── grading_chain.py    # Langchain grading chain
│   │   │   ├── prompts.py           # Prompt templates
│   │   │   ├── evaluators.py        # Scoring evaluators
│   │   │   └── consistency.py      # Consistency validation
│   │   ├── models/                  # Database models
│   │   │   ├── medical_prep/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── medical_test.py
│   │   │   │   ├── medical_scenario.py
│   │   │   │   ├── user_response.py
│   │   │   │   ├── grading_result.py
│   │   │   │   └── user_ranking.py
│   │   │   ├── user.py
│   │   │   └── base.py              # Base model
│   │   ├── repositories/            # Data access layer
│   │   │   ├── medical_prep/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── test_repository.py
│   │   │   │   ├── scenario_repository.py
│   │   │   │   ├── response_repository.py
│   │   │   │   └── ranking_repository.py
│   │   │   └── user_repository.py
│   │   ├── schemas/                 # Pydantic schemas
│   │   │   ├── medical_prep/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── test_schemas.py
│   │   │   │   ├── response_schemas.py
│   │   │   │   ├── grading_schemas.py
│   │   │   │   └── ranking_schemas.py
│   │   │   ├── user_schemas.py
│   │   │   └── common.py            # Common schemas
│   │   ├── utils/                   # Utilities
│   │   │   ├── __init__.py
│   │   │   ├── security.py          # Auth utilities
│   │   │   ├── validators.py
│   │   │   ├── formatters.py
│   │   │   └── constants.py
│   │   ├── core/                    # Core configuration
│   │   │   ├── __init__.py
│   │   │   ├── config.py            # Settings
│   │   │   ├── database.py          # MongoDB connection
│   │   │   ├── qdrant_client.py    # Qdrant connection
│   │   │   ├── redis_client.py     # Redis connection
│   │   │   └── security.py          # Security config
│   │   ├── middleware/              # Middleware
│   │   │   ├── __init__.py
│   │   │   ├── auth.py              # Auth middleware
│   │   │   ├── cors.py              # CORS middleware
│   │   │   ├── error_handler.py     # Error handling
│   │   │   └── logging.py           # Request logging
│   │   └── main.py                  # FastAPI app entry
│   ├── tests/                       # Tests
│   │   ├── unit/
│   │   ├── integration/
│   │   └── fixtures/
│   ├── scripts/                     # Utility scripts
│   │   ├── seed_data.py            # Seed database
│   │   └── migrate.py               # Migration scripts
│   ├── .env
│   ├── .env.example
│   ├── requirements.txt
│   ├── pyproject.toml
│   └── Dockerfile
│
├── shared/                          # Shared types/utilities
│   └── types/                       # Shared TypeScript/Python types
│
├── docker-compose.yml               # Docker compose for local dev
├── .gitignore
├── README.md
└── package.json                     # Root package.json (workspace)
```

---

## Dependencies and Configuration

### Frontend Dependencies (Next.js)

#### Core Dependencies
```json
{
  "dependencies": {
    "next": "^14.0.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "typescript": "^5.2.0",
    "axios": "^1.6.0",
    "zustand": "^4.4.0",
    "@tanstack/react-query": "^5.0.0",  // Optional: for data fetching
    "date-fns": "^2.30.0",              // Date utilities
    "react-hook-form": "^7.48.0",      // Form management
    "zod": "^3.22.0",                   // Schema validation
    "recharts": "^2.8.0"                // Charts for analytics
  },
  "devDependencies": {
    "@types/node": "^20.9.0",
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "tailwindcss": "^3.3.0",
    "postcss": "^8.4.0",
    "autoprefixer": "^10.4.0",
    "eslint": "^8.52.0",
    "eslint-config-next": "^14.0.0",
    "@tailwindcss/forms": "^0.5.7"
  }
}
```

#### shadcn/ui Components Needed
- Button
- Card
- Input
- Textarea
- Select
- Table
- Dialog
- Toast/Alert
- Badge
- Tabs
- Progress
- Skeleton
- Separator
- Label

### Backend Dependencies (FastAPI)

#### Core Dependencies
```
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
pydantic-settings==2.1.0
python-multipart==0.0.6
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-dotenv==1.0.0
```

#### Database Dependencies
```
motor==3.3.2              # Async MongoDB driver
beanie==1.23.0            # ODM for MongoDB (optional, can use Motor directly)
pymongo==4.6.0            # MongoDB driver
qdrant-client==1.7.0      # Qdrant vector DB client
redis==5.0.0              # Redis client
```

#### AI/LLM Dependencies
```
langchain==0.1.0
langchain-openai==0.0.2   # OpenAI integration
langchain-anthropic==0.0.1 # Anthropic/Claude integration
openai==1.3.0
anthropic==0.7.0
tiktoken==0.5.0           # Token counting
```

#### Utilities
```
httpx==0.25.0             # HTTP client
celery==5.3.4             # Async task queue
celery-redis==5.3.4       # Celery Redis broker
python-dateutil==2.8.2
pytz==2023.3
```

#### Development Dependencies
```
pytest==7.4.3
pytest-asyncio==0.21.1
httpx==0.25.0             # For testing FastAPI
black==23.11.0
flake8==6.1.0
mypy==1.7.0
```

### Environment Variables

#### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_APP_NAME=Medical Prep Platform
NEXT_PUBLIC_ENV=development
```

#### Backend (.env)
```env
# App
APP_NAME=Medical Prep Platform
ENVIRONMENT=development
DEBUG=true
API_V1_STR=/api/v1

# Server
SERVER_HOST=0.0.0.0
SERVER_PORT=8000

# Database
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=medical_prep_db

# Qdrant
QDRANT_URL=http://localhost:6333
QDRANT_COLLECTION_NAME=medical_knowledge

# Redis
REDIS_URL=redis://localhost:6379

# Security
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# LLM APIs
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key
LLM_MODEL=gpt-4
LLM_VALIDATION_MODEL=gpt-3.5-turbo

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:3000"]

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

---

## Base Implementation Tasks

### Phase 0: Project Scaffolding (Week 0)

#### Task 0.1: Initialize Project Structure
**Priority**: P0  
**Estimate**: 4 hours

**Subtasks**:
- [ ] Create root project directory structure
- [ ] Initialize Next.js project (`npx create-next-app@latest client`)
- [ ] Initialize FastAPI project structure
- [ ] Create Docker setup (docker-compose.yml)
- [ ] Set up .gitignore files
- [ ] Create README.md with setup instructions

**Acceptance Criteria**:
- [ ] All directories created
- [ ] Next.js project initialized
- [ ] FastAPI structure ready
- [ ] Docker compose configured
- [ ] Git repository initialized

**Files to Create**:
- `docker-compose.yml`
- `README.md`
- `.gitignore`
- `client/package.json` (initialized)
- `server/requirements.txt`

---

#### Task 0.2: Configure Frontend Base
**Priority**: P0  
**Estimate**: 6 hours

**Subtasks**:
- [ ] Install core dependencies (axios, zustand)
- [ ] Set up Tailwind CSS
- [ ] Install and configure shadcn/ui
- [ ] Configure TypeScript
- [ ] Set up environment variables
- [ ] Create base layout components
- [ ] Set up API client structure

**Acceptance Criteria**:
- [ ] Tailwind CSS working
- [ ] shadcn/ui components accessible
- [ ] TypeScript compilation works
- [ ] Environment variables loaded
- [ ] Base layout renders

**Files to Create**:
- `client/tailwind.config.ts`
- `client/tsconfig.json`
- `client/lib/api/client.ts`
- `client/app/layout.tsx`
- `client/components/layout/Header.tsx`

---

#### Task 0.3: Configure Backend Base
**Priority**: P0  
**Estimate**: 6 hours

**Subtasks**:
- [ ] Install core FastAPI dependencies
- [ ] Set up MongoDB connection (Motor/Beanie)
- [ ] Set up Qdrant client (optional initially)
- [ ] Set up Redis client
- [ ] Configure Pydantic settings
- [ ] Create base FastAPI app
- [ ] Set up CORS middleware
- [ ] Set up error handling middleware
- [ ] Configure logging

**Acceptance Criteria**:
- [ ] FastAPI app starts successfully
- [ ] MongoDB connection works
- [ ] Redis connection works
- [ ] CORS configured correctly
- [ ] Error handling works
- [ ] Logging functional

**Files to Create**:
- `server/app/main.py`
- `server/app/core/config.py`
- `server/app/core/database.py`
- `server/app/core/qdrant_client.py`
- `server/app/core/redis_client.py`
- `server/app/middleware/cors.py`
- `server/app/middleware/error_handler.py`

---

#### Task 0.4: Database Schema Design
**Priority**: P0  
**Estimate**: 8 hours

**Subtasks**:
- [ ] Design MongoDB collections structure
- [ ] Create User model
- [ ] Create MedicalTest model
- [ ] Create MedicalScenario model
- [ ] Create UserResponse model
- [ ] Create GradingResult model
- [ ] Create UserRanking model
- [ ] Define indexes
- [ ] Create base repository pattern

**Acceptance Criteria**:
- [ ] All models defined
- [ ] Indexes created
- [ ] Models validate correctly
- [ ] Repository pattern implemented

**Files to Create**:
- `server/app/models/user.py`
- `server/app/models/medical_prep/medical_test.py`
- `server/app/models/medical_prep/medical_scenario.py`
- `server/app/models/medical_prep/user_response.py`
- `server/app/models/medical_prep/grading_result.py`
- `server/app/models/medical_prep/user_ranking.py`
- `server/app/models/base.py`

---

#### Task 0.5: Authentication System
**Priority**: P0  
**Estimate**: 8 hours

**Subtasks**:
- [ ] Implement JWT token generation
- [ ] Create authentication routes (login, register)
- [ ] Create authentication middleware
- [ ] Create user service
- [ ] Set up password hashing
- [ ] Create auth schemas
- [ ] Test authentication flow

**Acceptance Criteria**:
- [ ] Users can register
- [ ] Users can login
- [ ] JWT tokens generated correctly
- [ ] Protected routes work
- [ ] Password hashing secure

**Files to Create**:
- `server/app/api/routes/auth.py`
- `server/app/services/auth_service.py`
- `server/app/schemas/user_schemas.py`
- `server/app/middleware/auth.py`
- `server/app/utils/security.py`
- `client/store/authStore.ts`
- `client/hooks/useAuth.ts`

---

#### Task 0.6: Basic API Structure
**Priority**: P0  
**Estimate**: 6 hours

**Subtasks**:
- [ ] Create API route structure
- [ ] Set up route dependencies
- [ ] Create base schemas
- [ ] Create API error responses
- [ ] Set up API versioning
- [ ] Create health check endpoint

**Acceptance Criteria**:
- [ ] API routes accessible
- [ ] Dependencies injected correctly
- [ ] Error responses consistent
- [ ] Health check works

**Files to Create**:
- `server/app/api/routes/medical_prep/__init__.py`
- `server/app/api/dependencies.py`
- `server/app/schemas/common.py`

---

#### Task 0.7: Docker Setup
**Priority**: P0  
**Estimate**: 4 hours

**Subtasks**:
- [ ] Create Dockerfile for backend
- [ ] Create Dockerfile for frontend
- [ ] Create docker-compose.yml
- [ ] Configure MongoDB container
- [ ] Configure Redis container
- [ ] Configure Qdrant container (optional)
- [ ] Test full stack locally

**Acceptance Criteria**:
- [ ] All services start with docker-compose
- [ ] Services communicate correctly
- [ ] Data persists in volumes
- [ ] Development workflow smooth

**Files to Create**:
- `docker-compose.yml`
- `server/Dockerfile`
- `client/Dockerfile`

---

#### Task 0.8: Development Environment
**Priority**: P0  
**Estimate**: 4 hours

**Subtasks**:
- [ ] Set up development scripts
- [ ] Configure hot reload for backend
- [ ] Configure hot reload for frontend
- [ ] Create seed data scripts
- [ ] Set up pre-commit hooks (optional)
- [ ] Document development workflow

**Acceptance Criteria**:
- [ ] Hot reload works for both services
- [ ] Seed data loads correctly
- [ ] Development workflow documented

**Files to Create**:
- `server/scripts/seed_data.py`
- `Makefile` (or npm scripts)

---

### Critical Path for Base Implementation

The following tasks must be completed in order:

```
0.1 (Structure) → 0.2 (Frontend Base) → 0.3 (Backend Base)
                                    ↓
0.4 (Database) ← 0.3 (Backend Base)
                                    ↓
0.5 (Auth) ← 0.4 (Database)
                                    ↓
0.6 (API Structure) ← 0.5 (Auth)
                                    ↓
0.7 (Docker) ← All above
                                    ↓
0.8 (Dev Environment) ← 0.7 (Docker)
```

---

## Next Steps After Scaffolding

Once base scaffolding is complete, proceed with:

1. **Phase 1: Foundation Setup** (from implementation roadmap)
   - Test Management API endpoints
   - Basic Frontend pages
   - Response submission system

2. **Phase 2: AI Grading Engine**
   - Langchain integration
   - LLM client setup
   - Grading service implementation

3. **Phase 3: Ranking & Analytics**
   - Ranking calculations
   - Analytics services
   - Dashboard UI

---

## Estimated Time for Base Scaffolding

**Total Estimate**: ~46 hours (~6 days for a single developer)

- Task 0.1: 4 hours
- Task 0.2: 6 hours
- Task 0.3: 6 hours
- Task 0.4: 8 hours
- Task 0.5: 8 hours
- Task 0.6: 6 hours
- Task 0.7: 4 hours
- Task 0.8: 4 hours

**With team of 2-3 developers**: Can be completed in 2-3 days

---

**Document Status**: Ready for Implementation  
**Next Steps**: Begin with Task 0.1 - Initialize Project Structure

