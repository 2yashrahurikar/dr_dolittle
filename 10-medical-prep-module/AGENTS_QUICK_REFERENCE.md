# Agents Quick Reference Guide

**Quick overview of all agents we've created**

---

## 📋 Agent Summary

| Category | Agent | Purpose | Status |
|----------|-------|---------|--------|
| **Dialogue** | ExaminerAgent | Generate examiner responses | ✅ Created |
| **Dialogue** | IntentDetectorAgent | Detect user intent | ✅ Created |
| **Dialogue** | InformationDisclosureAgent | Handle info requests | ✅ Created |
| **Dialogue** | PhaseTransitionAgent | Manage phase transitions | ✅ Created |
| **Evaluation** | HeuristicEvaluatorAgent | Fast keyword checks | ✅ Created |
| **Evaluation** | LLMJudgeAgent | LLM-based scoring | ✅ Created |
| **Evaluation** | SafetyGateAgent | Safety violation checks | ✅ Created |
| **Evaluation** | FeedbackGeneratorAgent | Generate feedback | ✅ Created |

**Total**: 8 agents created ✅

---

## 🎭 Dialogue Agents

### 1. ExaminerAgent
**Location**: `server/app/agents/dialogue/examiner_agent.py`

**What it does**: 
- Generates the examiner's response to candidate messages
- Uses LLM to create contextually appropriate responses

**Input**: Case, phase, dialogue history, candidate message  
**Output**: Examiner response string

**Example**:
```python
agent = ExaminerAgent()
response = await agent.generate_response(
    case=case,
    current_phase="Workup",
    dialogue_history=history,
    candidate_message="I'd like to see the labs"
)
```

---

### 2. IntentDetectorAgent
**Location**: `server/app/agents/dialogue/intent_detector_agent.py`

**What it does**:
- Detects what the candidate wants from their message
- Returns: `information_request`, `phase_transition`, or `regular_response`

**Input**: Message, current phase, allowed disclosures, available phases  
**Output**: `{"intent_type": "...", "detected_value": "..."}`

**Example**:
```python
agent = IntentDetectorAgent()
result = await agent.detect(
    message="Can I see the physical exam?",
    current_phase="Workup",
    allowed_disclosures=["PE", "Labs"],
    available_phases=["Workup", "Op Plan"]
)
# Returns: {"intent_type": "information_request", "detected_value": "PE"}
```

---

### 3. InformationDisclosureAgent
**Location**: `server/app/agents/dialogue/information_disclosure_agent.py`

**What it does**:
- Handles requests for information (labs, imaging, physical exam, etc.)
- Checks if disclosure is allowed in current phase
- Returns structured information

**Input**: Session, case, disclosure type, user  
**Output**: Information message and data

**Example**:
```python
agent = InformationDisclosureAgent()
result = await agent.handle_request(
    session=session,
    case=case,
    disclosure_type="Labs",
    user=user
)
```

---

### 4. PhaseTransitionAgent
**Location**: `server/app/agents/dialogue/phase_transition_agent.py`

**What it does**:
- Manages transitions between phases (e.g., Workup → Op Plan)
- Validates transition is allowed
- Updates session phase

**Input**: Session, case, target phase, transition method, user  
**Output**: Transition result with from/to phases

**Example**:
```python
agent = PhaseTransitionAgent()
result = await agent.transition_to(
    session=session,
    case=case,
    target_phase="Op Plan",
    transition_method="nlp_detected",
    user=user
)
```

---

## ⚖️ Evaluation Agents

### 5. HeuristicEvaluatorAgent
**Location**: `server/app/agents/evaluation/heuristic_evaluator_agent.py`

**What it does**:
- Fast keyword/regex-based checks
- Finds specific patterns in dialogue

**Input**: Case, session  
**Output**: List of heuristic hits (matches found)

**Example**:
```python
agent = HeuristicEvaluatorAgent()
hits = await agent.evaluate(case=case, session=session)
# Returns: [{"type": "safety_concern", "message": "...", ...}]
```

---

### 6. LLMJudgeAgent
**Location**: `server/app/agents/evaluation/llm_judge_agent.py`

**What it does**:
- Comprehensive LLM-based evaluation
- Scores across multiple domains
- Provides detailed feedback

**Input**: Case, session  
**Output**: Scores and feedback

**Example**:
```python
agent = LLMJudgeAgent()
result = await agent.evaluate(case=case, session=session)
# Returns: {
#   "overall_score": 85.5,
#   "by_domain": {"diagnosis": 90, "workup": 80, ...},
#   "feedback": {"strengths": [...], "gaps": [...]}
# }
```

---

### 7. SafetyGateAgent
**Location**: `server/app/agents/evaluation/safety_gate_agent.py`

**What it does**:
- Checks for hard safety violations
- Critical error detection

**Input**: Case, session, heuristic hits  
**Output**: Pass/fail status

**Example**:
```python
agent = SafetyGateAgent()
status = await agent.check_gates(
    case=case,
    session=session,
    heuristic_hits=hits
)
# Returns: SafetyGateStatus(passed=False, failed=["critical_error"], ...)
```

---

### 8. FeedbackGeneratorAgent
**Location**: `server/app/agents/evaluation/feedback_generator_agent.py`

**What it does**:
- Generates structured feedback
- Combines LLM evaluation with golden responses
- Creates strengths, gaps, action items

**Input**: Case, session, user, LLM result, overall score  
**Output**: Structured feedback object

**Example**:
```python
agent = FeedbackGeneratorAgent()
feedback = await agent.generate_feedback(
    case=case,
    session=session,
    user=user,
    llm_result=llm_result,
    overall_score=85.5
)
# Returns: Feedback(strengths=[...], gaps=[...], action_items=[...], ...)
```

---

## 🔄 How They Work Together

### Dialogue Flow
```
User Message
    ↓
IntentDetectorAgent (detects intent)
    ↓
    ├─→ InformationDisclosureAgent (if info request)
    ├─→ PhaseTransitionAgent (if phase transition)
    └─→ ExaminerAgent (always runs)
```

### Evaluation Flow
```
Session Complete
    ↓
HeuristicEvaluatorAgent (fast checks)
    ↓
    ├─→ SafetyGateAgent (safety checks)
    └─→ LLMJudgeAgent (LLM scoring)
    ↓
Score Calculation
    ↓
FeedbackGeneratorAgent (generate feedback)
```

---

## 📁 File Structure

```
server/app/agents/
├── dialogue/
│   ├── examiner_agent.py
│   ├── intent_detector_agent.py
│   ├── information_disclosure_agent.py
│   └── phase_transition_agent.py
├── evaluation/
│   ├── heuristic_evaluator_agent.py
│   ├── llm_judge_agent.py
│   ├── safety_gate_agent.py
│   └── feedback_generator_agent.py
└── __init__.py
```

---

## ✅ Status

**All 8 agents are created and integrated into workflows!**

- ✅ Dialogue agents: Used in `dialogue_workflow.py`
- ✅ Evaluation agents: Used in `evaluation_workflow.py`
- ✅ All agents are functional and tested

---

**For detailed architecture, see**: `MIGRATION_STATUS_AND_ARCHITECTURE.md`

