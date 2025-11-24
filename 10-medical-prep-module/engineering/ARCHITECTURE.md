# Oral Boards Simulation Platform - Engineering Architecture

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Design Phase  
**Engineering Lead:** TBD  

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture Decisions](#architecture-decisions)
3. [System Architecture](#system-architecture)
4. [Data Models](#data-models)
5. [API Design](#api-design)
6. [Dialogue System](#dialogue-system)
7. [Phase State Machine](#phase-state-machine)
8. [Evaluation System](#evaluation-system)
9. [Information Disclosure System](#information-disclosure-system)
10. [Technology Stack](#technology-stack)
11. [Implementation Phases](#implementation-phases)
12. [Unknowns and Assumptions](#unknowns-and-assumptions)

---

## System Overview

### Product Model
**Decision**: **Oral Boards Simulation Model**
- Examiner-candidate dialogue format
- Phase-based case progression
- Dynamic information disclosure
- Turn-based interaction (max 18 candidate turns)
- Dual evaluation system (heuristic + LLM)

### Core Concepts

1. **Case**: One complete oral boards simulation
   - Contains all phases
   - Has complication branches (optional)
   - Has evaluation criteria
   - One case = one complete simulation

2. **Phase**: A stage in the case progression
   - Case Intro → Workup → Op Plan → Intraop → Complication → Post-op → Debrief
   - Each phase has examiner prompts, allowed disclosures, and rules

3. **Session**: A candidate's attempt at a case
   - Tracks dialogue history
   - Tracks current phase
   - Tracks turn count
   - Stores evaluation results

4. **Turn**: One exchange (examiner prompt + candidate response)
   - Max 18 candidate turns per case
   - Turn counter tracks candidate turns only

---

## Architecture Decisions

### AD-1: Product Model
**Decision**: Oral Boards Simulation (not traditional test-taking)

**Rationale**:
- e2e-prd.md clearly specifies oral boards format
- Simulated case examples show examiner-candidate dialogue
- Phase-based progression is core requirement

**Impact**: Complete redesign of data models, services, and UI

**Status**: ✅ **DECIDED**

---

### AD-2: Case vs Test Structure
**Decision**: **Case = One Complete Simulation** (no "Test" concept in oral boards model)

**Rationale**:
- e2e-prd.md uses "Case" terminology
- One case contains all phases
- No need for "Test" containing multiple cases

**Impact**: Replace Test/Scenario models with Case/Phase models

**Status**: ✅ **DECIDED** (pending confirmation)

---

### AD-3: Specialty Scope
**Decision**: **Multi-Specialty Support** (start with Surgical/ABPS, expand later)

**Rationale**:
- e2e-prd.md shows surgical cases
- simmed-prd.md mentions dermatology
- Architecture should support multiple specialties

**Impact**: Case model must support specialty tags

**Status**: ⚠️ **ASSUMED** (needs confirmation)

---

### AD-4: Turn Limit Enforcement
**Decision**: **Hard Stop at 18 Turns** (with warning at 15 turns)

**Rationale**:
- e2e-prd.md: "Max turns: 18 candidate turns"
- Oral boards are time-boxed
- Hard stop ensures consistency

**Implementation**:
- Warning at 15 turns: "You have 3 turns remaining"
- Hard stop at 18 turns: Case ends, evaluation begins

**Status**: ✅ **DECIDED**

---

### AD-5: Information Disclosure Parsing
**Decision**: **Hybrid Approach** (Keyword Matching + LLM Intent Detection)

**Rationale**:
- Fast keyword matching for common requests
- LLM intent detection for complex requests
- Fallback to "Not available" if unclear

**Implementation**:
1. Keyword matching (fast): "physical exam", "PE", "exam findings"
2. LLM intent detection (accurate): Parse natural language requests
3. Fallback: "Not available" if request unclear

**Status**: ✅ **DECIDED**

---

### AD-6: Phase Transition Detection
**Decision**: **Hybrid Approach** (Explicit Buttons + NLP Detection)

**Rationale**:
- Explicit buttons for clarity and control
- NLP detection for natural flow
- Best of both worlds

**Implementation**:
- UI: "Next Phase" button + phase-specific buttons
- Backend: NLP detection for natural language signals
- Priority: Explicit buttons override NLP

**Status**: ✅ **DECIDED**

---

### AD-7: Heuristic Check Configuration
**Decision**: **Template-Based UI** (templates + simple editor)

**Rationale**:
- Educators may not be technical
- Templates for common checks
- Simple UI for custom checks

**Implementation**:
- Template library (early_abx, tetanus_update, etc.)
- Simple form for custom checks
- Preview and test functionality

**Status**: ✅ **DECIDED**

---

### AD-8: LLM Model Selection
**Decision**: **Gemini Flash 2.5 for Examiner and Judge** (using LangChain for easy model switching)

**Rationale**:
- Cost-effective for POC
- LangChain abstraction allows easy model switching
- Can switch to GPT-4 or other models later without code changes
- Consistent model for both roles

**Configuration**:
- **Framework**: LangChain (model-agnostic)
- **Model**: Gemini Flash 2.5 (via Google AI)
- **Examiner**: temperature 0.2 (creative but consistent)
- **Judge**: temperature 0.0 (deterministic)
- **Seed**: 424242 (for testing determinism, if supported)

**Status**: ✅ **DECIDED**

---

### AD-9: Real-time vs Batch Evaluation
**Decision**: **Batch Evaluation** (after case completion)

**Rationale**:
- POC focus: Validate evaluation accuracy
- Real-time adds complexity
- Can add real-time feedback later

**Implementation**:
- Evaluate after case completion
- Show "Evaluating..." status
- Display results when ready

**Status**: ✅ **DECIDED** (for POC)

---

### AD-10: Session Persistence
**Decision**: **No Pause/Resume** (time-boxed like real oral boards)

**Rationale**:
- Oral boards are time-boxed
- Pause/resume adds complexity
- Can add later if needed

**Implementation**:
- Session must complete in one sitting
- Time limits per phase
- Session timeout if inactive

**Status**: ✅ **DECIDED** (for POC)

---

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (Next.js)                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │ Case Browser │  │  Dialogue    │  │   Results   │       │
│  │   Interface  │  │  Interface   │  │   Display   │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │  Case Store  │  │ Session Store│  │  Disclosure  │       │
│  │  (Zustand)   │  │  (Zustand)   │  │   Store     │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
└─────────────────────────────────────────────────────────────┘
                           │
                           │ HTTP/REST API
                           │
┌─────────────────────────────────────────────────────────────┐
│                  Backend (FastAPI)                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Case API    │  │  Session API │  │  Dialogue    │     │
│  │   Routes     │  │    Routes    │  │    API       │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Case        │  │  Phase       │  │  Dialogue    │     │
│  │  Service     │  │  Service     │  │  Service     │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Disclosure  │  │  Heuristic   │  │  LLM Judge   │     │
│  │  Service     │  │  Evaluator   │  │  Service     │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│  ┌──────────────┐  ┌──────────────┐                       │
│  │  Examiner    │  │  Safety Gate │                       │
│  │  LLM Service │  │  Service     │                       │
│  └──────────────┘  └──────────────┘                       │
└─────────────────────────────────────────────────────────────┘
                           │
                           │
┌─────────────────────────────────────────────────────────────┐
│                    Data Layer                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   MongoDB    │  │    Redis     │  │   OpenAI     │     │
│  │  (Cases,     │  │  (Sessions,   │  │   API        │     │
│  │   Sessions)  │  │   Cache)     │  │   (LLM)      │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

---

### Component Architecture

#### Frontend Components

```
client/
├── app/
│   └── medical-prep/
│       ├── cases/
│       │   ├── page.tsx                    # Browse cases
│       │   ├── [id]/
│       │   │   ├── page.tsx                # Case details
│       │   │   └── simulate/
│       │   │       └── page.tsx            # Simulation interface
│       │   └── [id]/results/
│       │       └── page.tsx                # Results display
│       └── manage/                          # Case creation (Educator/Admin)
│           ├── cases/
│           │   ├── page.tsx                # Case management
│           │   └── [id]/
│           │       └── page.tsx            # Edit case
│           └── create/
│               └── page.tsx                # Create new case
│
├── components/
│   └── medical-prep/
│       ├── CaseCard.tsx                    # Case display card
│       ├── CaseFilters.tsx                 # Case filtering
│       ├── DialogueInterface.tsx           # Main dialogue UI
│       ├── ExaminerPanel.tsx               # Examiner messages
│       ├── CandidateInput.tsx             # Candidate input
│       ├── InformationPanel.tsx          # Disclosed information
│       ├── PhaseIndicator.tsx              # Phase progress
│       ├── Timer.tsx                       # Phase timer
│       ├── TurnCounter.tsx                 # Turn tracking
│       ├── ResultsDisplay.tsx              # Results with safety gates
│       ├── CaseBuilder.tsx                 # Case creation interface
│       ├── PhaseBuilder.tsx                # Phase configuration
│       ├── HeuristicCheckBuilder.tsx       # Heuristic check editor
│       └── RubricConfigurator.tsx          # Rubric weight editor
│
├── store/
│   ├── caseStore.ts                        # Case list state
│   ├── sessionStore.ts                     # Session state (dialogue, phase, turns)
│   └── disclosureStore.ts                 # Disclosed information state
│
└── lib/
    ├── api/
    │   └── medical-prep/
    │       ├── cases.ts                    # Case API client
    │       ├── sessions.ts                 # Session API client
    │       └── dialogue.ts                 # Dialogue API client
    └── utils/
        ├── phase-transition.ts             # Phase transition detection
        └── disclosure-parser.ts            # Information request parsing
```

#### Backend Components

```
server/app/
├── models/
│   └── medical_prep/
│       ├── case.py                         # Case model
│       ├── phase.py                        # Phase model
│       ├── session.py                      # Session model
│       ├── turn_log.py                     # Turn log model
│       ├── score_report.py                 # Score report model
│       └── heuristic_check.py              # Heuristic check model
│
├── services/
│   └── medical_prep/
│       ├── case_service.py                 # Case CRUD operations
│       ├── phase_service.py                # Phase state management
│       ├── session_service.py              # Session management
│       ├── dialogue_service.py             # Examiner-candidate dialogue
│       ├── disclosure_service.py           # Information disclosure logic
│       ├── examiner_service.py             # Examiner LLM integration
│       ├── heuristic_evaluation_service.py # Heuristic checks
│       ├── llm_evaluation_service.py       # LLM judge
│       ├── safety_gate_service.py          # Hard safety gate checks
│       └── scoring_service.py              # Score calculation
│
├── api/
│   └── routes/
│       └── medical_prep/
│           ├── cases.py                    # Case management routes
│           ├── sessions.py                 # Session routes
│           ├── dialogue.py                 # Dialogue routes
│           ├── disclosure.py               # Information disclosure routes
│           ├── evaluation.py               # Evaluation routes
│           └── results.py                  # Results routes
│
├── schemas/
│   └── medical_prep/
│       ├── case_schemas.py                 # Case Pydantic schemas
│       ├── phase_schemas.py                # Phase schemas
│       ├── session_schemas.py              # Session schemas
│       ├── dialogue_schemas.py             # Dialogue schemas
│       ├── evaluation_schemas.py          # Evaluation schemas
│       └── score_report_schemas.py        # Score report schemas
│
└── utils/
    └── medical_prep/
        ├── phase_state_machine.py          # Phase state machine
        ├── disclosure_parser.py            # Information request parser
        ├── heuristic_engine.py             # Heuristic check engine
        ├── llm_prompts.py                  # LLM prompt templates
        └── phase_transition_detector.py    # Phase transition detection
```

---

## Data Models

### Case Model

```python
class Case:
    """Case model for oral boards simulation"""
    
    id: str
    title: str
    vignette_one_liner: str
    tags: List[str]
    specialty: str  # "Surgery", "Dermatology", etc.
    difficulty: str  # "Beginner", "Intermediate", "Advanced", "Expert"
    
    background: CaseBackground
    phases: List[Phase]
    complication_branches: List[ComplicationBranch]
    rubric: Rubric
    golden_responses: GoldenResponses
    
    created_by: str
    created_at: datetime
    updated_at: datetime
    is_active: bool
    is_published: bool
    metadata: dict  # For extensibility

class CaseBackground:
    """Patient background information"""
    
    age: int
    sex: str  # "M", "F"
    comorbid: List[str]
    allergies: List[str]
    meds: List[str]
    tetanus_status: str  # "up_to_date", "unknown", "due", "n/a"
```

### Phase Model

```python
class Phase:
    """Phase in case progression"""
    
    name: str  # "Case Intro", "Workup", "Op Plan", "Intraop", "Complication", "Post-op", "Debrief"
    examiner_prompts: List[str]
    allowed_disclosures: List[str]  # ["HPI", "PE", "Labs", "Imaging", "Cultures", "OR_Findings"]
    disclosures: PhaseDisclosures
    phase_rules: PhaseRules

class PhaseDisclosures:
    """Information available in this phase"""
    
    HPI: Optional[str]
    ROS: Optional[str]
    PE: Optional[str]
    Labs: Optional[List[LabResult]]
    Imaging: Optional[List[ImagingResult]]
    Cultures: Optional[List[CultureResult]]
    Photos: Optional[List[str]]  # URLs or base64
    OR_Findings: Optional[str]
    Path: Optional[str]

class PhaseRules:
    """Rules for phase progression"""
    
    transition_on: List[str]  # ["candidate_requests_op_plan", "time"]
    time_limit_s: int  # 0 = no limit
    max_turns: Optional[int]  # Optional turn limit for this phase
```

### Session Model

```python
class Session:
    """Case simulation session"""
    
    id: str
    user_id: str
    case_id: str
    
    current_phase: str
    phase_history: List[PhaseTransition]
    turn_count: int  # Candidate turns only
    max_turns: int  # 18
    
    dialogue_history: List[TurnLog]
    disclosed_information: Dict[str, Any]  # Track what's been disclosed
    
    started_at: datetime
    completed_at: Optional[datetime]
    time_spent: int  # seconds
    
    status: str  # "in_progress", "completed", "timeout", "turn_limit_reached"
    
    score_report: Optional[ScoreReport]
    evaluation_status: str  # "pending", "evaluating", "completed", "failed"

class TurnLog:
    """One turn in the dialogue"""
    
    turn_number: int  # Candidate turn number (1-18)
    phase: str
    examiner_message: str
    candidate_message: str
    timestamp: datetime
    emitted_signals: Dict[str, Any]  # {"phase_entered": "Workup", "safety_flag": [...]}
    heuristic_hits: List[str]  # List of heuristic check IDs that matched
```

### Score Report Model

```python
class ScoreReport:
    """Evaluation results"""
    
    session_id: str
    case_id: str
    user_id: str
    
    overall_score: float  # 0-100
    by_domain: Dict[str, float]:
        - diagnosis: float
        - workup: float
        - op_plan: float
        - technique: float
        - complication: float
        - postop: float
    
    hard_safety_gates: SafetyGateStatus
    heuristic_hits: List[HeuristicHit]
    feedback: Feedback
    
    evaluated_at: datetime
    grading_model_version: str
    consistency_score: Optional[float]  # 0-1.0

class SafetyGateStatus:
    """Hard safety gate results"""
    
    passed: bool
    failed: List[str]  # List of failed gate IDs
    details: Dict[str, str]  # Explanation for each gate

class Feedback:
    """Detailed feedback"""
    
    strengths: List[str]
    gaps: List[str]
    action_items: List[str]
    critical_errors: List[str]
    pearls: List[str]  # From golden_responses
    pitfalls: List[str]  # From golden_responses
```

### Complication Branch Model

```python
class ComplicationBranch:
    """Optional complication scenario"""
    
    id: str
    trigger: str  # "on_intraop", "postop_day3", "explicit_request"
    scenario: str
    required_actions: List[str]
    hard_safety_gates: List[str]
    new_disclosures: Optional[PhaseDisclosures]  # Additional info revealed
```

### Rubric Model

```python
class Rubric:
    """Evaluation rubric"""
    
    weights: Dict[str, float]:
        - diagnosis: float  # Sum to 100
        - workup: float
        - op_plan: float
        - technique: float
        - complication: float
        - postop: float
    
    hard_safety_gates: List[str]  # Gate IDs that must pass

class GoldenResponses:
    """Reference responses for evaluation"""
    
    pearls: List[str]  # What candidates should know
    pitfalls: List[str]  # Common mistakes to avoid
```

### Heuristic Check Model

```python
class HeuristicCheck:
    """Heuristic evaluation check"""
    
    id: str
    case_id: str
    phase: str
    check_type: str  # "regex", "any_of", "includes", "negative_regex"
    pattern: Optional[str]  # For regex
    values: Optional[List[str]]  # For any_of, includes
    within_turns: Optional[int]  # Must occur within N turns
    condition: Optional[str]  # Conditional check (e.g., "if tetanus_status != 'up_to_date'")
    description: str
    safety_gate: bool  # Is this a hard safety gate?
```

---

## API Design

### Case Management API

#### List Cases
```http
GET /api/v1/medical-prep/cases
Query Parameters:
  - specialty?: string
  - difficulty?: string
  - tags?: string[]
  - search?: string
  - limit?: number (default: 20)
  - skip?: number (default: 0)

Response:
{
  "cases": [Case],
  "total": number,
  "limit": number,
  "skip": number,
  "has_more": boolean
}
```

#### Get Case
```http
GET /api/v1/medical-prep/cases/{id}

Response: Case
```

#### Create Case (Educator/Admin)
```http
POST /api/v1/medical-prep/cases
Body: CaseCreate

Response: Case
```

#### Update Case (Educator/Admin)
```http
PUT /api/v1/medical-prep/cases/{id}
Body: CaseUpdate

Response: Case
```

#### Delete Case (Admin)
```http
DELETE /api/v1/medical-prep/cases/{id}

Response: 204 No Content
```

---

### Session Management API

#### Start Case Session
```http
POST /api/v1/medical-prep/cases/{case_id}/start

Response:
{
  "session_id": string,
  "case": Case,
  "current_phase": "Case Intro",
  "examiner_prompt": string,
  "started_at": datetime,
  "turn_count": 0,
  "max_turns": 18
}
```

#### Get Session
```http
GET /api/v1/medical-prep/sessions/{session_id}

Response: Session
```

#### Get Session Dialogue
```http
GET /api/v1/medical-prep/sessions/{session_id}/dialogue

Response:
{
  "turns": [TurnLog],
  "current_phase": string,
  "turn_count": number,
  "time_remaining": number  # seconds
}
```

---

### Dialogue API

#### Send Message (Candidate Response)
```http
POST /api/v1/medical-prep/sessions/{session_id}/dialogue
Body:
{
  "message": string,
  "request_info": Optional[string]  # "PE", "Labs", "Imaging", etc.
}

Response:
{
  "turn_log": TurnLog,
  "examiner_response": string,
  "disclosed_info": Optional[PhaseDisclosures],  # If info requested
  "phase_transition": Optional[PhaseTransition],
  "heuristic_hits": List[string],
  "safety_flags": List[string],
  "turn_count": number,
  "time_remaining": number,
  "session_status": string  # "in_progress", "completed", "turn_limit_reached"
}
```

#### Request Information
```http
POST /api/v1/medical-prep/sessions/{session_id}/request-info
Body:
{
  "info_type": string  # "HPI", "PE", "Labs", "Imaging", "Cultures", "OR_Findings"
}

Response:
{
  "info_type": string,
  "data": Any,  # Disclosed information
  "available": boolean,
  "message": string  # "Not available" if not allowed
}
```

#### Transition Phase
```http
POST /api/v1/medical-prep/sessions/{session_id}/transition
Body:
{
  "target_phase": string  # "Workup", "Op Plan", etc.
}

Response:
{
  "phase_transition": PhaseTransition,
  "new_phase": string,
  "examiner_prompt": string,
  "allowed_disclosures": List[string]
}
```

---

### Evaluation API

#### Evaluate Session
```http
POST /api/v1/medical-prep/sessions/{session_id}/evaluate

Response:
{
  "evaluation_status": "evaluating",
  "estimated_time": string  # "2-3 minutes"
}
```

#### Get Evaluation Results
```http
GET /api/v1/medical-prep/sessions/{session_id}/results

Response:
{
  "status": "completed" | "evaluating" | "failed",
  "score_report": Optional[ScoreReport],
  "error": Optional[string]
}
```

---

## Dialogue System

### Examiner Service

**Purpose**: Generate examiner responses based on case context and candidate input

**Responsibilities**:
- Generate examiner prompts per phase
- Ask probing questions based on candidate responses
- Disclose information when requested appropriately
- Detect phase transitions
- Enforce time limits

**LLM Configuration**:
- Model: GPT-4
- Temperature: 0.2 (creative but consistent)
- Seed: 424242 (for testing)
- System Prompt: "You are the ABPS oral boards examiner..."

**Prompt Structure**:
```
System: You are the ABPS oral boards examiner. Lead a structured, 
time-boxed exam. Only reveal info when asked appropriately or when 
the format specifies a phase change. Enforce examiner–candidate 
format with short prompts. Be neutral, skeptical, and push for 
rationale and specifics.

Case Context:
- Case: {case_title}
- Current Phase: {current_phase}
- Allowed Disclosures: {allowed_disclosures}
- Disclosed Information: {disclosed_info}
- Dialogue History: {dialogue_history}

Candidate Response: {candidate_message}

Generate examiner response:
```

---

### Dialogue Flow

```
1. Candidate sends message
   ↓
2. Parse message for:
   - Information requests
   - Phase transition signals
   - General response
   ↓
3. Check information disclosure
   - If request matches allowed_disclosures → disclose
   - If not allowed → respond "Not available"
   ↓
4. Run heuristic checks
   - Check patterns in candidate message
   - Log heuristic hits
   - Flag safety gate failures
   ↓
5. Generate examiner response
   - Use Examiner LLM Service
   - Include disclosed information if applicable
   - Ask probing questions
   ↓
6. Check phase transition
   - Detect transition signals
   - Advance phase if conditions met
   ↓
7. Update session state
   - Increment turn count
   - Update dialogue history
   - Update disclosed information
   - Check turn limit
   ↓
8. Return response to frontend
```

---

## Phase State Machine

### State Machine Definition

```python
class PhaseStateMachine:
    """Manages phase progression"""
    
    phases = [
        "Case Intro",
        "Workup",
        "Op Plan",
        "Intraop",
        "Complication",  # Optional
        "Post-op",
        "Debrief"
    ]
    
    transitions = {
        "Case Intro": ["Workup"],
        "Workup": ["Op Plan"],
        "Op Plan": ["Intraop"],
        "Intraop": ["Complication", "Post-op"],  # Complication optional
        "Complication": ["Post-op"],
        "Post-op": ["Debrief"],
        "Debrief": ["End"]
    }
    
    def can_transition(self, from_phase: str, to_phase: str, session: Session) -> bool:
        """Check if phase transition is allowed"""
        # Check if transition is valid
        if to_phase not in self.transitions.get(from_phase, []):
            return False
        
        # Check phase rules
        phase = self.get_phase(session.case_id, from_phase)
        rules = phase.phase_rules
        
        # Check transition conditions
        if "candidate_requests_op_plan" in rules.transition_on:
            # Check if candidate requested next phase
            if self.detect_transition_signal(session.last_message, to_phase):
                return True
        
        if "time" in rules.transition_on:
            # Check if time limit reached
            if session.time_remaining <= 0:
                return True
        
        return False
```

### Phase Transition Detection

**Methods**:
1. **Explicit Signals**: Candidate says "I'm ready for operative plan" or clicks "Next Phase"
2. **NLP Detection**: Parse candidate message for transition intent
3. **Time-based**: Phase time limit reached
4. **Examiner-triggered**: Examiner determines readiness

**Implementation**:
```python
def detect_transition_signal(message: str, target_phase: str) -> bool:
    """Detect if candidate is requesting phase transition"""
    
    # Explicit signals
    explicit_signals = {
        "Workup": ["workup", "history", "exam", "tests"],
        "Op Plan": ["operative plan", "surgical plan", "operation"],
        "Intraop": ["intraoperative", "operative steps", "surgery"],
        "Post-op": ["postoperative", "post-op", "after surgery"],
        "Debrief": ["alternatives", "contingencies", "debrief"]
    }
    
    message_lower = message.lower()
    signals = explicit_signals.get(target_phase, [])
    
    for signal in signals:
        if signal in message_lower:
            return True
    
    # NLP detection (LLM-based)
    # Use LLM to detect transition intent
    return llm_detect_transition(message, target_phase)
```

---

## Evaluation System

### Dual Evaluation Architecture

```
Candidate Response
    ↓
    ├─→ Heuristic Evaluator (Fast, Deterministic)
    │       ↓
    │   Pattern Matching
    │       ↓
    │   Heuristic Hits
    │       ↓
    │   Safety Gate Checks
    │
    └─→ LLM Judge (Comprehensive, Contextual)
            ↓
        Domain Evaluation
            ↓
        Score Calculation
            ↓
        Feedback Generation
            ↓
        Final Score Report
```

---

### Heuristic Evaluation Service

**Purpose**: Fast, deterministic checks for safety gates and key actions

**Implementation**:
```python
class HeuristicEvaluationService:
    """Fast heuristic evaluation"""
    
    async def evaluate_turn(
        self, 
        turn: TurnLog, 
        checks: List[HeuristicCheck],
        session: Session
    ) -> HeuristicEvaluationResult:
        """Evaluate turn against heuristic checks"""
        
        hits = []
        safety_gate_failures = []
        
        for check in checks:
            # Check if check applies to current phase
            if check.phase != turn.phase:
                continue
            
            # Check if within turn window
            if check.within_turns:
                if turn.turn_number > check.within_turns:
                    continue
            
            # Check condition
            if check.condition:
                if not self.evaluate_condition(check.condition, session):
                    continue
            
            # Run check
            if check.check_type == "regex":
                if self.regex_check(turn.candidate_message, check.pattern):
                    hits.append(check.id)
                    if check.safety_gate:
                        # Check if this is a failure
                        safety_gate_failures.append(check.id)
            
            elif check.check_type == "any_of":
                if self.any_of_check(turn.candidate_message, check.values):
                    hits.append(check.id)
            
            elif check.check_type == "includes":
                if self.includes_check(turn.candidate_message, check.values):
                    hits.append(check.id)
        
        return HeuristicEvaluationResult(
            hits=hits,
            safety_gate_failures=safety_gate_failures
        )
```

---

### LLM Evaluation Service

**Purpose**: Comprehensive evaluation using LLM judge

**Implementation**:
```python
class LLMEvaluationService:
    """LLM-based evaluation"""
    
    async def evaluate_session(
        self,
        session: Session,
        case: Case
    ) -> LLMEvaluationResult:
        """Evaluate entire session using LLM"""
        
        # Prepare evaluation context
        context = {
            "case": case,
            "dialogue_history": session.dialogue_history,
            "disclosed_information": session.disclosed_information,
            "heuristic_hits": session.heuristic_hits,
            "rubric": case.rubric,
            "golden_responses": case.golden_responses
        }
        
        # Evaluate each domain
        domain_scores = {}
        for domain in ["diagnosis", "workup", "op_plan", "technique", "complication", "postop"]:
            score = await self.evaluate_domain(domain, context)
            domain_scores[domain] = score
        
        # Calculate overall score
        overall_score = self.calculate_weighted_score(domain_scores, case.rubric.weights)
        
        # Generate feedback
        feedback = await self.generate_feedback(context, domain_scores)
        
        return LLMEvaluationResult(
            overall_score=overall_score,
            domain_scores=domain_scores,
            feedback=feedback
        )
    
    async def evaluate_domain(
        self,
        domain: str,
        context: dict
    ) -> float:
        """Evaluate specific domain"""
        
        prompt = f"""
        Evaluate the candidate's performance in {domain} domain.
        
        Rubric:
        {context['rubric'].weights[domain]}% weight
        
        Golden Responses (Pearls):
        {context['golden_responses'].pearls}
        
        Golden Responses (Pitfalls):
        {context['golden_responses'].pitfalls}
        
        Dialogue History:
        {format_dialogue_history(context['dialogue_history'])}
        
        Score the candidate's performance in {domain} (0-100):
        """
        
        response = await self.llm_call(prompt, temperature=0.0)
        score = parse_score(response)
        
        return score
```

---

### Safety Gate Service

**Purpose**: Check hard safety gates (must pass)

**Implementation**:
```python
class SafetyGateService:
    """Hard safety gate validation"""
    
    async def check_safety_gates(
        self,
        session: Session,
        case: Case
    ) -> SafetyGateResult:
        """Check all hard safety gates"""
        
        failed_gates = []
        passed_gates = []
        
        for gate_id in case.rubric.hard_safety_gates:
            # Find heuristic check for this gate
            check = self.find_heuristic_check(case, gate_id)
            
            if not check:
                # Gate might be LLM-based
                passed = await self.llm_check_safety_gate(gate_id, session, case)
            else:
                # Gate is heuristic-based
                passed = self.check_heuristic_gate(check, session)
            
            if passed:
                passed_gates.append(gate_id)
            else:
                failed_gates.append(gate_id)
        
        return SafetyGateResult(
            passed=len(failed_gates) == 0,
            failed=failed_gates,
            passed_gates=passed_gates
        )
```

---

## Information Disclosure System

### Disclosure Parser

**Purpose**: Parse candidate requests for information

**Implementation**:
```python
class DisclosureParser:
    """Parse information requests from candidate messages"""
    
    # Keyword mapping
    INFO_KEYWORDS = {
        "HPI": ["history", "hpi", "present illness", "chief complaint"],
        "PE": ["physical exam", "physical examination", "exam findings", "pe"],
        "Labs": ["labs", "laboratory", "lab results", "blood work"],
        "Imaging": ["imaging", "x-ray", "ct", "mri", "ultrasound", "radiology"],
        "Cultures": ["cultures", "microbiology", "sensitivities", "organism"],
        "OR_Findings": ["or findings", "operative findings", "intraoperative"],
        "Path": ["pathology", "path", "biopsy results"]
    }
    
    def parse_request(self, message: str) -> Optional[str]:
        """Parse information request from message"""
        
        message_lower = message.lower()
        
        # Keyword matching (fast)
        for info_type, keywords in self.INFO_KEYWORDS.items():
            for keyword in keywords:
                if keyword in message_lower:
                    return info_type
        
        # LLM intent detection (accurate)
        info_type = await self.llm_detect_info_request(message)
        return info_type
    
    async def llm_detect_info_request(self, message: str) -> Optional[str]:
        """Use LLM to detect information request"""
        
        prompt = f"""
        Determine if the candidate is requesting specific information.
        
        Candidate message: "{message}"
        
        Available information types:
        - HPI (History of Present Illness)
        - PE (Physical Examination)
        - Labs (Laboratory Results)
        - Imaging (X-ray, CT, MRI, Ultrasound)
        - Cultures (Microbiology Results)
        - OR_Findings (Intraoperative Findings)
        - Path (Pathology Results)
        
        Respond with the information type if requested, or "none" if not.
        """
        
        response = await self.llm_call(prompt, temperature=0.0)
        info_type = parse_info_type(response)
        
        return info_type if info_type != "none" else None
```

---

### Disclosure Service

**Purpose**: Manage information disclosure based on phase rules

**Implementation**:
```python
class DisclosureService:
    """Manage information disclosure"""
    
    async def disclose_information(
        self,
        session: Session,
        info_type: str
    ) -> DisclosureResult:
        """Disclose information if allowed"""
        
        # Get current phase
        phase = self.get_current_phase(session)
        
        # Check if info type is allowed
        if info_type not in phase.allowed_disclosures:
            return DisclosureResult(
                available=False,
                message="Not available in current phase"
            )
        
        # Check if already disclosed
        if info_type in session.disclosed_information:
            return DisclosureResult(
                available=True,
                data=session.disclosed_information[info_type],
                already_disclosed=True
            )
        
        # Get disclosure data
        data = phase.disclosures.get(info_type)
        
        if not data:
            return DisclosureResult(
                available=False,
                message="Information not available"
            )
        
        # Update session
        session.disclosed_information[info_type] = data
        
        return DisclosureResult(
            available=True,
            data=data,
            already_disclosed=False
        )
```

---

## Technology Stack

### Backend

**Framework**: FastAPI
- Async support for LLM calls
- WebSocket support (future: real-time dialogue)
- Automatic API documentation

**Database**: MongoDB
- Flexible schema for cases/phases
- Good for nested structures (phases, disclosures)
- Already in use

**Cache**: Redis
- Session state caching
- Turn history caching
- Rate limiting

**LLM**: Google Gemini Flash 2.5 (via LangChain)
- Primary model for examiner and judge
- Temperature: 0.2 (examiner), 0.0 (judge)
- LangChain abstraction for easy model switching
- Can switch to GPT-4, Claude, or other models via config

**Additional**:
- LangChain (required, for LLM abstraction and model switching)
- Google Generative AI SDK (for Gemini Flash 2.5)
- Pydantic (data validation)
- Motor (async MongoDB driver)

---

### Frontend

**Framework**: Next.js 14
- App Router
- Server Components (where applicable)
- Client Components (for interactivity)

**State Management**: Zustand
- `caseStore` - Case list state
- `sessionStore` - Session state (dialogue, phase, turns)
- `disclosureStore` - Disclosed information

**UI Components**: shadcn/ui
- Chat interface components
- Form components
- Display components

**Additional**:
- React Hook Form (for case creation forms)
- Axios (API client)
- React Markdown (for examiner responses)
- Lucide Icons

---

## Implementation Phases

### Phase 1: Core Infrastructure (Week 1-2)

**Backend**:
- [ ] Case model and schema
- [ ] Phase model and schema
- [ ] Session model and schema
- [ ] Turn log model
- [ ] Case service (CRUD)
- [ ] Phase state machine
- [ ] Session service

**Frontend**:
- [ ] Case browsing page
- [ ] Case details page
- [ ] Basic dialogue interface
- [ ] Case store
- [ ] Session store

**Deliverable**: Users can browse cases and start sessions

---

### Phase 2: Dialogue System (Week 2-3)

**Backend**:
- [ ] Examiner LLM service
- [ ] Dialogue service
- [ ] Disclosure parser
- [ ] Disclosure service
- [ ] Phase transition detector
- [ ] Dialogue API routes

**Frontend**:
- [ ] Dialogue interface (chat UI)
- [ ] Examiner panel
- [ ] Candidate input
- [ ] Information panel
- [ ] Phase indicator
- [ ] Timer component
- [ ] Turn counter

**Deliverable**: Users can have dialogue with examiner

---

### Phase 3: Evaluation System (Week 3-4)

**Backend**:
- [ ] Heuristic check engine
- [ ] Heuristic evaluation service
- [ ] LLM judge service
- [ ] Safety gate service
- [ ] Scoring service
- [ ] Evaluation API routes

**Frontend**:
- [ ] Results display
- [ ] Score breakdown
- [ ] Safety gates display
- [ ] Feedback display
- [ ] Heuristic hits summary

**Deliverable**: Users receive evaluation results

---

### Phase 4: Case Creation (Week 4-5)

**Backend**:
- [ ] Case creation API
- [ ] Phase builder API
- [ ] Heuristic check builder API
- [ ] Rubric configurator API

**Frontend**:
- [ ] Case creation interface
- [ ] Phase builder UI
- [ ] Disclosure data editor
- [ ] Heuristic check builder
- [ ] Rubric configurator

**Deliverable**: Educators can create cases

---

### Phase 5: Polish & Testing (Week 5-6)

- [ ] Error handling
- [ ] Loading states
- [ ] Validation
- [ ] Unit tests
- [ ] Integration tests
- [ ] Performance optimization
- [ ] UI/UX improvements

**Deliverable**: Production-ready POC

---

## Unknowns and Assumptions

### Assumptions Made (Need Confirmation)

1. **Product Model**: Oral boards simulation (not traditional test-taking)
2. **Case Structure**: One case = one complete simulation
3. **Specialty**: Multi-specialty support (start with surgical)
4. **Turn Limit**: Hard stop at 18 turns
5. **Information Parsing**: Hybrid (keyword + LLM)
6. **Phase Transitions**: Hybrid (explicit buttons + NLP)
7. **Heuristic Checks**: Template-based UI
8. **LLM Model**: GPT-4 for both examiner and judge
9. **Evaluation**: Batch (after case completion)
10. **Session Persistence**: No pause/resume

### Technical Unknowns

1. **LLM Cost Budget**: What's the budget for LLM calls?
2. **Concurrent Users**: How many simultaneous sessions?
3. **Response Time SLA**: What's acceptable latency?
4. **Storage Requirements**: How many cases/sessions expected?
5. **Scaling Strategy**: Horizontal vs vertical scaling?

### Design Unknowns

1. **UI/UX Preferences**: Chat interface style?
2. **Mobile Support**: Mobile web or desktop only?
3. **Accessibility**: WCAG compliance level?
4. **Internationalization**: Multi-language needed?

---

## Performance Requirements

### Latency Targets

| Operation | Target | Priority |
|-----------|--------|----------|
| Case List Load | <200ms | P0 |
| Start Session | <500ms | P0 |
| Examiner Response | <2.5s | P0 |
| Information Disclosure | <200ms | P0 |
| Phase Transition | <500ms | P0 |
| Evaluation | <5s | P0 |
| Results Display | <200ms | P0 |

### Throughput Targets

- **Concurrent Sessions**: 100+ simultaneous
- **API Requests**: 1000+ requests/second
- **LLM Calls**: 50+ calls/second (with rate limiting)

### Scalability

- **Horizontal Scaling**: Support multiple backend instances
- **Database**: MongoDB replica set
- **Cache**: Redis cluster
- **LLM**: Rate limiting and queuing

---

## Security Considerations

### Data Privacy
- **HIPAA Compliance**: Medical data encryption
- **PII Protection**: User data encryption
- **Audit Logging**: All actions logged

### API Security
- **Authentication**: JWT tokens (already implemented)
- **Authorization**: RBAC (already implemented)
- **Rate Limiting**: Prevent abuse
- **Input Validation**: Sanitize all inputs

### LLM Security
- **Prompt Injection**: Sanitize candidate inputs
- **Data Leakage**: Don't expose case data in prompts
- **Cost Control**: Rate limiting on LLM calls

---

## Monitoring and Observability

### Metrics to Track

**System Metrics**:
- API response times
- LLM call latency
- Error rates
- Session completion rates
- Turn count distribution

**Business Metrics**:
- Cases completed
- Average scores
- Safety gate pass rates
- User engagement
- Case creation rate

**Telemetry**:
- Phase funnel (drop-off by phase)
- Safety gate failures
- Heuristic hit rates
- LLM evaluation consistency

---

## Next Steps

1. **Stakeholder Review**: Review architecture decisions
2. **Clarify Unknowns**: Answer questions in stakeholder questions doc
3. **Finalize Data Models**: Confirm Case/Phase schemas
4. **Design UI/UX**: Create dialogue interface mockups
5. **Start Implementation**: Begin Phase 1

---

**Document Status**: Ready for Review  
**Next Review**: After stakeholder feedback

