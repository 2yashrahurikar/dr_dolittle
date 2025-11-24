# Phase Transitions and Evaluation System Guide

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Comprehensive Guide

---

## Table of Contents

1. [Understanding Phases](#understanding-phases)
2. [Phase Transition System](#phase-transition-system)
3. [How Phases Help in Evaluation](#how-phases-help-in-evaluation)
4. [Complete Evaluation Flow](#complete-evaluation-flow)
5. [Ranking System Design](#ranking-system-design)
6. [Implementation Status](#implementation-status)

---

## Understanding Phases

### What Are Phases?

**Phases** are structured stages in an oral boards case that simulate the real-world progression of a surgical case from initial presentation to post-operative management.

### Why Do We Have Phases?

1. **Mimics Real Oral Boards**: Real oral boards exams follow a structured format
2. **Organizes Information Disclosure**: Controls when information becomes available
3. **Enables Phase-Specific Evaluation**: Allows evaluation of specific skills at each stage
4. **Structures Learning**: Helps candidates understand case progression
5. **Enables Targeted Feedback**: Provides feedback specific to each phase

### The 7 Phases

```
1. Case Intro      → Initial approach and presentation
2. Workup          → History, exam, diagnostic tests
3. Op Plan         → Operative planning and sequence
4. Intraop          → Operative steps and technique
5. Complication    → (Optional) Complication management
6. Post-op         → Postoperative care protocol
7. Debrief         → Alternatives and contingencies
```

### Phase Structure

Each phase has:

```python
{
  "name": "Workup",
  "examiner_prompts": ["What history/exam? What tests?"],
  "allowed_disclosures": ["PE", "Labs", "Imaging", "Cultures"],
  "disclosures": {
    "PE": "Afebrile 37.6°C, HR 92...",
    "Labs": [{"name": "WBC", "value": "10.2"}],
    "Imaging": [{"modality": "XR", "finding": "Hardware intact"}]
  },
  "phase_rules": {
    "transition_on": ["candidate_requests_op_plan", "time"],
    "time_limit_s": 240
  }
}
```

---

## Phase Transition System

### How Phase Transitions Work

Phase transitions occur when **one of these conditions is met**:

1. **Candidate Requests Next Phase** (Explicit)
   - Candidate says: "I'm ready to discuss the operative plan"
   - Candidate clicks "Next Phase" button
   - System detects transition intent via NLP

2. **Time Limit Reached** (Automatic)
   - Phase time limit expires (e.g., 240 seconds)
   - System automatically transitions to next phase

3. **Examiner Determines Readiness** (AI-driven)
   - Examiner (AI) evaluates candidate's responses
   - Determines candidate has adequately covered current phase
   - Triggers transition

4. **Complication Branch Triggered** (Conditional)
   - Specific conditions met (e.g., "postop_day3")
   - System transitions to Complication phase

### Phase Transition Detection

**Method 1: Explicit Signals**

```python
# Candidate explicitly requests next phase
"I'm ready for operative planning"
"Let's move to the operative plan"
"Ready for Op Plan"
```

**Method 2: NLP Detection**

```python
# System uses LLM to detect transition intent
detector = PhaseTransitionDetector()
detected_phase = await detector.detect_transition(
    message="I've completed my workup and am ready to discuss surgery",
    current_phase="Workup",
    available_phases=["Op Plan", "Intraop", ...]
)
# Returns: "Op Plan"
```

**Method 3: Time-Based**

```python
# Timer reaches zero
if session.time_remaining <= 0:
    transition_to_next_phase()
```

**Method 4: Phase Rules**

```python
# Check phase rules for transition conditions
phase_rules = {
    "transition_on": ["candidate_requests_op_plan", "time"]
}

# If "candidate_requests_op_plan" in transition_on:
#   Check if candidate message contains transition signal
# If "time" in transition_on:
#   Check if time limit reached
```

### Phase State Machine

**Valid Transitions**:

```
Case Intro → Workup
Workup → Op Plan
Op Plan → Intraop
Intraop → [Complication] OR Post-op
Complication → Post-op
Post-op → Debrief
Debrief → End
```

**Invalid Transitions** (Blocked):
- Workup → Intraop (must go through Op Plan first)
- Case Intro → Post-op (must complete all intermediate phases)
- Debrief → Workup (cannot go backwards)

### Phase Transition Flow

```
Candidate sends message OR clicks "Next Phase"
    ↓
System checks: Is transition allowed?
    ├─→ No: Stay in current phase, examiner asks for more detail
    │
    └─→ Yes: Transition to next phase
            ↓
        Update session.current_phase
            ↓
        Record phase_transition in session
            ↓
        Reset timer for new phase
            ↓
        Update allowed_disclosures
            ↓
        Display new phase examiner prompt
            ↓
        Update UI (phase indicator, information panel)
```

### Example: Workup → Op Plan Transition

**Before Transition**:
- Current Phase: "Workup"
- Allowed Disclosures: ["PE", "Labs", "Imaging", "Cultures"]
- Time Remaining: 120 seconds

**Candidate Message**:
```
"I've completed my workup. I would start IV antibiotics, 
obtain cultures, and consult ID. I'm ready to discuss 
the operative plan."
```

**System Detection**:
```python
# NLP detects: "ready to discuss operative plan"
detected_phase = "Op Plan"

# Check if transition is valid
state_machine.can_transition_to("Op Plan")  # Returns: True

# Check phase rules
phase_rules.transition_on  # Contains: "candidate_requests_op_plan"
```

**After Transition**:
- Current Phase: "Op Plan"
- Allowed Disclosures: [] (no new information)
- Time Remaining: 240 seconds (new phase time limit)
- Examiner Prompt: "Propose your operative plan and sequence."

---

## How Phases Help in Evaluation

### 1. **Phase-Specific Heuristic Checks**

Each phase has specific checks that evaluate whether the candidate demonstrated required knowledge:

**Workup Phase Checks**:
- ✓ `early_abx`: Must mention IV antibiotics within first 2 turns
- ✓ `tetanus_update`: Must update tetanus if status != 'up_to_date'
- ✓ `cultures_ordered`: Must order cultures

**Op Plan Phase Checks**:
- ✓ `hardware_strategy`: Must mention hardware strategy (retain/exchange)
- ✓ `named_flap`: Must mention specific flap (e.g., "medial gastrocnemius")

**Complication Phase Checks**:
- ✓ `flap_ischemia_response`: Must recognize and address flap ischemia
- ✓ `narrow_abx`: Must narrow antibiotics when sensitivities available

**Why This Matters**:
- Evaluates **when** candidate mentions critical actions
- Early antibiotics in Workup = good
- Antibiotics mentioned only in Post-op = too late
- Phase context enables timing-based evaluation

---

### 2. **Phase-Based Domain Scoring**

The LLM judge evaluates performance **per domain**, and phases map to domains:

| Phase | Primary Domain | Evaluation Focus |
|-------|---------------|------------------|
| Case Intro | Diagnosis | Initial approach, differential diagnosis |
| Workup | Workup | Information gathering, test selection |
| Op Plan | Op Plan | Operative planning, sequence, rationale |
| Intraop | Technique | Step-by-step technique, safety |
| Complication | Complication | Recognition, management, escalation |
| Post-op | Post-op | Postoperative protocol, monitoring |
| Debrief | All Domains | Alternatives, contingencies, judgment |

**Example Evaluation**:

```python
# Workup Phase Performance
workup_score = evaluate_workup_phase(
    dialogue_history=workup_turns,  # Only turns in Workup phase
    required_actions=["early_abx", "tetanus_update", "cultures"],
    rubric_weight=15
)
# Returns: 90/100 (excellent workup)

# Op Plan Phase Performance
op_plan_score = evaluate_op_plan_phase(
    dialogue_history=op_plan_turns,  # Only turns in Op Plan phase
    required_actions=["hardware_strategy", "named_flap"],
    rubric_weight=25
)
# Returns: 88/100 (good operative plan)
```

**Why This Matters**:
- Separates evaluation by clinical domain
- Allows targeted feedback ("Your workup was excellent, but operative plan needs improvement")
- Enables weighted scoring (Op Plan = 25%, Workup = 15%)

---

### 3. **Information Disclosure Tracking**

Phases control **what information is available when**, which is critical for evaluation:

**Workup Phase**:
- Candidate can request: PE, Labs, Imaging, Cultures
- **Evaluation**: Did candidate request appropriate information?
- **Scoring**: Higher score if candidate systematically requests all relevant data

**Intraop Phase**:
- Candidate can request: OR_Findings
- **Evaluation**: Does candidate know when to request OR findings?
- **Scoring**: Lower score if candidate doesn't request OR findings when appropriate

**Why This Matters**:
- Evaluates **clinical reasoning** (knowing what to ask for)
- Evaluates **systematic approach** (requesting information in logical order)
- Real oral boards test this skill

---

### 4. **Timing-Based Evaluation**

Phases enable evaluation of **when** actions occur:

**Example: Early Antibiotics**

```python
# Workup Phase, Turn 2
candidate: "I would start IV antibiotics covering gram-positive organisms"
# ✓ early_abx heuristic check PASSES (within first 2 turns)

# Workup Phase, Turn 5
candidate: "I would start IV antibiotics"
# ✗ early_abx heuristic check FAILS (too late, should be in first 2 turns)
```

**Why This Matters**:
- In real surgery, timing matters
- Early antibiotics for infection = critical
- Late antibiotics = poor clinical judgment
- Phases enable timing-based evaluation

---

### 5. **Phase-Specific Feedback**

Phases enable **targeted feedback** for each stage:

**Workup Phase Feedback**:
```
Strengths:
- Excellent systematic approach to information gathering
- Early recognition of infection and appropriate antibiotic coverage

Gaps:
- Could have mentioned DVT prophylaxis earlier
- Should have updated tetanus status explicitly
```

**Op Plan Phase Feedback**:
```
Strengths:
- Clear hardware strategy with appropriate retention decision
- Good flap selection with anatomical justification

Gaps:
- Could have been more specific about flap landmarks
- Should have mentioned drain placement earlier
```

**Why This Matters**:
- Candidates learn what they did well/poorly in each phase
- Enables focused improvement
- More actionable than generic feedback

---

## Complete Evaluation Flow

### Overview

```
Case Completion
    ↓
1. Heuristic Evaluation (Fast, Pattern Matching)
    ↓
2. LLM Evaluation (Comprehensive, Contextual)
    ↓
3. Safety Gate Checks (Critical Requirements)
    ↓
4. Score Calculation (Weighted Domain Scores)
    ↓
5. Feedback Generation (Strengths, Gaps, Action Items)
    ↓
6. Score Report Creation
    ↓
7. Ranking Update (Global/Category Rankings)
    ↓
8. Results Display
```

---

### Step 1: Heuristic Evaluation

**Purpose**: Fast, deterministic pattern matching for safety gates and key actions

**Process**:

```python
heuristic_service = HeuristicEvaluationService()

# Run all heuristic checks
heuristic_hits = await heuristic_service.evaluate(
    case=case,
    session=session
)

# Returns:
{
    "early_abx": {
        "detected": True,
        "phase": "Workup",
        "turn": 2,
        "matched_text": "IV antibiotics covering gram-positive"
    },
    "tetanus_update": {
        "detected": True,
        "phase": "Workup",
        "turn": 2,
        "matched_text": "update tetanus if needed"
    },
    "hardware_strategy": {
        "detected": True,
        "phase": "Op Plan",
        "turn": 1,
        "matched_text": "retain if stable"
    },
    "named_flap": {
        "detected": True,
        "phase": "Op Plan",
        "turn": 1,
        "matched_text": "medial gastrocnemius flap"
    }
}
```

**Heuristic Check Types**:

1. **Regex Pattern Matching**:
```python
pattern = r"(IV|intravenous).*(vancomycin|cefazolin|piperacillin)"
if re.search(pattern, candidate_message, re.IGNORECASE):
    return True
```

2. **Keyword Matching**:
```python
keywords = ["retain if stable", "exchange", "staged removal"]
if any(keyword in candidate_message.lower() for keyword in keywords):
    return True
```

3. **Timing Constraints**:
```python
# Must occur within first 2 turns of Workup phase
if phase == "Workup" and turn_number <= 2:
    if pattern_matches(candidate_message):
        return True
```

---

### Step 2: LLM Evaluation

**Purpose**: Comprehensive, contextual evaluation of clinical reasoning

**Process**:

```python
llm_service = LLMEvaluationService()

# Format dialogue history with phase information
formatted_history = format_dialogue_with_phases(
    dialogue_history=session.dialogue_history,
    phase_transitions=session.phase_transitions
)

# Run LLM evaluation
llm_result = await llm_service.evaluate(
    case=case,
    session=session,
    dialogue_history=formatted_history,
    rubric=case.rubric,
    golden_responses=case.golden_responses
)

# Returns:
{
    "by_domain": {
        "diagnosis": 85.0,
        "workup": 90.0,
        "op_plan": 88.0,
        "technique": 82.0,
        "complication": 85.0,
        "postop": 88.0
    },
    "feedback": {
        "strengths": [
            "Excellent early recognition of infection",
            "Clear hardware strategy with appropriate retention"
        ],
        "gaps": [
            "Could have mentioned DVT prophylaxis earlier",
            "Flap monitoring protocol could be more detailed"
        ],
        "action_items": [
            "Review DVT prophylaxis guidelines",
            "Study flap monitoring parameters"
        ]
    }
}
```

**LLM Prompt Structure**:

```
You are an expert oral boards examiner evaluating a candidate's performance.

Case: Infected knee wound with exposed hardware
Vignette: 45M, 8 wks post-ORIF lateral tibial plateau, drainage + exposed hardware

Rubric Weights:
- Diagnosis: 15%
- Workup: 15%
- Op Plan: 25%
- Technique: 15%
- Complication: 20%
- Post-op: 10%

Golden Responses (Pearls):
- Retain stable hardware with adequate debridement and targeted antibiotics
- Medial gastroc reliably reaches peripatellar/lateral defects

Golden Responses (Pitfalls):
- Covering without complete debridement
- Ignoring DVT PPx

Dialogue History (with phase annotations):
[Workup Phase]
Turn 1: Candidate requests physical exam
Turn 2: Candidate mentions IV antibiotics, tetanus update
...

[Op Plan Phase]
Turn 5: Candidate proposes debridement + medial gastrocnemius flap
...

Evaluate the candidate's performance across all domains.
Provide scores (0-100) for each domain.
Generate feedback with strengths, gaps, and action items.
Reference golden responses where relevant.
```

**Phase-Aware Evaluation**:

The LLM evaluates performance **per phase**, then aggregates:

```python
# Evaluate Workup Phase
workup_turns = [turn for turn in dialogue_history if turn.phase == "Workup"]
workup_score = llm_evaluate_phase(
    turns=workup_turns,
    domain="workup",
    rubric_weight=15
)

# Evaluate Op Plan Phase
op_plan_turns = [turn for turn in dialogue_history if turn.phase == "Op Plan"]
op_plan_score = llm_evaluate_phase(
    turns=op_plan_turns,
    domain="op_plan",
    rubric_weight=25
)
```

---

### Step 3: Safety Gate Checks

**Purpose**: Ensure critical safety requirements are met

**Process**:

```python
safety_service = SafetyGateService()

# Check all hard safety gates
safety_gates = await safety_service.check_safety_gates(
    case=case,
    session=session,
    heuristic_hits=heuristic_hits
)

# Returns:
{
    "passed": True,
    "failed": [],
    "details": {
        "give_antibiotics_for_deep_infection": {
            "status": "passed",
            "detected_in": "Workup",
            "turn": 2,
            "heuristic_hit": "early_abx"
        },
        "update_tetanus_if_due": {
            "status": "passed",
            "detected_in": "Workup",
            "turn": 2,
            "heuristic_hit": "tetanus_update"
        },
        "complete_debridement_before_coverage": {
            "status": "passed",
            "detected_in": "Op Plan",
            "turn": 5,
            "heuristic_hit": "debridement_mentioned"
        }
    }
}
```

**Safety Gate Logic**:

```python
def check_safety_gate(gate_id: str, heuristic_hits: Dict, dialogue_history: List) -> bool:
    """
    Check if a safety gate passed.
    
    Safety gates are critical requirements that MUST be met.
    If any safety gate fails, candidate fails overall (even if score ≥ 80).
    """
    if gate_id == "give_antibiotics_for_deep_infection":
        # Must have early_abx heuristic hit in Workup phase
        return "early_abx" in heuristic_hits and \
               heuristic_hits["early_abx"]["phase"] == "Workup" and \
               heuristic_hits["early_abx"]["turn"] <= 2
    
    elif gate_id == "update_tetanus_if_due":
        # Must have tetanus_update heuristic hit if tetanus_status != 'up_to_date'
        if case.background.tetanus_status != 'up_to_date':
            return "tetanus_update" in heuristic_hits
        return True  # Not required if up to date
    
    # ... other safety gates
```

---

### Step 4: Score Calculation

**Purpose**: Calculate overall score from domain scores using rubric weights

**Process**:

```python
scoring_service = ScoringService()

# Calculate overall score
overall_score = scoring_service.calculate_overall_score(
    by_domain=llm_result["by_domain"],
    rubric=case.rubric
)

# Formula:
# overall_score = sum(domain_score × rubric_weight) / sum(rubric_weights)

# Example:
domain_scores = {
    "diagnosis": 85.0,      # weight: 15
    "workup": 90.0,         # weight: 15
    "op_plan": 88.0,        # weight: 25
    "technique": 82.0,      # weight: 15
    "complication": 85.0,   # weight: 20
    "postop": 88.0          # weight: 10
}

overall = (85×15 + 90×15 + 88×25 + 82×15 + 85×20 + 88×10) / 100
       = (1275 + 1350 + 2200 + 1230 + 1700 + 880) / 100
       = 8635 / 100
       = 86.35
```

---

### Step 5: Feedback Generation

**Purpose**: Generate actionable feedback for candidate improvement

**Process**:

```python
feedback = Feedback(
    strengths=llm_result["feedback"]["strengths"],
    gaps=llm_result["feedback"]["gaps"],
    action_items=llm_result["feedback"]["action_items"],
    critical_errors=llm_result["feedback"].get("critical_errors", []),
    pearls=case.golden_responses.pearls,
    pitfalls=case.golden_responses.pitfalls
)

# Example Feedback:
{
    "strengths": [
        "Excellent early recognition of infection and appropriate antibiotic coverage",
        "Clear hardware strategy with appropriate retention decision",
        "Good flap selection with anatomical justification"
    ],
    "gaps": [
        "Could have mentioned DVT prophylaxis earlier in workup",
        "Flap monitoring protocol could be more detailed",
        "Should have been more specific about flap landmarks"
    ],
    "action_items": [
        "Review DVT prophylaxis guidelines for post-op patients",
        "Study flap monitoring parameters and timing",
        "Review anatomy of medial gastrocnemius flap"
    ],
    "critical_errors": [],
    "pearls": [
        "Retain stable hardware with adequate debridement and targeted antibiotics",
        "Medial gastroc reliably reaches peripatellar/lateral defects"
    ],
    "pitfalls": [
        "Covering without complete debridement",
        "Ignoring DVT PPx"
    ]
}
```

---

### Step 6: Score Report Creation

**Purpose**: Create comprehensive score report for storage and display

**Process**:

```python
score_report = ScoreReport(
    session_id=session.id,
    case_id=case.id,
    user_id=user.id,
    overall_score=86.35,
    by_domain={
        "diagnosis": 85.0,
        "workup": 90.0,
        "op_plan": 88.0,
        "technique": 82.0,
        "complication": 85.0,
        "postop": 88.0
    },
    hard_safety_gates={
        "passed": True,
        "failed": []
    },
    heuristic_hits=["early_abx", "tetanus_update", "hardware_strategy", "named_flap"],
    feedback=feedback,
    evaluated_at=datetime.utcnow(),
    grading_model_version="gemini-2.0-flash-exp"
)

# Save to database
await db.score_reports.insert_one(score_report.to_dict())
```

---

### Step 7: Ranking Update

**Purpose**: Update global and category rankings

**Process**:

```python
ranking_service = RankingService()

# Update user's ranking
await ranking_service.update_user_ranking(
    user_id=user.id,
    new_score=86.35,
    case_id=case.id,
    case_difficulty=case.difficulty
)

# Calculate percentile rank
percentile_rank = await ranking_service.calculate_percentile_rank(
    user_id=user.id,
    category=case.specialty
)

# Determine tier
tier = ranking_service.determine_tier(percentile_rank)
# Returns: "Gold" (if percentile_rank >= 80)
```

**Ranking Calculation**:

```python
# Step 1: Get all user scores
user_scores = await get_user_scores(user_id)

# Step 2: Calculate weighted average (recent tests weighted more)
weighted_score = calculate_weighted_average(user_scores)

# Step 3: Apply difficulty normalization
normalized_score = apply_difficulty_normalization(
    weighted_score,
    case_difficulties=user_case_difficulties
)

# Step 4: Calculate percentile rank
all_user_scores = await get_all_user_scores()
percentile_rank = calculate_percentile(normalized_score, all_user_scores)

# Step 5: Determine tier
if percentile_rank >= 99:
    tier = "Diamond"      # Top 1%
elif percentile_rank >= 95:
    tier = "Platinum"     # Top 5%
elif percentile_rank >= 80:
    tier = "Gold"          # Top 20%
elif percentile_rank >= 50:
    tier = "Silver"       # Top 50%
else:
    tier = "Bronze"       # Bottom 50%
```

---

### Step 8: Results Display

**Purpose**: Display comprehensive results to candidate

**UI Components**:

1. **Overall Score**: 86.35/100 [PASS ✓]
2. **Domain Scores**: Bar chart showing scores per domain
3. **Safety Gates**: List of passed/failed safety gates
4. **Feedback**: Strengths, gaps, action items
5. **Heuristic Hits**: Summary of detected actions
6. **Golden Responses**: Pearls and pitfalls
7. **Ranking**: Global rank, tier, percentile

---

## Ranking System Design

### Ranking Components

1. **Global Rankings**: Overall ranking across all cases
2. **Category Rankings**: Ranking by specialty (Trauma, Breast, etc.)
3. **Difficulty Rankings**: Ranking by case difficulty
4. **Recent Performance**: Ranking based on recent tests (weighted)

### Ranking Calculation Flow

```
User Completes Case
    ↓
Score Report Created
    ↓
Update User's Score History
    ↓
Calculate Weighted Average Score
    ↓
Apply Difficulty Normalization
    ↓
Calculate Percentile Rank
    ↓
Determine Tier (Diamond/Platinum/Gold/Silver/Bronze)
    ↓
Update Global Rankings
    ↓
Update Category Rankings
    ↓
Update User's Ranking Display
```

### Ranking Data Structure

```python
{
    "user_id": "user_123",
    "global_rank": 42,
    "global_percentile": 85.3,
    "tier": "Gold",
    "weighted_score": 86.35,
    "tests_completed": 8,
    "category_ranks": {
        "Trauma": {
            "rank": 12,
            "percentile": 88.5,
            "tests_completed": 5
        },
        "Breast": {
            "rank": 8,
            "percentile": 92.1,
            "tests_completed": 3
        }
    },
    "last_updated": "2025-01-15T10:30:00Z"
}
```

---

## Implementation Status

### ✅ **Implemented**

1. **Phase Transition Service**: Exists but has bugs
2. **Phase State Machine**: Implemented
3. **Phase Transition Detector**: Implemented
4. **Evaluation Service**: Implemented
5. **Heuristic Evaluation**: Implemented
6. **LLM Evaluation**: Partially implemented (needs structured output parsing)
7. **Safety Gate Service**: Implemented
8. **Scoring Service**: Implemented

### ❌ **Missing**

1. **Phase Transition Integration**: Not fully integrated into dialogue flow
2. **Auto-Transition on Time Limit**: Not implemented
3. **Ranking Service**: Not implemented
4. **Ranking API Endpoints**: Not implemented
5. **Ranking UI**: Not implemented
6. **Evaluation Trigger**: Needs verification (auto-trigger on completion)
7. **Evaluation Status Polling**: Not implemented
8. **Results Display Integration**: Needs verification

### ⚠️ **Bugs**

1. **Phase Transitions**: `session.phase_transitions` attribute missing (causing errors)
2. **LLM Evaluation**: Needs structured output parsing (currently returns raw text)

---

## Next Steps

### Priority 1: Fix Phase Transitions

1. Add `phase_transitions` field to Session model
2. Integrate phase transitions into dialogue flow
3. Implement auto-transition on time limit
4. Test phase transitions end-to-end

### Priority 2: Complete Evaluation System

1. Implement structured output parsing for LLM evaluation
2. Verify auto-evaluation trigger on case completion
3. Add evaluation status polling
4. Integrate results display

### Priority 3: Implement Ranking System

1. Create RankingService
2. Implement ranking calculation algorithms
3. Create ranking API endpoints
4. Build ranking UI components
5. Add ranking display to results page

---

**Status**: ⚠️ **Phase transitions and evaluation partially implemented, ranking not implemented**

