# Entity Definitions - Oral Boards Simulation

**Version:** 1.0  
**Purpose**: Complete entity definitions with properties and usage

---

## Core Entities

### 1. Case

**Purpose**: Represents one complete oral boards simulation

**Properties**:
```python
class Case:
    id: str                          # Unique identifier (MongoDB ObjectId)
    title: str                       # Case title (e.g., "Infected Knee Wound")
    vignette_one_liner: str          # Brief case description
    tags: List[str]                  # Tags for filtering (e.g., ["trauma", "infection"])
    specialty: str                   # Specialty (e.g., "Surgery", "Dermatology")
    difficulty: str                  # Difficulty level ("Beginner", "Intermediate", "Advanced", "Expert")
    
    # Case Structure
    background: CaseBackground       # Patient background information
    phases: List[Phase]              # All phases in the case (7 phases)
    complication_branches: List[ComplicationBranch]  # Optional complication scenarios
    rubric: Rubric                   # Evaluation rubric with weights
    golden_responses: GoldenResponses  # Reference answers (pearls/pitfalls)
    
    # Metadata
    created_by: str                  # User ID of creator
    created_at: datetime             # Creation timestamp
    updated_at: datetime             # Last update timestamp
    is_active: bool                  # Whether case is active
    is_published: bool               # Whether case is published (visible to users)
    metadata: dict                   # Additional metadata for extensibility
```

**Usage**:
- Stored in MongoDB `cases` collection
- One case = one complete simulation
- Contains all phases from Case Intro to Debrief
- Used by candidates to start sessions

---

### 2. CaseBackground

**Purpose**: Patient background information available at case start

**Properties**:
```python
class CaseBackground:
    age: int                         # Patient age
    sex: str                         # Patient sex ("M", "F")
    comorbid: List[str]              # Comorbidities (e.g., ["diabetes", "hypertension"])
    allergies: List[str]             # Allergies (e.g., ["penicillin"])
    meds: List[str]                  # Current medications
    tetanus_status: str              # Tetanus status ("up_to_date", "unknown", "due", "n/a")
```

**Usage**:
- Provided to candidate at case start
- Used by examiner for context
- Referenced in evaluation

---

### 3. Phase

**Purpose**: Represents one stage in the case progression

**Properties**:
```python
class Phase:
    name: str                        # Phase name ("Case Intro", "Workup", "Op Plan", "Intraop", "Complication", "Post-op", "Debrief")
    examiner_prompts: List[str]      # Initial examiner prompts for this phase
    allowed_disclosures: List[str]   # Information types allowed in this phase (["HPI", "PE", "Labs", "Imaging", "Cultures", "OR_Findings"])
    disclosures: PhaseDisclosures    # Information available in this phase
    phase_rules: PhaseRules          # Rules for phase progression
```

**Usage**:
- Each case has 7 phases (Complication is optional)
- Phases define what information is available
- Phases define how to transition to next phase

---

### 4. PhaseDisclosures

**Purpose**: Information available in a specific phase

**Properties**:
```python
class PhaseDisclosures:
    HPI: Optional[str]               # History of Present Illness
    ROS: Optional[str]               # Review of Systems
    PE: Optional[str]                # Physical Examination findings
    Labs: Optional[List[LabResult]]  # Laboratory results
    Imaging: Optional[List[ImagingResult]]  # Imaging studies (X-ray, CT, MRI, etc.)
    Cultures: Optional[List[CultureResult]]  # Microbiology results
    Photos: Optional[List[str]]      # Photo URLs or base64
    OR_Findings: Optional[str]       # Intraoperative findings
    Path: Optional[str]              # Pathology results
```

**Usage**:
- Information is disclosed when candidate requests it
- Only allowed disclosures are available per phase
- Used by examiner to provide information

---

### 5. PhaseRules

**Purpose**: Rules for phase progression and behavior

**Properties**:
```python
class PhaseRules:
    transition_on: List[str]         # How to transition ("candidate_requests_op_plan", "time", "examiner_determined")
    time_limit_s: int                # Time limit in seconds (0 = no limit)
    max_turns: Optional[int]          # Optional turn limit for this phase
```

**Usage**:
- Defines when phase can transition to next
- Defines time and turn limits per phase
- Used by phase state machine

---

### 6. Session

**Purpose**: Tracks a candidate's attempt at a case

**Properties**:
```python
class Session:
    id: str                          # Unique session ID
    user_id: str                     # Candidate user ID
    case_id: str                     # Case being attempted
    
    # Session State
    current_phase: str               # Current phase name
    phase_history: List[PhaseTransition]  # History of phase transitions
    turn_count: int                 # Number of candidate turns (0-18)
    max_turns: int                  # Maximum turns (18)
    
    # Dialogue
    dialogue_history: List[TurnLog]  # All turns in the dialogue
    disclosed_information: Dict[str, Any]  # Track what information has been disclosed
    
    # Timing
    started_at: datetime             # Session start time
    completed_at: Optional[datetime]  # Session completion time
    time_spent: int                  # Total time spent in seconds
    
    # Status
    status: str                      # "in_progress", "completed", "timeout", "turn_limit_reached"
    
    # Evaluation
    score_report: Optional[ScoreReport]  # Evaluation results
    evaluation_status: str           # "pending", "evaluating", "completed", "failed"
```

**Usage**:
- Created when candidate starts a case
- Tracks all dialogue and state
- Used for evaluation after completion
- Stored in MongoDB `sessions` collection

---

### 7. TurnLog

**Purpose**: Records one exchange (examiner prompt + candidate response)

**Properties**:
```python
class TurnLog:
    turn_number: int                 # Candidate turn number (1-18)
    phase: str                       # Phase when turn occurred
    examiner_message: str            # Examiner's message/prompt
    candidate_message: str           # Candidate's response
    timestamp: datetime              # When turn occurred
    emitted_signals: Dict[str, Any]  # Signals emitted ({"phase_entered": "Workup", "safety_flag": [...]})
    heuristic_hits: List[str]        # List of heuristic check IDs that matched
```

**Usage**:
- One TurnLog per candidate turn
- Stored in session's dialogue_history
- Used for evaluation
- Used for examiner context

---

### 8. ScoreReport

**Purpose**: Evaluation results for a completed session

**Properties**:
```python
class ScoreReport:
    session_id: str                  # Session that was evaluated
    case_id: str                     # Case that was evaluated
    user_id: str                     # Candidate user ID
    
    # Scores
    overall_score: float             # Overall score (0-100)
    by_domain: Dict[str, float]:     # Scores by domain
        - diagnosis: float            # Diagnosis domain score
        - workup: float              # Workup domain score
        - op_plan: float            # Operative plan domain score
        - technique: float          # Technique domain score
        - complication: float       # Complication handling score
        - postop: float             # Post-operative care score
    
    # Safety Gates
    hard_safety_gates: SafetyGateStatus  # Hard safety gate results
    heuristic_hits: List[HeuristicHit]  # Heuristic checks that matched
    
    # Feedback
    feedback: Feedback               # Detailed feedback
    
    # Metadata
    evaluated_at: datetime           # When evaluation occurred
    grading_model_version: str       # LLM model version used
    consistency_score: Optional[float]  # Evaluation consistency score (0-1.0)
```

**Usage**:
- Generated after case completion
- Shown to candidate in results page
- Used for learning and improvement

---

### 9. SafetyGateStatus

**Purpose**: Hard safety gate results (must pass)

**Properties**:
```python
class SafetyGateStatus:
    passed: bool                      # Whether all safety gates passed
    failed: List[str]                # List of failed gate IDs
    details: Dict[str, str]          # Explanation for each gate
```

**Usage**:
- Hard safety gates are critical requirements
- If any gate fails, candidate fails the case
- Shown prominently in results

---

### 10. Feedback

**Purpose**: Detailed feedback for candidate

**Properties**:
```python
class Feedback:
    strengths: List[str]             # What candidate did well
    gaps: List[str]                  # Areas for improvement
    action_items: List[str]          # Specific actions to take
    critical_errors: List[str]       # Critical mistakes made
    pearls: List[str]                # Key learning points (from golden_responses)
    pitfalls: List[str]              # Common mistakes to avoid (from golden_responses)
```

**Usage**:
- Educational feedback for candidate
- Helps candidate learn and improve
- Shown in results page

---

### 11. ComplicationBranch

**Purpose**: Optional complication scenario in a case

**Properties**:
```python
class ComplicationBranch:
    id: str                          # Unique complication ID
    trigger: str                     # When complication triggers ("on_intraop", "postop_day3", "explicit_request")
    scenario: str                    # Complication scenario description
    required_actions: List[str]      # Actions candidate should take
    hard_safety_gates: List[str]     # Safety gates for this complication
    new_disclosures: Optional[PhaseDisclosures]  # Additional information revealed
```

**Usage**:
- Optional complication phase in case
- Triggered automatically after Post-op phase (if present)
- Tests candidate's complication handling

---

### 12. Rubric

**Purpose**: Evaluation rubric with domain weights

**Properties**:
```python
class Rubric:
    weights: Dict[str, float]:       # Domain weights (must sum to 100)
        - diagnosis: float           # Diagnosis weight
        - workup: float              # Workup weight
        - op_plan: float             # Operative plan weight
        - technique: float           # Technique weight
        - complication: float         # Complication handling weight
        - postop: float              # Post-operative care weight
    
    hard_safety_gates: List[str]     # List of safety gate IDs that must pass
```

**Usage**:
- Defines how candidate is evaluated
- Weights determine score calculation
- Safety gates define critical requirements

---

### 13. GoldenResponses

**Purpose**: Reference answers for evaluation

**Properties**:
```python
class GoldenResponses:
    pearls: List[str]                # What candidates should know (key learning points)
    pitfalls: List[str]              # Common mistakes to avoid
```

**Usage**:
- Used by LLM judge for evaluation
- Shown to candidate in feedback (after case completion)
- Helps with consistent evaluation

---

### 14. HeuristicCheck

**Purpose**: Fast, deterministic pattern-matching rule

**Properties**:
```python
class HeuristicCheck:
    id: str                          # Unique check ID
    case_id: str                     # Case this check belongs to
    phase: str                       # Phase this check applies to
    check_type: str                  # Check type ("regex", "any_of", "includes", "negative_regex")
    pattern: Optional[str]           # Regex pattern (for regex checks)
    values: Optional[List[str]]      # Values to check (for any_of, includes)
    within_turns: Optional[int]      # Must occur within N turns
    condition: Optional[str]         # Conditional check (e.g., "if tetanus_status != 'up_to_date'")
    description: str                 # Human-readable description
    safety_gate: bool                # Is this a hard safety gate?
```

**Usage**:
- Fast pattern matching for candidate responses
- Used for safety gates
- Used for early detection of key actions
- Examples: "Did candidate mention IV antibiotics within first 2 turns?"

---

## Entity Relationships

```
Case (1) ──→ (N) Phase
Case (1) ──→ (N) ComplicationBranch
Case (1) ──→ (1) Rubric
Case (1) ──→ (1) GoldenResponses
Case (1) ──→ (N) HeuristicCheck

Session (1) ──→ (1) Case
Session (1) ──→ (N) TurnLog
Session (1) ──→ (1) ScoreReport

ScoreReport (1) ──→ (1) SafetyGateStatus
ScoreReport (1) ──→ (1) Feedback
ScoreReport (1) ──→ (N) HeuristicHit
```

---

## Database Collections

### MongoDB Collections

1. **cases** - Case documents
2. **sessions** - Session documents
3. **score_reports** - Score report documents (or embedded in sessions)

### Indexes

**cases collection**:
- `_id` (primary key)
- `created_by` (for filtering by creator)
- `is_active` + `is_published` (for public browsing)
- `specialty` + `difficulty` (for filtering)
- `tags` (for tag-based search)

**sessions collection**:
- `_id` (primary key)
- `user_id` (for user's sessions)
- `case_id` (for case's sessions)
- `status` (for filtering by status)
- `started_at` (for sorting)

---

## Next Steps

1. Review entity definitions
2. Start implementing models (Phase 1, Task 1.3)
3. Add detailed comments in code explaining each property

