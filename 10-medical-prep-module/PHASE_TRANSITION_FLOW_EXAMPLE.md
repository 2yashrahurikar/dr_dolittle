# Phase Transition Flow: Case Intro → Workup

## Step-by-Step Flow

### Scenario: User clicks "Next Phase: Workup" button

---

## 1. **User Action (Frontend)**

**Location:** `client/components/medical-prep/PhaseIndicator.tsx`

User clicks the "→ Next Phase: Workup" button in the sidebar.

```tsx
<Button onClick={onTransitionToNext}>
  <ArrowRight className="h-4 w-4 mr-2" />
  Next Phase: {nextPhase}  // "Next Phase: Workup"
</Button>
```

---

## 2. **Frontend API Call**

**Location:** `client/app/medical-prep/cases/[id]/simulate/page.tsx`

```typescript
const handleTransitionToNext = async () => {
  const response = await transitionToNextPhase(currentSession.id);
  // Response contains: { from_phase, to_phase, transition_method, message, is_successful }
  
  // Refresh session to get updated phase
  const updatedSession = await fetchSessionById(currentSession.id);
  setCurrentSession(updatedSession);
  
  // UI updates automatically (phase indicator shows Workup as current)
}
```

**API Call:**
```http
POST /api/v1/medical-prep/dialogue/sessions/{session_id}/transition/next
```

---

## 3. **Backend: API Endpoint**

**Location:** `server/app/api/routes/medical_prep/dialogue.py`

```python
@router.post("/sessions/{session_id}/transition/next")
async def transition_to_next_phase(session_id, current_user):
    # Get session and case
    session = await SessionService.get_session(session_id, current_user)
    case = await CaseService.get_case(session.case_id, current_user)
    
    # Call transition service
    transition_service = PhaseTransitionService()
    result = await transition_service.transition_to_next(
        session=session,
        case=case,
        user=current_user
    )
    
    return PhaseTransitionResponse(...)
```

---

## 4. **Backend: Transition Service**

**Location:** `server/app/services/medical_prep/phase_transition_service.py`

### Step 4.1: Get Next Phase
```python
state_machine = PhaseStateMachine(case=case, session=session)
next_phase = state_machine.get_next_phase()  # Returns "Workup"
```

### Step 4.2: Validate Transition
```python
can_transition, reason = state_machine.can_transition_to("Workup")
# Checks:
# - Is session in_progress? ✓
# - Is "Workup" after "Case Intro" in phase order? ✓
# - Does "Workup" exist in case? ✓
```

### Step 4.3: Record Transition
```python
from_phase = session.current_phase  # "Case Intro"
session.current_phase = "Workup"    # Update to Workup

phase_transition = {
    "from_phase": "Case Intro",
    "to_phase": "Workup",
    "transition_method": "explicit",
    "timestamp": datetime.utcnow(),
    "turn_number": session.turn_count  # e.g., 2
}

# Add to phase_history (Note: code uses phase_transitions but model uses phase_history)
session.phase_history.append(phase_transition)
```

### Step 4.4: Update Database
```python
await db.sessions.update_one(
    {"_id": ObjectId(session.id)},
    {
        "$set": {
            "current_phase": "Workup",
            "phase_history": session.phase_history,  # Record transition
            "updated_at": datetime.utcnow()
        }
    }
)
```

### Step 4.5: Return Result
```python
return {
    "from_phase": "Case Intro",
    "to_phase": "Workup",
    "transition_method": "explicit",
    "message": "Transitioned from Case Intro to Workup",
    "is_successful": True
}
```

---

## 5. **Frontend: Update UI**

**Location:** `client/app/medical-prep/cases/[id]/simulate/page.tsx`

After receiving the transition response:

```typescript
// 1. Refresh session from server
const updatedSession = await fetchSessionById(currentSession.id);
setCurrentSession(updatedSession);

// 2. UI automatically updates:
//    - PhaseIndicator shows "Workup" as current (green badge)
//    - PhaseIndicator shows "Case Intro" as completed (checkmark)
//    - Next Phase button now shows "Next Phase: Op Plan"
```

---

## 6. **What Happens Next?**

### Important: **No Automatic Examiner Message**

When transitioning via button click, the system:
- ✅ Updates the phase in the database
- ✅ Updates the UI to show the new phase
- ❌ **Does NOT automatically generate an examiner message for the new phase**

### To Get Examiner Response for Workup:

The candidate must **send a message** after the transition. Then:

1. **Message Processing Flow:**
   ```
   Candidate sends message: "I'd like to see the physical exam findings"
       ↓
   Intent Detector checks message
       ↓
   No phase transition detected (already in Workup)
       ↓
   Examiner Generator Node
       ↓
   Examiner Service generates response for "Workup" phase
       ↓
   Response includes Workup-specific context and prompts
   ```

2. **Examiner Response Generation:**
   **Location:** `server/app/services/medical_prep/examiner_service.py`
   
   ```python
   async def generate_response(
       case=case,
       current_phase="Workup",  # ← Now using Workup phase
       dialogue_history=session.dialogue_history,
       candidate_message="I'd like to see the physical exam findings",
       disclosed_information={}
   ):
       # Get Workup phase configuration
       phase_config = self._get_phase_config(case, "Workup")
       
       # Build examiner prompt with Workup context
       prompt = self._build_examiner_prompt(case, "Workup", phase_config)
       
       # Context includes:
       # - current_phase: "Workup"
       # - allowed_disclosures: ["PE", "Labs", "Imaging", "Cultures"]
       # - phase-specific examiner prompts
       
       # Generate LLM response
       response = await self.llm_service.generate_examiner_response(...)
       
       return response  # Examiner's response for Workup phase
   ```

---

## 7. **Alternative: Transition via Message**

If the candidate transitions via message (NLP detection):

**Example Message:** "I'm ready to move to the workup phase"

### Flow:
```
Candidate sends message
    ↓
Intent Detector detects "phase_transition" intent
    ↓
Phase Transition Detector identifies "Workup" as target
    ↓
Transition Handler Node:
    - Transitions phase to "Workup"
    - Records transition
    ↓
Examiner Generator Node:
    - Generates examiner response for "Workup" phase
    - Response acknowledges transition and prompts for workup
    ↓
Turn log created with:
    - candidate_message: "I'm ready to move to the workup phase"
    - examiner_message: "Very well. Let's move to the workup phase. What would you like to know about the patient's physical examination findings?"
    - phase: "Workup"
```

---

## Summary: Case Intro → Workup Transition

### Button Click Flow:
1. ✅ User clicks "Next Phase: Workup"
2. ✅ Backend validates and transitions
3. ✅ Database updated: `current_phase = "Workup"`
4. ✅ UI updates: Phase indicator shows Workup as current
5. ⚠️ **No automatic examiner message** - candidate must send a message to get Workup-specific response

### Message-Based Flow:
1. ✅ Candidate sends: "Ready for workup"
2. ✅ System detects transition intent
3. ✅ Backend transitions to Workup
4. ✅ Examiner generates response acknowledging transition
5. ✅ Turn log created with both candidate message and examiner response

---

## Current Limitations

1. **No Phase Transition Message**: When transitioning via button, there's no automatic examiner message welcoming the candidate to the new phase.

2. **Attribute Mismatch**: Code references `session.phase_transitions` but Session model uses `phase_history` - causes errors.

3. **No Phase-Specific Initial Prompt**: Unlike session start (which has `generate_initial_prompt`), phase transitions don't generate a phase-specific welcome message.

---

## Recommended Enhancement

After a phase transition, the system should:
1. Automatically generate a phase-specific examiner message
2. Create a turn log with the transition message
3. Display it in the dialogue interface

This would make transitions feel more natural and guide the candidate into the new phase.

