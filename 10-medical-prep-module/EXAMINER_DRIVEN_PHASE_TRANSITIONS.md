# Examiner-Driven Phase Transitions - Implementation Plan

## Overview

Currently, phase transitions are only triggered by:
1. **Explicit user action** (button clicks)
2. **NLP detection** (from candidate messages)

We need to add **examiner-driven transitions** where the AI examiner automatically determines when the candidate has adequately covered the current phase and transitions to the next phase.

## Current State

- Phase rules support `"examiner_determined"` in `transition_on` array
- But this is not actually implemented - no logic checks examiner readiness
- Examiner generates responses but doesn't evaluate phase completion

## Implementation Requirements

### 1. **Phase Readiness Evaluator Agent**

Create a new agent that evaluates if the current phase is complete:

**Location:** `server/app/agents/dialogue/phase_readiness_agent.py`

**Responsibilities:**
- Evaluate if candidate has adequately covered current phase
- Check phase-specific requirements
- Determine if examiner should transition
- Return readiness score and recommendation

**Evaluation Criteria:**
- Number of turns in current phase (minimum threshold)
- Key topics covered (phase-specific)
- Information requests made (if applicable)
- Quality of candidate responses
- Time spent in phase (optional)

### 2. **Enhanced Examiner Service**

Modify examiner to:
- Include phase readiness evaluation in response generation
- Signal transition intent in response
- Generate transition messages when moving to next phase

**Changes needed:**
- Add phase readiness check to examiner prompt
- Include transition decision in examiner response
- Parse examiner response for transition signals

### 3. **Dialogue Workflow Updates**

Add new node to workflow:

```
Current Flow:
Intent Detector → [Information Handler | Transition Handler | Examiner Generator] → END

New Flow:
Intent Detector → [Information Handler | Transition Handler | Examiner Generator] 
    → Phase Readiness Checker → [Transition Handler (if ready) | END]
```

### 4. **Phase Rules Enforcement**

Check `phase_rules.transition_on` to see if `"examiner_determined"` is allowed:
- If yes: Run phase readiness evaluation
- If no: Skip automatic transition

## Implementation Steps

### Step 1: Create Phase Readiness Evaluator Agent

```python
class PhaseReadinessAgent:
    async def evaluate_readiness(
        self,
        session: Session,
        case: Case,
        current_phase: str,
        dialogue_history: List[Dict]
    ) -> Dict[str, Any]:
        """
        Evaluate if current phase is ready for transition.
        
        Returns:
            {
                "is_ready": bool,
                "confidence": float,
                "reason": str,
                "next_phase": str | None
            }
        """
```

### Step 2: Enhance Examiner Service

Add to examiner prompt:
```
After your response, evaluate if the candidate has adequately covered this phase.
If ready to transition, include: [TRANSITION_TO_NEXT_PHASE]
```

### Step 3: Add Phase Readiness Check Node

Add to dialogue workflow:
```python
async def phase_readiness_check_node(state: DialogueState) -> DialogueState:
    # Check if examiner_determined is allowed
    # Run PhaseReadinessAgent
    # If ready, trigger transition
```

### Step 4: Update Workflow Routing

Add conditional edge after examiner_generator:
- If phase ready → transition_handler
- Else → END

## Detailed Implementation

### Phase Readiness Evaluation Logic

For each phase, check:

**Case Intro:**
- Minimum 1-2 turns
- Candidate has acknowledged case
- Candidate has started assessment

**Workup:**
- Minimum 3-5 turns
- Candidate has requested key information (PE, Labs, Imaging)
- Candidate has discussed workup approach

**Op Plan:**
- Minimum 2-4 turns
- Candidate has proposed operative plan
- Candidate has discussed sequence/rationale

**Intraop:**
- Minimum 2-4 turns
- Candidate has discussed technique
- Candidate has addressed key steps

**Post-op:**
- Minimum 2-3 turns
- Candidate has discussed post-op protocol
- Candidate has addressed monitoring

**Debrief:**
- Minimum 2-3 turns
- Candidate has discussed alternatives
- Candidate has addressed contingencies

## Configuration

Add to phase configuration:
```json
{
  "name": "Workup",
  "phase_rules": {
    "transition_on": ["examiner_determined", "candidate_requests_op_plan"],
    "min_turns": 3,
    "required_topics": ["physical_exam", "labs", "imaging"],
    "time_limit_s": 600
  }
}
```

## Benefits

1. **More Realistic**: Mimics real oral boards where examiner controls progression
2. **Better Assessment**: Examiner evaluates readiness before moving on
3. **Automatic Flow**: No manual button clicks needed
4. **Adaptive**: Adjusts based on candidate performance

## Considerations

1. **Minimum Turns**: Ensure candidate has enough turns to demonstrate knowledge
2. **Quality Check**: Not just quantity, but quality of responses
3. **Flexibility**: Allow candidate to request transition if they're ready early
4. **Transparency**: Show examiner's reasoning for transition

