# Oral Boards Simulation - Implementation Plan

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Ready to Start  
**Based on:** Architecture.md + Confirmed Decisions

---

## Table of Contents

1. [Overview](#overview)
2. [Current State Analysis](#current-state-analysis)
3. [Migration Strategy](#migration-strategy)
4. [Implementation Phases](#implementation-phases)
5. [Code Changes Required](#code-changes-required)
6. [File Structure](#file-structure)
7. [Step-by-Step Guide](#step-by-step-guide)

---

## Overview

### Confirmed Decisions

✅ **Product Model**: Oral Boards Simulation (examiner-candidate dialogue)  
✅ **Case Structure**: One case = one complete simulation  
✅ **Turn Limit**: Hard stop at 18 turns with warning at 15  
✅ **Information Disclosure**: Hybrid (keyword matching + LLM intent detection)  
✅ **Phase Transitions**: Hybrid (explicit buttons + NLP detection)  
✅ **LLM Model**: Gemini Flash 2.5 (via LangChain for easy switching)  
✅ **Evaluation**: Batch (after case completion)  
✅ **Session**: No pause/resume (time-boxed)

### Implementation Approach

**Strategy**: Build new oral boards system alongside existing test-taking system, then migrate

**Rationale**:
- Existing test-taking system may still be needed
- Allows gradual migration
- Reduces risk of breaking existing functionality
- Can run both systems in parallel during transition

---

## Current State Analysis

### What Exists (Traditional Test-Taking)

**Backend**:
- ✅ `MedicalTest` model (test with multiple scenarios)
- ✅ `MedicalScenario` model (individual scenario with patient info, clinical data)
- ✅ `TestService` and `ScenarioService` (CRUD operations)
- ✅ API routes: `/api/v1/medical-prep/tests` and `/api/v1/medical-prep/scenarios`
- ✅ Pydantic schemas for tests and scenarios
- ✅ Authentication and RBAC (can be reused)

**Frontend**:
- ✅ Test browsing page (`/medical-prep/tests`)
- ✅ Test detail page (`/medical-prep/tests/[id]`)
- ✅ Test taking interface (`/medical-prep/tests/[id]/take`)
- ✅ Test management pages (`/medical-prep/manage`)
- ✅ TypeScript types for `MedicalTest` and `MedicalScenario`
- ✅ API client functions
- ✅ Zustand stores (testStore)

### What Needs to Change

**Backend**:
- ❌ Replace `MedicalTest` → `Case` model
- ❌ Replace `MedicalScenario` → `Phase` model
- ❌ Add `Session` model (dialogue tracking)
- ❌ Add `TurnLog` model (individual exchanges)
- ❌ Add `ScoreReport` model (evaluation results)
- ❌ Create new services: `DialogueService`, `ExaminerService`, `EvaluationService`
- ❌ Create new API routes: `/api/v1/medical-prep/cases`, `/api/v1/medical-prep/sessions`, `/api/v1/medical-prep/dialogue`
- ❌ Add LangChain integration for LLM calls
- ❌ Add information disclosure parser
- ❌ Add phase state machine
- ❌ Add heuristic evaluation engine

**Frontend**:
- ❌ Replace test browsing → case browsing
- ❌ Replace test taking → dialogue interface
- ❌ Add dialogue UI components (chat interface)
- ❌ Add phase indicator
- ❌ Add turn counter
- ❌ Add information disclosure panel
- ❌ Add results display with safety gates
- ❌ Update TypeScript types

---

## Migration Strategy

### Phase 1: Parallel Development (Recommended)

**Approach**: Build new oral boards system alongside existing system

**Benefits**:
- No breaking changes to existing code
- Can test new system independently
- Gradual migration path
- Can deprecate old system later

**Implementation**:
1. Create new models (`Case`, `Phase`, `Session`) in separate files
2. Create new services in separate directories
3. Create new API routes with different paths (`/cases` vs `/tests`)
4. Create new frontend pages (`/cases` vs `/tests`)
5. Both systems coexist

### Phase 2: Data Migration (If Needed)

**If migrating existing data**:
- Create migration script to convert `MedicalTest` → `Case`
- Convert `MedicalScenario` data → `Phase` data
- Map old test structure to new case structure

**If starting fresh**:
- Keep old system for reference
- Build new cases from scratch

---

## Implementation Phases

### Phase 1: Foundation & LLM Setup (Week 1)

**Goal**: Set up LangChain integration and create core models

**Backend Tasks**:
- [ ] Install dependencies: `langchain`, `langchain-google-genai`, `google-generativeai`
- [ ] Create LangChain service abstraction (`server/app/services/llm/llm_service.py`)
- [ ] Configure Gemini Flash 2.5 via LangChain
- [ ] Create `Case` model (`server/app/models/medical_prep/case.py`)
- [ ] Create `Phase` model (`server/app/models/medical_prep/phase.py`)
- [ ] Create `Session` model (`server/app/models/medical_prep/session.py`)
- [ ] Create `TurnLog` model (`server/app/models/medical_prep/turn_log.py`)
- [ ] Create `ScoreReport` model (`server/app/models/medical_prep/score_report.py`)
- [ ] Create Pydantic schemas for new models

**Deliverable**: Core models ready, LLM service configured

---

### Phase 2: Case Management (Week 1-2)

**Goal**: Basic case CRUD operations

**Backend Tasks**:
- [ ] Create `CaseService` (`server/app/services/medical_prep/case_service.py`)
- [ ] Create `PhaseService` (`server/app/services/medical_prep/phase_service.py`)
- [ ] Create API routes (`server/app/api/routes/medical_prep/cases.py`)
- [ ] Implement: `POST /api/v1/medical-prep/cases` (create)
- [ ] Implement: `GET /api/v1/medical-prep/cases` (list with filters)
- [ ] Implement: `GET /api/v1/medical-prep/cases/{id}` (get details)
- [ ] Implement: `PUT /api/v1/medical-prep/cases/{id}` (update)
- [ ] Implement: `DELETE /api/v1/medical-prep/cases/{id}` (delete)

**Frontend Tasks**:
- [ ] Create case browsing page (`client/app/medical-prep/cases/page.tsx`)
- [ ] Create case detail page (`client/app/medical-prep/cases/[id]/page.tsx`)
- [ ] Create `CaseCard` component
- [ ] Create `CaseFilters` component
- [ ] Update TypeScript types (`client/types/medical-prep.ts`)
- [ ] Create API client (`client/lib/api/medical-prep/cases.ts`)
- [ ] Create Zustand store (`client/store/caseStore.ts`)

**Deliverable**: Users can browse and view cases

---

### Phase 3: Session Management (Week 2)

**Goal**: Start and manage simulation sessions

**Backend Tasks**:
- [ ] Create `SessionService` (`server/app/services/medical_prep/session_service.py`)
- [ ] Create API routes (`server/app/api/routes/medical_prep/sessions.py`)
- [ ] Implement: `POST /api/v1/medical-prep/cases/{case_id}/start` (start session)
- [ ] Implement: `GET /api/v1/medical-prep/sessions/{session_id}` (get session)
- [ ] Implement: `GET /api/v1/medical-prep/sessions/{session_id}/dialogue` (get dialogue history)
- [ ] Add turn limit enforcement (warning at 15, hard stop at 18)
- [ ] Add session timeout handling

**Frontend Tasks**:
- [ ] Create session store (`client/store/sessionStore.ts`)
- [ ] Add "Start Case" button on case detail page
- [ ] Create session initialization logic
- [ ] Add turn counter component
- [ ] Add timer component

**Deliverable**: Users can start simulation sessions

---

### Phase 4: Dialogue System Core (Week 2-3)

**Goal**: Basic examiner-candidate dialogue

**Backend Tasks**:
- [ ] Create `ExaminerService` using LangChain (`server/app/services/medical_prep/examiner_service.py`)
- [ ] Create `DialogueService` (`server/app/services/medical_prep/dialogue_service.py`)
- [ ] Create phase state machine (`server/app/utils/medical_prep/phase_state_machine.py`)
- [ ] Create API route: `POST /api/v1/medical-prep/sessions/{session_id}/dialogue` (send message)
- [ ] Implement examiner prompt generation
- [ ] Implement basic phase progression
- [ ] Add turn counting and limit enforcement

**Frontend Tasks**:
- [ ] Create dialogue interface page (`client/app/medical-prep/cases/[id]/simulate/page.tsx`)
- [ ] Create `DialogueInterface` component
- [ ] Create `ExaminerPanel` component (display examiner messages)
- [ ] Create `CandidateInput` component (candidate message input)
- [ ] Create `PhaseIndicator` component
- [ ] Create `TurnCounter` component
- [ ] Implement message sending and receiving

**Deliverable**: Users can have basic dialogue with examiner

---

### Phase 5: Information Disclosure (Week 3)

**Goal**: Dynamic information disclosure system

**Backend Tasks**:
- [ ] Create `DisclosureParser` (`server/app/utils/medical_prep/disclosure_parser.py`)
- [ ] Implement keyword matching for common requests
- [ ] Implement LLM intent detection (via LangChain) for complex requests
- [ ] Create `DisclosureService` (`server/app/services/medical_prep/disclosure_service.py`)
- [ ] Create API route: `POST /api/v1/medical-prep/sessions/{session_id}/request-info`
- [ ] Implement phase-based disclosure rules
- [ ] Track disclosed information in session

**Frontend Tasks**:
- [ ] Create `InformationPanel` component
- [ ] Add information request UI (buttons or natural language)
- [ ] Display disclosed information (HPI, PE, Labs, Imaging, etc.)
- [ ] Update dialogue interface to show information requests/responses

**Deliverable**: Users can request and receive information dynamically

---

### Phase 6: Phase Transitions (Week 3)

**Goal**: Phase progression with hybrid detection

**Backend Tasks**:
- [ ] Enhance phase state machine with transition detection
- [ ] Create `PhaseTransitionDetector` (`server/app/utils/medical_prep/phase_transition_detector.py`)
- [ ] Implement explicit signal detection (button clicks)
- [ ] Implement NLP detection (via LangChain) for natural language
- [ ] Create API route: `POST /api/v1/medical-prep/sessions/{session_id}/transition`
- [ ] Add phase transition validation
- [ ] Update examiner prompts for phase transitions

**Frontend Tasks**:
- [ ] Add "Next Phase" buttons
- [ ] Add phase-specific transition buttons
- [ ] Implement NLP detection for natural language transitions
- [ ] Update phase indicator to show current phase
- [ ] Add phase transition animations/feedback

**Deliverable**: Users can progress through phases naturally

---

### Phase 7: Evaluation System (Week 4)

**Goal**: Dual evaluation (heuristic + LLM judge)

**Backend Tasks**:
- [ ] Create `HeuristicCheck` model (`server/app/models/medical_prep/heuristic_check.py`)
- [ ] Create `HeuristicEvaluationService` (`server/app/services/medical_prep/heuristic_evaluation_service.py`)
- [ ] Create `LLMEvaluationService` using LangChain (`server/app/services/medical_prep/llm_evaluation_service.py`)
- [ ] Create `SafetyGateService` (`server/app/services/medical_prep/safety_gate_service.py`)
- [ ] Create `ScoringService` (`server/app/services/medical_prep/scoring_service.py`)
- [ ] Create API route: `POST /api/v1/medical-prep/sessions/{session_id}/evaluate`
- [ ] Create API route: `GET /api/v1/medical-prep/sessions/{session_id}/results`
- [ ] Implement batch evaluation after case completion
- [ ] Implement heuristic pattern matching
- [ ] Implement LLM judge evaluation
- [ ] Implement safety gate checks
- [ ] Generate score reports

**Frontend Tasks**:
- [ ] Create results page (`client/app/medical-prep/cases/[id]/results/page.tsx`)
- [ ] Create `ResultsDisplay` component
- [ ] Create `ScoreBreakdown` component
- [ ] Create `SafetyGatesDisplay` component
- [ ] Create `FeedbackDisplay` component
- [ ] Add "Evaluating..." state during evaluation
- [ ] Display evaluation results

**Deliverable**: Users receive comprehensive evaluation results

---

### Phase 8: Case Creation (Week 4-5)

**Goal**: Educators can create cases

**Backend Tasks**:
- [ ] Create case creation API endpoints
- [ ] Create phase builder API
- [ ] Create heuristic check builder API
- [ ] Create rubric configurator API
- [ ] Add validation for case completeness
- [ ] Add template support for common checks

**Frontend Tasks**:
- [ ] Create case creation page (`client/app/medical-prep/manage/cases/create/page.tsx`)
- [ ] Create `CaseBuilder` component
- [ ] Create `PhaseBuilder` component
- [ ] Create `HeuristicCheckBuilder` component
- [ ] Create `RubricConfigurator` component
- [ ] Create `DisclosureDataEditor` component
- [ ] Add form validation
- [ ] Add save/draft functionality

**Deliverable**: Educators can create cases with all phases

---

### Phase 9: Polish & Testing (Week 5-6)

**Goal**: Production-ready POC

**Tasks**:
- [ ] Error handling and validation
- [ ] Loading states and UX improvements
- [ ] Unit tests for services
- [ ] Integration tests for API routes
- [ ] Frontend component tests
- [ ] Performance optimization
- [ ] Security review
- [ ] Documentation updates

**Deliverable**: Production-ready POC

---

## Code Changes Required

### Backend File Structure

```
server/app/
├── models/medical_prep/
│   ├── case.py                    # NEW: Case model
│   ├── phase.py                   # NEW: Phase model
│   ├── session.py                 # NEW: Session model
│   ├── turn_log.py                # NEW: TurnLog model
│   ├── score_report.py            # NEW: ScoreReport model
│   ├── heuristic_check.py         # NEW: HeuristicCheck model
│   ├── medical_test.py            # KEEP: Existing (for reference/migration)
│   └── medical_scenario.py        # KEEP: Existing (for reference/migration)
│
├── services/
│   ├── llm/
│   │   └── llm_service.py         # NEW: LangChain abstraction
│   └── medical_prep/
│       ├── case_service.py         # NEW: Case CRUD
│       ├── phase_service.py        # NEW: Phase management
│       ├── session_service.py     # NEW: Session management
│       ├── dialogue_service.py    # NEW: Dialogue orchestration
│       ├── examiner_service.py    # NEW: Examiner LLM integration
│       ├── disclosure_service.py  # NEW: Information disclosure
│       ├── heuristic_evaluation_service.py  # NEW: Heuristic checks
│       ├── llm_evaluation_service.py        # NEW: LLM judge
│       ├── safety_gate_service.py # NEW: Safety gate checks
│       ├── scoring_service.py     # NEW: Score calculation
│       ├── test_service.py        # KEEP: Existing
│       └── scenario_service.py    # KEEP: Existing
│
├── api/routes/medical_prep/
│   ├── cases.py                   # NEW: Case management routes
│   ├── sessions.py                # NEW: Session routes
│   ├── dialogue.py                 # NEW: Dialogue routes
│   ├── disclosure.py               # NEW: Information disclosure routes
│   ├── evaluation.py              # NEW: Evaluation routes
│   ├── results.py                  # NEW: Results routes
│   ├── tests.py                    # KEEP: Existing
│   └── scenarios.py                # KEEP: Existing
│
├── schemas/medical_prep/
│   ├── case_schemas.py             # NEW: Case Pydantic schemas
│   ├── phase_schemas.py            # NEW: Phase schemas
│   ├── session_schemas.py           # NEW: Session schemas
│   ├── dialogue_schemas.py         # NEW: Dialogue schemas
│   ├── evaluation_schemas.py       # NEW: Evaluation schemas
│   ├── score_report_schemas.py     # NEW: Score report schemas
│   ├── test_schemas.py             # KEEP: Existing
│   └── scenario_schemas.py         # KEEP: Existing
│
└── utils/medical_prep/
    ├── phase_state_machine.py      # NEW: Phase state machine
    ├── disclosure_parser.py         # NEW: Information request parser
    ├── phase_transition_detector.py # NEW: Phase transition detection
    ├── heuristic_engine.py         # NEW: Heuristic check engine
    └── llm_prompts.py              # NEW: LLM prompt templates
```

### Frontend File Structure

```
client/
├── app/medical-prep/
│   ├── cases/                      # NEW: Case browsing
│   │   ├── page.tsx                # Case list
│   │   └── [id]/
│   │       ├── page.tsx            # Case details
│   │       ├── simulate/
│   │       │   └── page.tsx        # Dialogue interface
│   │       └── results/
│   │           └── page.tsx        # Results display
│   ├── tests/                      # KEEP: Existing test-taking
│   └── manage/
│       └── cases/                  # NEW: Case management
│           ├── page.tsx            # Case list
│           ├── create/
│           │   └── page.tsx        # Create case
│           └── [id]/
│               └── edit/
│                   └── page.tsx    # Edit case
│
├── components/medical-prep/
│   ├── CaseCard.tsx                # NEW: Case display
│   ├── CaseFilters.tsx             # NEW: Case filtering
│   ├── DialogueInterface.tsx       # NEW: Main dialogue UI
│   ├── ExaminerPanel.tsx           # NEW: Examiner messages
│   ├── CandidateInput.tsx          # NEW: Candidate input
│   ├── InformationPanel.tsx        # NEW: Disclosed information
│   ├── PhaseIndicator.tsx           # NEW: Phase progress
│   ├── TurnCounter.tsx              # NEW: Turn tracking
│   ├── Timer.tsx                   # NEW: Phase timer
│   ├── ResultsDisplay.tsx          # NEW: Results with safety gates
│   ├── CaseBuilder.tsx             # NEW: Case creation
│   ├── PhaseBuilder.tsx            # NEW: Phase configuration
│   ├── HeuristicCheckBuilder.tsx   # NEW: Heuristic check editor
│   ├── RubricConfigurator.tsx      # NEW: Rubric weight editor
│   ├── TestCard.tsx                # KEEP: Existing
│   └── TestFilters.tsx             # KEEP: Existing
│
├── store/
│   ├── caseStore.ts                # NEW: Case state
│   ├── sessionStore.ts             # NEW: Session state
│   ├── disclosureStore.ts          # NEW: Disclosed information
│   └── testStore.ts                # KEEP: Existing
│
├── lib/api/medical-prep/
│   ├── cases.ts                    # NEW: Case API client
│   ├── sessions.ts                 # NEW: Session API client
│   ├── dialogue.ts                 # NEW: Dialogue API client
│   └── tests.ts                    # KEEP: Existing
│
└── types/medical-prep.ts           # UPDATE: Add Case, Phase, Session types
```

---

## Step-by-Step Guide

### Step 1: Setup LangChain & Dependencies

```bash
# Install dependencies
cd server
pip install langchain langchain-google-genai google-generativeai

# Update requirements.txt
```

**Create**: `server/app/services/llm/llm_service.py`
- LangChain abstraction for LLM calls
- Support for Gemini Flash 2.5
- Easy model switching via config

---

### Step 2: Create Core Models

**Create**: `server/app/models/medical_prep/case.py`
- Case model with phases, rubric, golden responses
- MongoDB indexes
- from_dict/to_dict methods

**Create**: `server/app/models/medical_prep/phase.py`
- Phase model with disclosures, rules
- Phase state definitions

**Create**: `server/app/models/medical_prep/session.py`
- Session model tracking dialogue, phase, turns
- Turn limit enforcement

**Create**: `server/app/models/medical_prep/turn_log.py`
- TurnLog model for individual exchanges

**Create**: `server/app/models/medical_prep/score_report.py`
- ScoreReport model with safety gates, feedback

---

### Step 3: Create LangChain Service

**Create**: `server/app/services/llm/llm_service.py`
```python
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage, AIMessage

class LLMService:
    """LangChain-based LLM service for easy model switching"""
    
    def __init__(self, model_name: str = "gemini-2.0-flash-exp"):
        self.llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=0.2,
            google_api_key=settings.GOOGLE_API_KEY
        )
    
    async def generate_examiner_response(self, prompt: str, context: dict) -> str:
        """Generate examiner response"""
        # Implementation
    
    async def evaluate_candidate(self, dialogue_history: list, rubric: dict) -> dict:
        """Evaluate candidate performance"""
        # Implementation
```

---

### Step 4: Create Case Management

**Create**: `server/app/services/medical_prep/case_service.py`
- CRUD operations for cases
- Similar to existing TestService but for Case model

**Create**: `server/app/api/routes/medical_prep/cases.py`
- REST API routes for case management
- Similar to existing tests.py but for cases

**Create**: Frontend case browsing
- Update `/medical-prep/cases` page
- Create CaseCard and CaseFilters components

---

### Step 5: Create Session Management

**Create**: `server/app/services/medical_prep/session_service.py`
- Start session
- Track session state
- Enforce turn limits

**Create**: `server/app/api/routes/medical_prep/sessions.py`
- Start session endpoint
- Get session endpoint
- Get dialogue history endpoint

---

### Step 6: Create Dialogue System

**Create**: `server/app/services/medical_prep/examiner_service.py`
- Use LLMService to generate examiner responses
- Phase-aware prompt generation

**Create**: `server/app/services/medical_prep/dialogue_service.py`
- Orchestrate dialogue flow
- Handle turn counting
- Manage phase transitions

**Create**: `server/app/api/routes/medical_prep/dialogue.py`
- Send message endpoint
- Handle information requests
- Handle phase transitions

**Create**: Frontend dialogue interface
- Chat UI components
- Message sending/receiving
- Phase and turn indicators

---

### Step 7: Add Information Disclosure

**Create**: `server/app/utils/medical_prep/disclosure_parser.py`
- Keyword matching
- LLM intent detection (via LangChain)

**Create**: `server/app/services/medical_prep/disclosure_service.py`
- Manage information disclosure
- Phase-based rules

**Create**: Frontend information panel
- Display disclosed information
- Request information UI

---

### Step 8: Add Phase Transitions

**Create**: `server/app/utils/medical_prep/phase_state_machine.py`
- Phase state machine
- Transition validation

**Create**: `server/app/utils/medical_prep/phase_transition_detector.py`
- Explicit signal detection
- NLP detection (via LangChain)

**Update**: Frontend dialogue interface
- Add phase transition buttons
- Add NLP detection

---

### Step 9: Add Evaluation System

**Create**: `server/app/services/medical_prep/heuristic_evaluation_service.py`
- Pattern matching engine
- Heuristic check execution

**Create**: `server/app/services/medical_prep/llm_evaluation_service.py`
- LLM judge using LangChain
- Domain evaluation
- Score calculation

**Create**: `server/app/services/medical_prep/safety_gate_service.py`
- Hard safety gate checks
- Pass/fail validation

**Create**: Frontend results display
- Score breakdown
- Safety gates display
- Feedback display

---

### Step 10: Add Case Creation

**Create**: Backend case creation APIs
- Phase builder
- Heuristic check builder
- Rubric configurator

**Create**: Frontend case creation UI
- Case builder form
- Phase builder
- Heuristic check editor

---

## Key Implementation Notes

### LangChain Integration

**Why LangChain?**
- Model-agnostic abstraction
- Easy to switch models (Gemini → GPT-4 → Claude)
- Consistent interface for all LLM calls
- Built-in prompt management

**Implementation Pattern**:
```python
# All LLM calls go through LangChain service
from app.services.llm.llm_service import LLMService

llm_service = LLMService(model_name="gemini-2.0-flash-exp")

# Examiner responses
response = await llm_service.generate_examiner_response(prompt, context)

# Evaluation
scores = await llm_service.evaluate_candidate(dialogue, rubric)

# Intent detection
intent = await llm_service.detect_intent(message, options)
```

### Model Switching

**Configuration** (`.env`):
```bash
LLM_MODEL=gemini-2.0-flash-exp  # Can change to gpt-4, claude-3-5-sonnet, etc.
LLM_PROVIDER=google  # google, openai, anthropic
```

**Code**:
```python
# LLMService automatically uses configured model
# No code changes needed to switch models
```

### Migration from Existing System

**Option 1: Parallel Systems** (Recommended)
- Keep existing `/tests` routes
- Add new `/cases` routes
- Both systems coexist
- Gradual migration

**Option 2: Direct Replacement**
- Replace `MedicalTest` → `Case`
- Replace `MedicalScenario` → `Phase`
- Update all references
- More disruptive but cleaner

---

## Next Steps

1. **Review this plan** with team
2. **Set up LangChain** and Gemini Flash 2.5
3. **Start Phase 1**: Create core models
4. **Iterate**: Build incrementally, test frequently
5. **Document**: Update as you go

---

**Document Status**: Ready for Implementation  
**Next Action**: Start Phase 1 - Foundation & LLM Setup

