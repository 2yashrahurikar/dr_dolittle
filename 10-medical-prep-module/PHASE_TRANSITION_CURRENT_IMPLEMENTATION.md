# Phase Transition System - Current Implementation

## Overview

Phase transitions allow candidates to move through the oral boards simulation phases: **Case Intro → Workup → Op Plan → Intraop → [Complication?] → Post-op → Debrief**.

## How Phase Transitions Work

### 1. **Trigger Methods**

Phase transitions can be triggered in **three ways**:

#### A. **Explicit User Action** (Frontend Button)
- User clicks "Next Phase" button in the UI
- Calls API: `POST /medical-prep/dialogue/sessions/{session_id}/transition/next`
- Transitions to the next phase in sequence

#### B. **Explicit Phase Selection** (Frontend Button)
- User clicks on a specific phase in the phase indicator
- Calls API: `POST /medical-prep/dialogue/sessions/{session_id}/transition`
- Transitions to the specified phase (if allowed)

#### C. **Automatic Detection from Message** (NLP)
- Candidate's message contains transition intent
- Detected during message processing in the dialogue workflow
- Automatically transitions if intent is detected

### 2. **Phase Transition Detection Flow**

When a candidate sends a message, the system checks for phase transition intent:

```
Candidate sends message
    ↓
Intent Detector Agent analyzes message
    ├─→ Detects "information_request" → Handle info disclosure
    ├─→ Detects "phase_transition" → Trigger phase transition
    └─→ Detects "regular_response" → Generate examiner response
```

**Detection Methods:**

1. **Explicit Signal Detection** (Fast, keyword-based)
   - Looks for keywords like: "next phase", "move on", "ready for operative plan", etc.
   - Checks phase-specific keywords:
     - "Op Plan": "operative plan", "surgical plan", "operation plan"
     - "Intraop": "intraoperative", "during surgery", "in the or"
     - "Post-op": "post-operative", "after surgery", "recovery"
     - "Debrief": "debrief", "wrap up", "summary"
     - "Complication": "complication", "what if", "problem"

2. **NLP Detection** (LLM-based, for natural language)
   - Uses LLM to detect transition intent from natural language
   - Example: "I've completed my workup and am ready to discuss surgery"
   - LLM analyzes and returns target phase name or "next"

### 3. **Phase Transition Validation**

Before transitioning, the system validates:

1. **Session Status**: Session must be `in_progress`
2. **State Machine Validation**: 
   - Can only move forward (or stay in same phase)
   - Cannot skip phases (e.g., Workup → Intraop is blocked)
   - Target phase must exist in the case
3. **Phase Rules**: Checks if transition is allowed based on phase configuration

**Standard Phase Order:**
```
Case Intro → Workup → Op Plan → Intraop → [Complication?] → Post-op → Debrief
```

**Invalid Transitions (Blocked):**
- Workup → Intraop (must go through Op Plan first)
- Case Intro → Post-op (must complete intermediate phases)
- Debrief → Workup (cannot go backwards)

### 4. **Phase Transition Process**

When a transition is triggered:

```python
1. Validate transition (state machine checks)
   ↓
2. Get phase configuration for target phase
   ↓
3. Record phase transition in session:
   - from_phase: Current phase
   - to_phase: Target phase
   - transition_method: "explicit", "nlp", or "examiner"
   - timestamp: When transition occurred
   - turn_number: Turn when transition occurred
   ↓
4. Update session state:
   - session.current_phase = target_phase
   - session.phase_transitions.append(transition_record)
   ↓
5. Update database
   ↓
6. Return transition result
```

### 5. **Integration with Dialogue Workflow**

In the **LangGraph dialogue workflow**, phase transitions are handled as follows:

```
Dialogue Workflow:
    ↓
Intent Detection Node
    ├─→ Detects "phase_transition" intent
    └─→ Sets detected_value = target_phase
    ↓
Transition Handler Node (if phase_transition detected)
    ├─→ Calls PhaseTransitionAgent.transition_to()
    ├─→ Updates session.current_phase
    └─→ Records transition in session.phase_transitions
    ↓
Examiner Generator Node
    ├─→ Generates examiner response for NEW phase
    ├─→ Creates turn log with updated phase
    └─→ Updates session in database
```

### 6. **API Endpoints**

#### A. Transition to Specific Phase
```http
POST /api/v1/medical-prep/dialogue/sessions/{session_id}/transition
Body: {
  "target_phase": "Op Plan",
  "session_id": "..."
}
```

#### B. Transition to Next Phase
```http
POST /api/v1/medical-prep/dialogue/sessions/{session_id}/transition/next
```

### 7. **Frontend Integration**

The frontend provides two ways to trigger transitions:

1. **"Next Phase" Button**: Calls `transitionToNextPhase(sessionId)`
2. **Phase Indicator**: Clicking a future phase calls `transitionToPhase(sessionId, phaseName)`

Both are handled in:
- `client/app/medical-prep/cases/[id]/simulate/page.tsx`
- `client/components/medical-prep/PhaseIndicator.tsx`
- `client/components/medical-prep/DialogueInterface.tsx`

### 8. **Phase Configuration**

Each phase in a case has configuration:

```json
{
  "name": "Workup",
  "examiner_prompts": ["What history/exam? What tests?"],
  "allowed_disclosures": ["PE", "Labs", "Imaging", "Cultures"],
  "phase_rules": {
    "transition_on": ["candidate_requests_op_plan", "time"],
    "time_limit_s": 600
  }
}
```

**Phase Rules:**
- `transition_on`: Conditions that allow transition
  - `"candidate_requests_op_plan"`: Candidate explicitly requests next phase
  - `"time"`: Time limit reached
  - `"examiner_determined"`: Examiner decides to transition
- `time_limit_s`: Time limit in seconds (0 = no limit)
- `max_turns`: Optional turn limit for this phase

### 9. **Current Limitations & Issues**

1. **Session Model Issue**: 
   - Code references `session.phase_transitions` but Session model uses `phase_history`
   - This causes `AttributeError: 'Session' object has no attribute 'phase_transitions'`
   - **Fix needed**: Align model attributes

2. **No Automatic Time-Based Transitions**:
   - Time limits are defined but not enforced
   - Timer agent exists but doesn't trigger transitions

3. **No Examiner-Driven Transitions**:
   - Examiner cannot automatically transition based on candidate readiness
   - Only candidate-initiated or explicit transitions work

4. **Phase Rules Not Fully Enforced**:
   - `transition_on` rules are defined but not checked during transitions
   - System allows transitions regardless of phase rules

### 10. **Key Files**

**Backend:**
- `server/app/services/medical_prep/phase_transition_service.py` - Main transition logic
- `server/app/utils/medical_prep/phase_transition_detector.py` - Intent detection
- `server/app/utils/medical_prep/phase_state_machine.py` - State machine validation
- `server/app/agents/dialogue/phase_transition_agent.py` - Agent wrapper
- `server/app/workflows/dialogue_workflow.py` - Workflow integration
- `server/app/api/routes/medical_prep/dialogue.py` - API endpoints

**Frontend:**
- `client/app/medical-prep/cases/[id]/simulate/page.tsx` - Simulation page
- `client/components/medical-prep/PhaseIndicator.tsx` - Phase UI
- `client/components/medical-prep/DialogueInterface.tsx` - Dialogue UI
- `client/lib/api/medical-prep/dialogue.ts` - API client

## Summary

**Current State:**
- ✅ Explicit transitions work (button clicks)
- ✅ NLP detection works (from messages)
- ✅ State machine validation works
- ✅ Phase history is recorded
- ❌ Time-based transitions not implemented
- ❌ Examiner-driven transitions not implemented
- ❌ Phase rules not fully enforced
- ❌ Session model attribute mismatch (`phase_transitions` vs `phase_history`)

**Next Steps:**
1. Fix Session model attribute mismatch
2. Implement time-based automatic transitions
3. Implement examiner-driven transitions
4. Enforce phase rules during transitions

