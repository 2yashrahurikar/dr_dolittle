# Oral Boards Simulation - Implementation Checklist

**Version:** 1.0  
**Status:** Ready to Start

---

## Phase 1: Foundation & LLM Setup (Week 1)

### Backend Tasks

#### 1.1 Install Dependencies
- [ ] Install `langchain`
- [ ] Install `langchain-google-genai`
- [ ] Install `google-generativeai`
- [ ] Update `requirements.txt`

#### 1.2 LangChain Service
- [ ] Create `server/app/services/llm/llm_service.py`
  - LangChain abstraction for model switching
  - Gemini Flash 2.5 integration
  - Configurable model selection

#### 1.3 Core Models
- [ ] Create `server/app/models/medical_prep/case.py` (Case model)
- [ ] Create `server/app/models/medical_prep/phase.py` (Phase model)
- [ ] Create `server/app/models/medical_prep/session.py` (Session model)
- [ ] Create `server/app/models/medical_prep/turn_log.py` (TurnLog model)
- [ ] Create `server/app/models/medical_prep/score_report.py` (ScoreReport model)
- [ ] Create `server/app/models/medical_prep/heuristic_check.py` (HeuristicCheck model)

#### 1.4 Pydantic Schemas
- [ ] Create `server/app/schemas/medical_prep/case_schemas.py`
- [ ] Create `server/app/schemas/medical_prep/phase_schemas.py`
- [ ] Create `server/app/schemas/medical_prep/session_schemas.py`
- [ ] Create `server/app/schemas/medical_prep/dialogue_schemas.py`
- [ ] Create `server/app/schemas/medical_prep/evaluation_schemas.py`

**Deliverable**: Core models ready, LLM service configured

---

## Phase 2: Case Management (Week 1-2)

### Backend Tasks

#### 2.1 Services
- [ ] Create `server/app/services/medical_prep/case_service.py` (CRUD operations)
- [ ] Create `server/app/services/medical_prep/phase_service.py` (Phase management)

#### 2.2 API Routes
- [ ] Create `server/app/api/routes/medical_prep/cases.py`
  - `POST /api/v1/medical-prep/cases` (create)
  - `GET /api/v1/medical-prep/cases` (list with filters)
  - `GET /api/v1/medical-prep/cases/{id}` (get details)
  - `PUT /api/v1/medical-prep/cases/{id}` (update)
  - `DELETE /api/v1/medical-prep/cases/{id}` (delete)

#### 2.3 Route Registration
- [ ] Register cases router in `server/app/main.py`

### Frontend Tasks

#### 2.4 TypeScript Types
- [ ] Update `client/types/medical-prep.ts` (add Case, Phase types)

#### 2.5 API Client
- [ ] Create `client/lib/api/medical-prep/cases.ts` (API client functions)

#### 2.6 Zustand Store
- [ ] Create `client/store/caseStore.ts` (case state management)

#### 2.7 Pages & Components
- [ ] Create `client/app/medical-prep/cases/page.tsx` (case browsing)
- [ ] Create `client/app/medical-prep/cases/[id]/page.tsx` (case details)
- [ ] Create `client/components/medical-prep/CaseCard.tsx`
- [ ] Create `client/components/medical-prep/CaseFilters.tsx`

**Deliverable**: Users can browse and view cases

---

## Phase 3: Session Management (Week 2)

### Backend Tasks

#### 3.1 Service
- [ ] Create `server/app/services/medical_prep/session_service.py`
  - Start session
  - Track session state
  - Enforce turn limits (warning at 15, hard stop at 18)

#### 3.2 API Routes
- [ ] Create `server/app/api/routes/medical_prep/sessions.py`
  - `POST /api/v1/medical-prep/cases/{case_id}/start` (start session)
  - `GET /api/v1/medical-prep/sessions/{session_id}` (get session)
  - `GET /api/v1/medical-prep/sessions/{session_id}/dialogue` (get dialogue history)

#### 3.3 Route Registration
- [ ] Register sessions router in `server/app/main.py`

### Frontend Tasks

#### 3.4 Zustand Store
- [ ] Create `client/store/sessionStore.ts` (session state)

#### 3.5 Components
- [ ] Create `client/components/medical-prep/TurnCounter.tsx`
- [ ] Create `client/components/medical-prep/Timer.tsx`
- [ ] Add "Start Case" button on case detail page

**Deliverable**: Users can start simulation sessions

---

## Phase 4: Dialogue System Core (Week 2-3)

### Backend Tasks

#### 4.1 Services
- [ ] Create `server/app/services/medical_prep/examiner_service.py` (LLM integration via LangChain)
- [ ] Create `server/app/services/medical_prep/dialogue_service.py` (dialogue orchestration)

#### 4.2 Utils
- [ ] Create `server/app/utils/medical_prep/phase_state_machine.py` (phase state machine)

#### 4.3 API Routes
- [ ] Create `server/app/api/routes/medical_prep/dialogue.py`
  - `POST /api/v1/medical-prep/sessions/{session_id}/dialogue` (send message)

#### 4.4 Route Registration
- [ ] Register dialogue router in `server/app/main.py`

### Frontend Tasks

#### 4.5 Pages & Components
- [ ] Create `client/app/medical-prep/cases/[id]/simulate/page.tsx` (dialogue interface)
- [ ] Create `client/components/medical-prep/DialogueInterface.tsx` (main chat UI)
- [ ] Create `client/components/medical-prep/ExaminerPanel.tsx` (examiner messages)
- [ ] Create `client/components/medical-prep/CandidateInput.tsx` (candidate input)
- [ ] Create `client/components/medical-prep/PhaseIndicator.tsx` (phase progress)

#### 4.6 API Client
- [ ] Create `client/lib/api/medical-prep/dialogue.ts` (dialogue API client)

**Deliverable**: Users can have basic dialogue with examiner

---

## Phase 5: Information Disclosure (Week 3)

### Backend Tasks

#### 5.1 Utils
- [ ] Create `server/app/utils/medical_prep/disclosure_parser.py`
  - Keyword matching
  - LLM intent detection (via LangChain)

#### 5.2 Service
- [ ] Create `server/app/services/medical_prep/disclosure_service.py`
  - Manage information disclosure
  - Phase-based rules

#### 5.3 API Routes
- [ ] Create `server/app/api/routes/medical_prep/disclosure.py`
  - `POST /api/v1/medical-prep/sessions/{session_id}/request-info` (request information)

#### 5.4 Route Registration
- [ ] Register disclosure router in `server/app/main.py`

### Frontend Tasks

#### 5.5 Components
- [ ] Create `client/components/medical-prep/InformationPanel.tsx` (display disclosed info)
- [ ] Add information request UI to dialogue interface

#### 5.6 API Client
- [ ] Update `client/lib/api/medical-prep/dialogue.ts` (add request-info function)

**Deliverable**: Users can request and receive information dynamically

---

## Phase 6: Phase Transitions (Week 3)

### Backend Tasks

#### 6.1 Utils
- [ ] Create `server/app/utils/medical_prep/phase_transition_detector.py`
  - Explicit signal detection
  - NLP detection (via LangChain)

#### 6.2 API Routes
- [ ] Update `server/app/api/routes/medical_prep/dialogue.py`
  - `POST /api/v1/medical-prep/sessions/{session_id}/transition` (transition phase)

### Frontend Tasks

#### 6.3 Components
- [ ] Add "Next Phase" buttons to dialogue interface
- [ ] Add phase-specific transition buttons
- [ ] Update phase indicator to show current phase

**Deliverable**: Users can progress through phases naturally

---

## Phase 7: Evaluation System (Week 4)

### Backend Tasks

#### 7.1 Services
- [ ] Create `server/app/services/medical_prep/heuristic_evaluation_service.py` (pattern matching)
- [ ] Create `server/app/services/medical_prep/llm_evaluation_service.py` (LLM judge via LangChain)
- [ ] Create `server/app/services/medical_prep/safety_gate_service.py` (hard safety gates)
- [ ] Create `server/app/services/medical_prep/scoring_service.py` (score calculation)

#### 7.2 Utils
- [ ] Create `server/app/utils/medical_prep/heuristic_engine.py` (heuristic check engine)

#### 7.3 API Routes
- [ ] Create `server/app/api/routes/medical_prep/evaluation.py`
  - `POST /api/v1/medical-prep/sessions/{session_id}/evaluate` (evaluate session)
- [ ] Create `server/app/api/routes/medical_prep/results.py`
  - `GET /api/v1/medical-prep/sessions/{session_id}/results` (get results)

#### 7.4 Route Registration
- [ ] Register evaluation and results routers in `server/app/main.py`

### Frontend Tasks

#### 7.5 Pages & Components
- [ ] Create `client/app/medical-prep/cases/[id]/results/page.tsx` (results page)
- [ ] Create `client/components/medical-prep/ResultsDisplay.tsx` (results with safety gates)
- [ ] Create `client/components/medical-prep/ScoreBreakdown.tsx` (score breakdown)
- [ ] Create `client/components/medical-prep/SafetyGatesDisplay.tsx` (safety gates)
- [ ] Create `client/components/medical-prep/FeedbackDisplay.tsx` (feedback)

#### 7.6 API Client
- [ ] Create `client/lib/api/medical-prep/evaluation.ts` (evaluation API client)

**Deliverable**: Users receive comprehensive evaluation results

---

## Phase 8: Case Creation (Week 4-5)

### Backend Tasks

#### 8.1 API Routes
- [ ] Update `server/app/api/routes/medical_prep/cases.py`
  - Add case creation endpoints
  - Add phase builder endpoints
  - Add heuristic check builder endpoints
  - Add rubric configurator endpoints

### Frontend Tasks

#### 8.2 Pages & Components
- [ ] Create `client/app/medical-prep/manage/cases/create/page.tsx` (create case)
- [ ] Create `client/app/medical-prep/manage/cases/[id]/edit/page.tsx` (edit case)
- [ ] Create `client/components/medical-prep/CaseBuilder.tsx` (case creation form)
- [ ] Create `client/components/medical-prep/PhaseBuilder.tsx` (phase configuration)
- [ ] Create `client/components/medical-prep/HeuristicCheckBuilder.tsx` (heuristic editor)
- [ ] Create `client/components/medical-prep/RubricConfigurator.tsx` (rubric editor)

**Deliverable**: Educators can create cases with all phases

---

## Phase 9: Polish & Testing (Week 5-6)

### Tasks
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

## Reusable Components

### Backend (Can Reuse)
- ✅ `server/app/utils/security.py` (password hashing, JWT)
- ✅ `server/app/utils/medical_prep/validators.py` (validation patterns - adapt for Case/Phase)
- ✅ `server/app/services/auth_service.py` (authentication - reuse)
- ✅ `server/app/core/database.py` (MongoDB connection - reuse)
- ✅ `server/app/core/config.py` (config - add Gemini settings)

### Frontend (Can Reuse)
- ✅ `client/lib/utils.ts` (cn utility - reuse)
- ✅ `client/lib/api/client.ts` (Axios client - reuse)
- ✅ `client/store/authStore.ts` (auth state - reuse)
- ✅ Authentication hooks and components

---

## Next Action

**Start with Phase 1, Task 1.1**: Install dependencies

