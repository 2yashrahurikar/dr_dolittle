# Examiner-Driven Phase Transitions - Implementation Complete

## Overview

Phase transitions can now be **automatically triggered by the examiner** (AI) when it determines the candidate has adequately covered the current phase. This makes the simulation more realistic, as the examiner controls progression just like in real oral boards.

## How It Works

### Flow Diagram

```
Candidate sends message
    ↓
Intent Detector (no phase transition detected)
    ↓
Examiner Generator Node
    ├─→ Generates examiner response
    ├─→ Creates turn log
    └─→ Evaluates phase readiness (NEW!)
    ↓
Phase Readiness Check
    ├─→ Checks if "examiner_determined" is allowed in phase_rules
    ├─→ Evaluates minimum turns, quality, coverage
    └─→ Determines if ready to transition
    ↓
If Ready:
    ├─→ Transitions to next phase
    ├─→ Updates session.current_phase
    ├─→ Records transition in phase_history
    ├─→ Adds transition message to examiner response
    └─→ Updates database
```

### Evaluation Criteria

The `PhaseReadinessAgent` evaluates readiness using:

1. **Heuristic Checks** (Fast):
   - Minimum turn count per phase:
     - Case Intro: 1 turn
     - Workup: 3 turns
     - Op Plan: 2 turns
     - Intraop: 2 turns
     - Complication: 2 turns
     - Post-op: 2 turns
     - Debrief: 2 turns
   - Phase-specific requirements (e.g., Workup requires info requests)
   - Max turns limit (if set in phase_rules)

2. **LLM Evaluation** (Quality Assessment):
   - Evaluates if candidate addressed key objectives
   - Checks discussion depth and quality
   - Determines readiness based on content, not just quantity

### Phase Rules Check

Before evaluating readiness, the system checks:
- Is `"examiner_determined"` in `phase_rules.transition_on`?
- If NO: Skip automatic transition (only manual/NLP transitions allowed)
- If YES: Proceed with readiness evaluation

## Implementation Details

### 1. New Agent: PhaseReadinessAgent

**Location:** `server/app/agents/dialogue/phase_readiness_agent.py`

**Key Methods:**
- `evaluate_readiness()`: Main evaluation method
- `_heuristic_readiness_check()`: Fast heuristic checks
- `_llm_readiness_evaluation()`: Quality-based LLM evaluation

### 2. Updated Dialogue Workflow

**Location:** `server/app/workflows/dialogue_workflow.py`

**Changes:**
- Added `phase_readiness_result` to `DialogueState`
- Added `phase_readiness_check_node()` function
- Added `route_after_examiner()` conditional routing
- Integrated readiness check after examiner generates response

**New Flow:**
```
examiner_generator → [phase_readiness_check | END]
```

### 3. Transition Message

When examiner determines transition is ready:
- Adds natural transition message to examiner response
- Example: "Let's move on to the Op Plan phase. What is your operative plan?"
- Updates turn log phase to new phase
- Records transition in `phase_history` with method `"examiner_determined"`

## Configuration

### Phase Rules

Each phase can enable/disable examiner-driven transitions:

```json
{
  "name": "Workup",
  "phase_rules": {
    "transition_on": ["examiner_determined", "candidate_requests_op_plan"],
    "time_limit_s": 600,
    "max_turns": 10
  }
}
```

**Options for `transition_on`:**
- `"examiner_determined"`: Examiner can auto-transition (NEW!)
- `"candidate_requests_op_plan"`: Candidate must explicitly request
- `"time"`: Time limit triggers transition (not yet implemented)

## Example Flow

### Scenario: Workup → Op Plan (Examiner-Driven)

1. **Candidate sends message:**
   ```
   "I've reviewed the labs and imaging. The patient has osteomyelitis 
   based on the X-ray findings and elevated WBC. I would start IV 
   antibiotics and obtain cultures."
   ```

2. **Examiner generates response:**
   ```
   "Good assessment. You've identified the key findings. What 
   antibiotics would you start, and what cultures would you obtain?"
   ```

3. **Phase Readiness Check:**
   - ✅ Minimum 3 turns in Workup: Met (4 turns)
   - ✅ Key information requested: Met (Labs, Imaging requested)
   - ✅ LLM evaluation: Ready (candidate demonstrated understanding)
   - ✅ `examiner_determined` in phase_rules: Yes

4. **Automatic Transition:**
   - Transitions to "Op Plan"
   - Updates `session.current_phase = "Op Plan"`
   - Adds message: "Let's move on to the Op Plan phase. What is your operative plan?"
   - Records transition in `phase_history`

5. **Final Examiner Response:**
   ```
   "Good assessment. You've identified the key findings. What 
   antibiotics would you start, and what cultures would you obtain?
   
   Let's move on to the Op Plan phase. What is your operative plan?"
   ```

## Benefits

1. **More Realistic**: Mimics real oral boards where examiner controls flow
2. **Better Assessment**: Examiner evaluates readiness before moving on
3. **Automatic Flow**: No manual button clicks needed
4. **Adaptive**: Adjusts based on candidate performance
5. **Quality-Based**: Not just turn count, but quality of discussion

## Current Behavior

### When Examiner-Driven Transitions Work:
- ✅ Phase has `"examiner_determined"` in `transition_on`
- ✅ Minimum turn requirements met
- ✅ LLM evaluation indicates readiness
- ✅ No explicit transition already triggered

### When They Don't Work:
- ❌ Phase doesn't allow `"examiner_determined"`
- ❌ Minimum turns not met
- ❌ LLM evaluation says not ready
- ❌ Candidate already triggered explicit transition

## Manual Override

Candidates can still:
- Click "Next Phase" button (explicit transition)
- Say "ready for next phase" (NLP detection)

These take precedence over examiner-driven transitions.

## Testing

To test examiner-driven transitions:

1. **Start a session** in "Case Intro" phase
2. **Send a few messages** to progress through the phase
3. **Continue until minimum turns met** (e.g., 3 turns for Workup)
4. **Send a message that demonstrates understanding**
5. **Examiner should automatically transition** to next phase in response

## Files Modified

1. ✅ `server/app/agents/dialogue/phase_readiness_agent.py` (NEW)
2. ✅ `server/app/workflows/dialogue_workflow.py` (UPDATED)
3. ✅ `server/app/agents/dialogue/__init__.py` (UPDATED)

## Next Steps (Optional Enhancements)

1. **Time-Based Transitions**: Implement automatic transitions when time limit reached
2. **Configurable Minimum Turns**: Allow per-phase configuration of minimum turns
3. **Transition Confidence Threshold**: Only transition if confidence > threshold
4. **Phase-Specific Requirements**: Define required topics/actions per phase
5. **Transition Feedback**: Show examiner's reasoning for transition decision

