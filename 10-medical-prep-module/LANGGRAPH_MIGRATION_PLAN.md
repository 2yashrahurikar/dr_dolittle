# LangGraph & Agent Architecture Migration Plan

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Phased Migration Plan  
**Goal**: Migrate to LangGraph/Agent architecture without breaking existing functionality

---

## Table of Contents

1. [Migration Overview](#migration-overview)
2. [Current Architecture Analysis](#current-architecture-analysis)
3. [Target Architecture](#target-architecture)
4. [Phased Migration Plan](#phased-migration-plan)
5. [Code Changes by Phase](#code-changes-by-phase)
6. [Backward Compatibility Strategy](#backward-compatibility-strategy)
7. [Testing Strategy](#testing-strategy)
8. [Rollback Plan](#rollback-plan)

---

## Migration Overview

### Current State

**Services**:
- `DialogueService` - Orchestrates dialogue (monolithic)
- `ExaminerService` - Generates examiner responses
- `EvaluationService` - Orchestrates evaluation
- `PhaseTransitionService` - Manages phase transitions
- `DisclosureService` - Handles information disclosure

**API Routes**:
- `/api/v1/medical-prep/dialogue/sessions/{id}/messages` - Send message
- `/api/v1/medical-prep/dialogue/sessions/{id}/transition` - Phase transition
- `/api/v1/medical-prep/evaluation/sessions/{id}` - Evaluate session

### Target State

**Agents**:
- 15 specialized agents (Examiner, Intent Detector, Information Disclosure, etc.)

**LangGraph Workflows**:
- Dialogue Workflow (orchestrates dialogue agents)
- Phase State Machine (manages phase transitions)
- Evaluation Workflow (orchestrates evaluation agents)

**API Routes**:
- Same endpoints (backward compatible)
- Internal implementation uses agents/workflows

---

## Current Architecture Analysis

### Current File Structure

```
server/app/
├── services/medical_prep/
│   ├── dialogue_service.py          # ⚠️ TO BE REPLACED
│   ├── examiner_service.py          # ⚠️ TO BE REPLACED
│   ├── evaluation_service.py        # ⚠️ TO BE REPLACED
│   ├── phase_transition_service.py  # ⚠️ TO BE REPLACED
│   ├── disclosure_service.py        # ⚠️ TO BE REPLACED
│   ├── heuristic_evaluation_service.py  # ✅ KEEP (becomes agent)
│   ├── llm_evaluation_service.py       # ✅ KEEP (becomes agent)
│   ├── safety_gate_service.py          # ✅ KEEP (becomes agent)
│   └── scoring_service.py              # ✅ KEEP (becomes agent)
│
├── api/routes/medical_prep/
│   ├── dialogue.py                  # ⚠️ UPDATE (use new workflow)
│   ├── evaluation.py                # ⚠️ UPDATE (use new workflow)
│   └── sessions.py                  # ✅ MINIMAL CHANGES
│
└── models/medical_prep/
    ├── session.py                   # ⚠️ UPDATE (add phase_transitions field)
    └── case.py                      # ✅ NO CHANGES
```

### Current Dependencies

**DialogueService** depends on:
- `ExaminerService`
- `SessionService`

**ExaminerService** depends on:
- `LLMService`

**EvaluationService** depends on:
- `HeuristicEvaluationService`
- `LLMEvaluationService`
- `SafetyGateService`
- `ScoringService`

---

## Target Architecture

### New File Structure

```
server/app/
├── agents/
│   ├── __init__.py
│   ├── dialogue/
│   │   ├── __init__.py
│   │   ├── examiner_agent.py          # NEW
│   │   ├── intent_detector_agent.py   # NEW
│   │   ├── information_disclosure_agent.py  # NEW
│   │   └── phase_transition_agent.py  # NEW
│   ├── evaluation/
│   │   ├── __init__.py
│   │   ├── heuristic_evaluator_agent.py     # NEW
│   │   ├── llm_judge_agent.py              # NEW
│   │   ├── safety_gate_agent.py             # NEW
│   │   └── feedback_generator_agent.py      # NEW
│   ├── orchestration/
│   │   ├── __init__.py
│   │   ├── dialogue_orchestrator_agent.py   # NEW
│   │   └── evaluation_orchestrator_agent.py # NEW
│   └── support/
│       ├── __init__.py
│       ├── context_manager_agent.py          # NEW
│       ├── completion_detector_agent.py     # NEW
│       └── timer_agent.py                   # NEW
│
├── workflows/
│   ├── __init__.py
│   ├── dialogue_workflow.py          # NEW (LangGraph)
│   ├── phase_state_machine.py        # NEW (LangGraph)
│   └── evaluation_workflow.py        # NEW (LangGraph)
│
├── adapters/
│   ├── __init__.py
│   ├── dialogue_service_adapter.py  # NEW (backward compatibility)
│   └── evaluation_service_adapter.py # NEW (backward compatibility)
│
└── services/medical_prep/
    ├── dialogue_service.py          # ⚠️ DEPRECATED (use adapter)
    ├── examiner_service.py          # ⚠️ DEPRECATED (use adapter)
    └── ... (other services)
```

---

## Phased Migration Plan

### Phase 0: Preparation (Week 1, Days 1-2)

**Goal**: Set up infrastructure without changing functionality

**Tasks**:
1. Install LangGraph
2. Create directory structure
3. Add feature flag for agent-based execution
4. Create adapter layer skeleton

**Code Changes**:

#### 1. Update `requirements.txt`
```python
# Add LangGraph
langgraph>=0.0.20
```

#### 2. Create directory structure
```bash
mkdir -p server/app/agents/dialogue
mkdir -p server/app/agents/evaluation
mkdir -p server/app/agents/orchestration
mkdir -p server/app/agents/support
mkdir -p server/app/workflows
mkdir -p server/app/adapters
```

#### 3. Add feature flag to `config.py`
```python
# server/app/core/config.py
class Settings(BaseSettings):
    # ... existing settings ...
    
    # Feature flags
    USE_AGENT_ARCHITECTURE: bool = False  # Start with False
    USE_LANGGRAPH_WORKFLOWS: bool = False
```

**Files Created**:
- `server/app/agents/__init__.py`
- `server/app/workflows/__init__.py`
- `server/app/adapters/__init__.py`

**Files Modified**:
- `server/requirements.txt` - Add langgraph
- `server/app/core/config.py` - Add feature flags

**Testing**:
- ✅ Verify installation
- ✅ Verify directory structure
- ✅ Verify feature flags work

**Risk**: ⚠️ **LOW** - No functionality changes

---

### Phase 1: Create Core Agents (Week 1, Days 3-5)

**Goal**: Create agent classes without integrating them

**Tasks**:
1. Create Examiner Agent (wraps ExaminerService)
2. Create Intent Detector Agent
3. Create Information Disclosure Agent (wraps DisclosureService)
4. Create Phase Transition Agent (wraps PhaseTransitionService)

**Code Changes**:

#### 1. Create `ExaminerAgent` (wraps existing service)
```python
# server/app/agents/dialogue/examiner_agent.py
from app.services.medical_prep.examiner_service import ExaminerService

class ExaminerAgent:
    """Agent wrapper for ExaminerService"""
    
    def __init__(self):
        self.examiner_service = ExaminerService()
    
    async def generate_response(self, **kwargs):
        """Delegate to existing service"""
        return await self.examiner_service.generate_response(**kwargs)
```

#### 2. Create `IntentDetectorAgent`
```python
# server/app/agents/dialogue/intent_detector_agent.py
from app.services.llm.llm_service import LLMService

class IntentDetectorAgent:
    """Detect candidate intent from messages"""
    
    def __init__(self):
        self.llm_service = LLMService()
    
    async def detect(self, message: str, current_phase: str, **kwargs):
        """Detect intent from message"""
        # Implementation using LLM
        pass
```

#### 3. Create `InformationDisclosureAgent` (wraps existing service)
```python
# server/app/agents/dialogue/information_disclosure_agent.py
from app.services.medical_prep.disclosure_service import DisclosureService

class InformationDisclosureAgent:
    """Agent wrapper for DisclosureService"""
    
    def __init__(self):
        self.disclosure_service = DisclosureService()
    
    async def handle_request(self, **kwargs):
        """Delegate to existing service"""
        return await self.disclosure_service.handle_request(**kwargs)
```

#### 4. Create `PhaseTransitionAgent` (wraps existing service)
```python
# server/app/agents/dialogue/phase_transition_agent.py
from app.services.medical_prep.phase_transition_service import PhaseTransitionService

class PhaseTransitionAgent:
    """Agent wrapper for PhaseTransitionService"""
    
    def __init__(self):
        self.transition_service = PhaseTransitionService()
    
    async def detect_and_transition(self, **kwargs):
        """Delegate to existing service"""
        return await self.transition_service.detect_and_transition(**kwargs)
```

**Files Created**:
- `server/app/agents/dialogue/examiner_agent.py`
- `server/app/agents/dialogue/intent_detector_agent.py`
- `server/app/agents/dialogue/information_disclosure_agent.py`
- `server/app/agents/dialogue/phase_transition_agent.py`
- `server/app/agents/dialogue/__init__.py`

**Files Modified**: None (agents wrap existing services)

**Testing**:
- ✅ Unit tests for each agent
- ✅ Verify agents delegate correctly to services
- ✅ No functionality changes

**Risk**: ⚠️ **LOW** - Agents are wrappers, no integration yet

---

### Phase 2: Create Dialogue Workflow (Week 2, Days 1-3)

**Goal**: Create LangGraph workflow for dialogue (not integrated yet)

**Tasks**:
1. Create DialogueState TypedDict
2. Create dialogue workflow with LangGraph
3. Create workflow nodes (wrappers around agents)
4. Test workflow in isolation

**Code Changes**:

#### 1. Create DialogueState
```python
# server/app/workflows/dialogue_workflow.py
from typing import TypedDict, List, Dict, Optional

class DialogueState(TypedDict):
    candidate_message: str
    session_id: str
    case_id: str
    current_phase: str
    dialogue_history: List[Dict]
    disclosed_information: Dict
    intent: str
    information_request: Optional[str]
    phase_transition: Optional[str]
    examiner_response: str
    turn_log: Dict
    is_complete: bool
    warning: Optional[str]
    signals: Dict
```

#### 2. Create Dialogue Workflow
```python
# server/app/workflows/dialogue_workflow.py
from langgraph.graph import StateGraph, END
from app.agents.dialogue import (
    IntentDetectorAgent,
    InformationDisclosureAgent,
    PhaseTransitionAgent,
    ExaminerAgent
)

def create_dialogue_workflow():
    """Create LangGraph workflow for dialogue"""
    
    workflow = StateGraph(DialogueState)
    
    # Create agents
    intent_agent = IntentDetectorAgent()
    info_agent = InformationDisclosureAgent()
    transition_agent = PhaseTransitionAgent()
    examiner_agent = ExaminerAgent()
    
    # Add nodes
    workflow.add_node("intent_detector", intent_detector_node(intent_agent))
    workflow.add_node("information_handler", information_handler_node(info_agent))
    workflow.add_node("transition_handler", transition_handler_node(transition_agent))
    workflow.add_node("examiner_generator", examiner_generator_node(examiner_agent))
    
    # Set entry point
    workflow.set_entry_point("intent_detector")
    
    # Add conditional edges
    workflow.add_conditional_edges(
        "intent_detector",
        route_by_intent,
        {
            "information_request": "information_handler",
            "phase_transition": "transition_handler",
            "regular_response": "examiner_generator"
        }
    )
    
    workflow.add_edge("information_handler", "examiner_generator")
    workflow.add_edge("transition_handler", "examiner_generator")
    workflow.add_edge("examiner_generator", END)
    
    return workflow.compile()
```

**Files Created**:
- `server/app/workflows/dialogue_workflow.py`

**Files Modified**: None

**Testing**:
- ✅ Test workflow with mock data
- ✅ Verify workflow executes correctly
- ✅ No integration with API yet

**Risk**: ⚠️ **LOW** - Workflow created but not used

---

### Phase 3: Create Adapter Layer (Week 2, Days 4-5)

**Goal**: Create adapter that uses workflow but maintains old interface

**Tasks**:
1. Create DialogueServiceAdapter
2. Maintain same interface as DialogueService
3. Route to workflow or old service based on feature flag

**Code Changes**:

#### 1. Create Adapter
```python
# server/app/adapters/dialogue_service_adapter.py
from app.core.config import settings
from app.services.medical_prep.dialogue_service import DialogueService
from app.workflows.dialogue_workflow import create_dialogue_workflow

class DialogueServiceAdapter:
    """Adapter that routes to workflow or old service"""
    
    def __init__(self):
        self.old_service = DialogueService()
        self.workflow = create_dialogue_workflow() if settings.USE_LANGGRAPH_WORKFLOWS else None
    
    async def process_message(
        self,
        session: Session,
        case: Case,
        candidate_message: str,
        user: User
    ) -> Dict[str, Any]:
        """Process message using workflow or old service"""
        
        if settings.USE_LANGGRAPH_WORKFLOWS and self.workflow:
            # Use new workflow
            return await self._process_with_workflow(
                session, case, candidate_message, user
            )
        else:
            # Use old service
            return await self.old_service.process_message(
                session, case, candidate_message, user
            )
    
    async def _process_with_workflow(self, session, case, candidate_message, user):
        """Process using LangGraph workflow"""
        # Convert to workflow state
        state = {
            "candidate_message": candidate_message,
            "session_id": session.id,
            "case_id": case.id,
            "current_phase": session.current_phase,
            "dialogue_history": session.dialogue_history,
            "disclosed_information": session.disclosed_information or {},
            "intent": "",
            "information_request": None,
            "phase_transition": None,
            "examiner_response": "",
            "turn_log": {},
            "is_complete": False,
            "warning": None,
            "signals": {}
        }
        
        # Execute workflow
        result = await self.workflow.ainvoke(state)
        
        # Convert back to old format
        return {
            "turn_log": result["turn_log"],
            "examiner_response": result["examiner_response"],
            "warning": result["warning"],
            "is_complete": result["is_complete"],
            "signals": result["signals"]
        }
```

**Files Created**:
- `server/app/adapters/dialogue_service_adapter.py`

**Files Modified**: None

**Testing**:
- ✅ Test adapter with feature flag OFF (uses old service)
- ✅ Test adapter with feature flag ON (uses workflow)
- ✅ Verify same output format

**Risk**: ⚠️ **LOW** - Adapter maintains compatibility

---

### Phase 4: Integrate Adapter (Week 3, Days 1-2)

**Goal**: Route API calls through adapter (feature flag OFF by default)

**Tasks**:
1. Update API route to use adapter
2. Keep feature flag OFF
3. Test both paths

**Code Changes**:

#### 1. Update API Route
```python
# server/app/api/routes/medical_prep/dialogue.py

# OLD:
# from app.services.medical_prep.dialogue_service import DialogueService
# dialogue_service = DialogueService()

# NEW:
from app.adapters.dialogue_service_adapter import DialogueServiceAdapter
dialogue_service = DialogueServiceAdapter()
```

**Files Modified**:
- `server/app/api/routes/medical_prep/dialogue.py`

**Files Created**: None

**Testing**:
- ✅ Test with feature flag OFF (should work exactly as before)
- ✅ Test with feature flag ON (should use workflow)
- ✅ Compare outputs (should be identical)

**Risk**: ⚠️ **LOW** - Feature flag OFF by default, old service still used

---

### Phase 5: Create Evaluation Agents (Week 3, Days 3-5)

**Goal**: Create evaluation agents (wrappers around existing services)

**Tasks**:
1. Create HeuristicEvaluatorAgent (wraps HeuristicEvaluationService)
2. Create LLMJudgeAgent (wraps LLMEvaluationService)
3. Create SafetyGateAgent (wraps SafetyGateService)
4. Create FeedbackGeneratorAgent (new)

**Code Changes**:

#### 1. Create Evaluation Agents
```python
# server/app/agents/evaluation/heuristic_evaluator_agent.py
from app.services.medical_prep.heuristic_evaluation_service import HeuristicEvaluationService

class HeuristicEvaluatorAgent:
    """Agent wrapper for HeuristicEvaluationService"""
    
    def __init__(self):
        self.service = HeuristicEvaluationService()
    
    async def evaluate(self, **kwargs):
        return await self.service.evaluate(**kwargs)
```

```python
# server/app/agents/evaluation/llm_judge_agent.py
from app.services.medical_prep.llm_evaluation_service import LLMEvaluationService

class LLMJudgeAgent:
    """Agent wrapper for LLMEvaluationService"""
    
    def __init__(self):
        self.service = LLMEvaluationService()
    
    async def evaluate(self, **kwargs):
        return await self.service.evaluate(**kwargs)
```

```python
# server/app/agents/evaluation/safety_gate_agent.py
from app.services.medical_prep.safety_gate_service import SafetyGateService

class SafetyGateAgent:
    """Agent wrapper for SafetyGateService"""
    
    def __init__(self):
        self.service = SafetyGateService()
    
    async def check_gates(self, **kwargs):
        return await self.service.check_safety_gates(**kwargs)
```

**Files Created**:
- `server/app/agents/evaluation/heuristic_evaluator_agent.py`
- `server/app/agents/evaluation/llm_judge_agent.py`
- `server/app/agents/evaluation/safety_gate_agent.py`
- `server/app/agents/evaluation/feedback_generator_agent.py`
- `server/app/agents/evaluation/__init__.py`

**Files Modified**: None

**Testing**:
- ✅ Unit tests for each agent
- ✅ Verify agents delegate correctly

**Risk**: ⚠️ **LOW** - Agents are wrappers

---

### Phase 6: Create Evaluation Workflow (Week 4, Days 1-3)

**Goal**: Create LangGraph workflow for evaluation

**Tasks**:
1. Create EvaluationState TypedDict
2. Create evaluation workflow
3. Test workflow in isolation

**Code Changes**:

#### 1. Create Evaluation Workflow
```python
# server/app/workflows/evaluation_workflow.py
from langgraph.graph import StateGraph, END
from typing import TypedDict

class EvaluationState(TypedDict):
    session_id: str
    case_id: str
    dialogue_history: List[Dict]
    heuristic_hits: Dict
    llm_scores: Dict
    safety_gates: Dict
    overall_score: float
    feedback: Dict
    score_report: Dict

def create_evaluation_workflow():
    """Create LangGraph workflow for evaluation"""
    
    workflow = StateGraph(EvaluationState)
    
    # Add nodes
    workflow.add_node("heuristic_evaluator", heuristic_evaluator_node)
    workflow.add_node("llm_evaluator", llm_evaluator_node)
    workflow.add_node("safety_gate_checker", safety_gate_checker_node)
    workflow.add_node("score_calculator", score_calculator_node)
    workflow.add_node("feedback_generator", feedback_generator_node)
    
    # Parallel evaluation
    workflow.set_entry_point("heuristic_evaluator")
    workflow.add_edge("heuristic_evaluator", "safety_gate_checker")
    workflow.add_edge("heuristic_evaluator", "llm_evaluator")
    
    # Sequential steps
    workflow.add_edge("safety_gate_checker", "score_calculator")
    workflow.add_edge("llm_evaluator", "score_calculator")
    workflow.add_edge("score_calculator", "feedback_generator")
    workflow.add_edge("feedback_generator", END)
    
    return workflow.compile()
```

**Files Created**:
- `server/app/workflows/evaluation_workflow.py`

**Files Modified**: None

**Testing**:
- ✅ Test workflow with mock data
- ✅ Verify parallel execution works

**Risk**: ⚠️ **LOW** - Workflow not integrated yet

---

### Phase 7: Create Evaluation Adapter (Week 4, Days 4-5)

**Goal**: Create adapter for evaluation service

**Tasks**:
1. Create EvaluationServiceAdapter
2. Route to workflow or old service

**Code Changes**:

#### 1. Create Evaluation Adapter
```python
# server/app/adapters/evaluation_service_adapter.py
from app.core.config import settings
from app.services.medical_prep.evaluation_service import EvaluationService
from app.workflows.evaluation_workflow import create_evaluation_workflow

class EvaluationServiceAdapter:
    """Adapter for evaluation service"""
    
    def __init__(self):
        self.old_service = EvaluationService()
        self.workflow = create_evaluation_workflow() if settings.USE_LANGGRAPH_WORKFLOWS else None
    
    async def evaluate_session(self, case, session, user):
        """Evaluate using workflow or old service"""
        if settings.USE_LANGGRAPH_WORKFLOWS and self.workflow:
            return await self._evaluate_with_workflow(case, session, user)
        else:
            return await self.old_service.evaluate_session(case, session, user)
```

**Files Created**:
- `server/app/adapters/evaluation_service_adapter.py`

**Files Modified**: None

**Testing**:
- ✅ Test adapter with feature flag OFF
- ✅ Test adapter with feature flag ON

**Risk**: ⚠️ **LOW** - Adapter maintains compatibility

---

### Phase 8: Integrate Evaluation Adapter (Week 5, Days 1-2)

**Goal**: Route evaluation API through adapter

**Tasks**:
1. Update evaluation API route
2. Keep feature flag OFF

**Code Changes**:

#### 1. Update Evaluation API Route
```python
# server/app/api/routes/medical_prep/evaluation.py

# OLD:
# from app.services.medical_prep.evaluation_service import EvaluationService
# evaluation_service = EvaluationService()

# NEW:
from app.adapters.evaluation_service_adapter import EvaluationServiceAdapter
evaluation_service = EvaluationServiceAdapter()
```

**Files Modified**:
- `server/app/api/routes/medical_prep/evaluation.py`

**Testing**:
- ✅ Test with feature flag OFF
- ✅ Test with feature flag ON

**Risk**: ⚠️ **LOW** - Feature flag OFF by default

---

### Phase 9: Create Phase State Machine (Week 5, Days 3-5)

**Goal**: Create LangGraph state machine for phases

**Tasks**:
1. Create PhaseState TypedDict
2. Create phase state machine workflow
3. Test workflow

**Code Changes**:

#### 1. Create Phase State Machine
```python
# server/app/workflows/phase_state_machine.py
from langgraph.graph import StateGraph, END
from typing import TypedDict

class PhaseState(TypedDict):
    current_phase: str
    session_id: str
    case_id: str
    phase_transitions: List[Dict]
    time_remaining: int
    turn_count: int

def create_phase_state_machine():
    """Create phase state machine with LangGraph"""
    
    workflow = StateGraph(PhaseState)
    
    # Add phase nodes
    phases = ["case_intro", "workup", "op_plan", "intraop", "complication", "post_op", "debrief"]
    for phase in phases:
        workflow.add_node(phase, create_phase_node(phase))
    
    workflow.add_node("end", end_node)
    
    # Add transitions
    workflow.set_entry_point("case_intro")
    workflow.add_edge("case_intro", "workup")
    workflow.add_edge("workup", "op_plan")
    workflow.add_edge("op_plan", "intraop")
    workflow.add_conditional_edges(
        "intraop",
        check_complication,
        {"complication": "complication", "post_op": "post_op"}
    )
    workflow.add_edge("complication", "post_op")
    workflow.add_edge("post_op", "debrief")
    workflow.add_edge("debrief", "end")
    
    return workflow.compile()
```

**Files Created**:
- `server/app/workflows/phase_state_machine.py`

**Files Modified**: None

**Testing**:
- ✅ Test phase transitions
- ✅ Test conditional transitions

**Risk**: ⚠️ **LOW** - Not integrated yet

---

### Phase 10: Add Support Agents (Week 6, Days 1-3)

**Goal**: Create support agents (Context Manager, Timer, etc.)

**Tasks**:
1. Create ContextManagerAgent
2. Create TimerAgent
3. Create CompletionDetectorAgent

**Code Changes**:

#### 1. Create Support Agents
```python
# server/app/agents/support/context_manager_agent.py
class ContextManagerAgent:
    """Manage conversation context and token limits"""
    
    def __init__(self, max_tokens: int = 8000):
        self.max_tokens = max_tokens
    
    async def optimize_context(self, dialogue_history, agent_type, strategy="recent"):
        """Optimize context for agent"""
        # Implementation
        pass
```

```python
# server/app/agents/support/timer_agent.py
class TimerAgent:
    """Manage phase timers"""
    
    async def check_time(self, phase, time_limit, elapsed):
        """Check time remaining and warnings"""
        # Implementation
        pass
```

**Files Created**:
- `server/app/agents/support/context_manager_agent.py`
- `server/app/agents/support/timer_agent.py`
- `server/app/agents/support/completion_detector_agent.py`
- `server/app/agents/support/__init__.py`

**Testing**:
- ✅ Unit tests for each agent

**Risk**: ⚠️ **LOW** - Support agents, not critical path

---

### Phase 11: Enhance Agents (Week 6, Days 4-5)

**Goal**: Enhance agents beyond simple wrappers

**Tasks**:
1. Add agent-specific logic (beyond delegation)
2. Add agent tools
3. Improve agent prompts

**Code Changes**:

#### 1. Enhance Intent Detector Agent
```python
# server/app/agents/dialogue/intent_detector_agent.py
from langchain.agents import create_react_agent
from langchain.tools import Tool

class IntentDetectorAgent:
    """Enhanced intent detector with tools"""
    
    def __init__(self):
        self.llm = LLMService()
        self.agent = create_react_agent(
            llm=self.llm.llm,
            tools=[
                Tool(
                    name="detect_information_request",
                    func=self._detect_info_request,
                    description="Detect if candidate is requesting information"
                ),
                Tool(
                    name="detect_phase_transition",
                    func=self._detect_phase_transition,
                    description="Detect if candidate wants to transition phases"
                )
            ],
            prompt=self._create_prompt()
        )
    
    async def detect(self, message, current_phase, **kwargs):
        """Detect intent using agent"""
        result = await self.agent.ainvoke({
            "input": message,
            "current_phase": current_phase
        })
        return result
```

**Files Modified**:
- `server/app/agents/dialogue/intent_detector_agent.py`
- `server/app/agents/dialogue/examiner_agent.py`
- Other agents as needed

**Testing**:
- ✅ Test enhanced agents
- ✅ Compare with old behavior

**Risk**: ⚠️ **MEDIUM** - Agents now have more logic

---

### Phase 12: Enable Feature Flag (Week 7, Days 1-2)

**Goal**: Enable LangGraph workflows in staging

**Tasks**:
1. Set feature flag to ON in staging
2. Monitor for issues
3. Compare outputs

**Code Changes**:

#### 1. Update Config (Staging Only)
```python
# server/app/core/config.py (staging environment)
USE_LANGGRAPH_WORKFLOWS: bool = True  # Enable in staging
```

**Files Modified**:
- `server/app/core/config.py` (staging config)

**Testing**:
- ✅ End-to-end testing
- ✅ Compare outputs with old service
- ✅ Monitor for errors
- ✅ Performance testing

**Risk**: ⚠️ **MEDIUM** - First time using workflows in production-like environment

---

### Phase 13: Fix Issues & Optimize (Week 7, Days 3-5)

**Goal**: Fix any issues found and optimize

**Tasks**:
1. Fix bugs
2. Optimize agent prompts
3. Improve error handling
4. Add logging

**Code Changes**: As needed based on issues found

**Testing**:
- ✅ Fix-specific testing
- ✅ Regression testing

**Risk**: ⚠️ **LOW** - Bug fixes only

---

### Phase 14: Enable in Production (Week 8, Days 1-2)

**Goal**: Enable workflows in production

**Tasks**:
1. Set feature flag to ON in production
2. Monitor closely
3. Have rollback plan ready

**Code Changes**:

#### 1. Update Config (Production)
```python
# server/app/core/config.py (production)
USE_LANGGRAPH_WORKFLOWS: bool = True
```

**Files Modified**:
- `server/app/core/config.py` (production config)

**Testing**:
- ✅ Production monitoring
- ✅ Error tracking
- ✅ Performance monitoring

**Risk**: ⚠️ **MEDIUM** - Production deployment

---

### Phase 15: Remove Old Services (Week 8, Days 3-5)

**Goal**: Remove deprecated services (after stable period)

**Tasks**:
1. Remove old service files
2. Update imports
3. Clean up code

**Code Changes**:

#### 1. Remove Old Services
```bash
# Remove old service files (after 2-4 weeks of stable operation)
rm server/app/services/medical_prep/dialogue_service.py
rm server/app/services/medical_prep/examiner_service.py
# Keep adapters for now
```

**Files Removed**:
- `server/app/services/medical_prep/dialogue_service.py` (after stable period)
- `server/app/services/medical_prep/examiner_service.py` (after stable period)
- Other deprecated services

**Files Modified**:
- Adapters (remove old service references)

**Testing**:
- ✅ Full regression testing
- ✅ Verify no broken imports

**Risk**: ⚠️ **MEDIUM** - Removing code, but adapters still provide interface

---

## Code Changes Summary

### Files to Create (New)

**Agents** (15 files):
- `server/app/agents/dialogue/examiner_agent.py`
- `server/app/agents/dialogue/intent_detector_agent.py`
- `server/app/agents/dialogue/information_disclosure_agent.py`
- `server/app/agents/dialogue/phase_transition_agent.py`
- `server/app/agents/evaluation/heuristic_evaluator_agent.py`
- `server/app/agents/evaluation/llm_judge_agent.py`
- `server/app/agents/evaluation/safety_gate_agent.py`
- `server/app/agents/evaluation/feedback_generator_agent.py`
- `server/app/agents/orchestration/dialogue_orchestrator_agent.py`
- `server/app/agents/orchestration/evaluation_orchestrator_agent.py`
- `server/app/agents/support/context_manager_agent.py`
- `server/app/agents/support/completion_detector_agent.py`
- `server/app/agents/support/timer_agent.py`
- `server/app/agents/support/ranking_agent.py`
- Plus `__init__.py` files

**Workflows** (3 files):
- `server/app/workflows/dialogue_workflow.py`
- `server/app/workflows/evaluation_workflow.py`
- `server/app/workflows/phase_state_machine.py`

**Adapters** (2 files):
- `server/app/adapters/dialogue_service_adapter.py`
- `server/app/adapters/evaluation_service_adapter.py`

**Total New Files**: ~25 files

---

### Files to Modify (Existing)

**Core**:
- `server/requirements.txt` - Add langgraph
- `server/app/core/config.py` - Add feature flags

**API Routes**:
- `server/app/api/routes/medical_prep/dialogue.py` - Use adapter
- `server/app/api/routes/medical_prep/evaluation.py` - Use adapter

**Models**:
- `server/app/models/medical_prep/session.py` - Add `phase_transitions` field

**Total Modified Files**: ~5 files

---

### Files to Deprecate (Later)

**Services** (after stable period):
- `server/app/services/medical_prep/dialogue_service.py`
- `server/app/services/medical_prep/examiner_service.py`
- `server/app/services/medical_prep/evaluation_service.py` (orchestration part)

**Note**: Keep service files that become agents (heuristic, LLM, safety gate, scoring)

---

## Backward Compatibility Strategy

### Strategy 1: Adapter Pattern

**Approach**: Create adapters that maintain old interface

```python
# Old code expects:
result = await dialogue_service.process_message(session, case, message, user)

# Adapter provides same interface:
class DialogueServiceAdapter:
    async def process_message(self, session, case, message, user):
        if USE_WORKFLOW:
            return await workflow_process(...)
        else:
            return await old_service.process_message(...)
```

**Benefits**:
- ✅ No API changes
- ✅ No client changes
- ✅ Can switch back and forth
- ✅ Gradual migration

---

### Strategy 2: Feature Flags

**Approach**: Use feature flags to control which implementation is used

```python
# config.py
USE_LANGGRAPH_WORKFLOWS: bool = False  # Start with False

# adapter.py
if settings.USE_LANGGRAPH_WORKFLOWS:
    # Use new workflow
else:
    # Use old service
```

**Benefits**:
- ✅ Easy to enable/disable
- ✅ Can test in production
- ✅ Quick rollback

---

### Strategy 3: Gradual Migration

**Approach**: Migrate one component at a time

1. Phase 1-3: Create agents/workflows (not used)
2. Phase 4: Integrate dialogue (feature flag OFF)
3. Phase 8: Integrate evaluation (feature flag OFF)
4. Phase 12: Enable in staging (feature flag ON)
5. Phase 14: Enable in production (feature flag ON)
6. Phase 15: Remove old code (after stable period)

**Benefits**:
- ✅ Low risk at each step
- ✅ Can test incrementally
- ✅ Easy to rollback

---

## Testing Strategy

### Phase 0-3: Unit Tests

**Test Each Component**:
- ✅ Test each agent independently
- ✅ Test workflow with mock data
- ✅ Test adapter routing

**Coverage**:
- Agents: 80%+ coverage
- Workflows: 70%+ coverage
- Adapters: 90%+ coverage

---

### Phase 4-8: Integration Tests

**Test Integration**:
- ✅ Test adapter with feature flag OFF (should match old behavior)
- ✅ Test adapter with feature flag ON (should use workflow)
- ✅ Compare outputs (should be identical or very similar)

**Coverage**:
- API routes: Full coverage
- End-to-end flows: Critical paths

---

### Phase 12-14: End-to-End Tests

**Test Full System**:
- ✅ Complete case simulation
- ✅ Evaluation workflow
- ✅ Phase transitions
- ✅ Performance testing
- ✅ Error handling

**Coverage**:
- All user stories
- All critical paths
- Error scenarios

---

## Rollback Plan

### Rollback Triggers

1. **Critical Errors**: System failures, data corruption
2. **Performance Degradation**: >20% slower response times
3. **Incorrect Results**: Evaluation scores significantly different
4. **User Complaints**: Multiple user reports of issues

### Rollback Procedure

**Step 1: Disable Feature Flag**
```python
# config.py
USE_LANGGRAPH_WORKFLOWS: bool = False  # Immediate rollback
```

**Step 2: Verify Rollback**
- ✅ Check logs for errors
- ✅ Verify old service is being used
- ✅ Test critical paths

**Step 3: Investigate Issues**
- Review logs
- Identify root cause
- Fix issues

**Step 4: Re-enable (After Fix)**
- Fix issues
- Test thoroughly
- Re-enable feature flag

---

## Migration Timeline

| Phase | Duration | Risk | Dependencies |
|-------|----------|------|--------------|
| Phase 0: Preparation | 2 days | Low | None |
| Phase 1: Core Agents | 3 days | Low | Phase 0 |
| Phase 2: Dialogue Workflow | 3 days | Low | Phase 1 |
| Phase 3: Adapter Layer | 2 days | Low | Phase 2 |
| Phase 4: Integrate Adapter | 2 days | Low | Phase 3 |
| Phase 5: Evaluation Agents | 3 days | Low | Phase 4 |
| Phase 6: Evaluation Workflow | 3 days | Low | Phase 5 |
| Phase 7: Evaluation Adapter | 2 days | Low | Phase 6 |
| Phase 8: Integrate Eval Adapter | 2 days | Low | Phase 7 |
| Phase 9: Phase State Machine | 3 days | Low | Phase 8 |
| Phase 10: Support Agents | 3 days | Low | Phase 9 |
| Phase 11: Enhance Agents | 2 days | Medium | Phase 10 |
| Phase 12: Enable in Staging | 2 days | Medium | Phase 11 |
| Phase 13: Fix & Optimize | 3 days | Low | Phase 12 |
| Phase 14: Enable in Production | 2 days | Medium | Phase 13 |
| Phase 15: Remove Old Code | 3 days | Medium | Phase 14 (after 2-4 weeks) |

**Total Duration**: ~8 weeks

**Critical Path**: Phases 0-4 (Dialogue), Phases 5-8 (Evaluation)

---

## Risk Mitigation

### High-Risk Phases

1. **Phase 11: Enhance Agents** (Medium Risk)
   - **Mitigation**: Test thoroughly, keep old service as fallback
   
2. **Phase 12: Enable in Staging** (Medium Risk)
   - **Mitigation**: Monitor closely, have rollback plan ready
   
3. **Phase 14: Enable in Production** (Medium Risk)
   - **Mitigation**: Gradual rollout, feature flag for quick rollback

### Low-Risk Phases

- Phases 0-10: Creating new code, not changing existing
- Phase 13: Bug fixes only
- Phase 15: Removing code after stable period

---

## Success Criteria

### Phase 4 (Dialogue Integration)
- ✅ Feature flag OFF: System works exactly as before
- ✅ Feature flag ON: System works with workflows
- ✅ Outputs are identical or very similar

### Phase 8 (Evaluation Integration)
- ✅ Feature flag OFF: Evaluation works as before
- ✅ Feature flag ON: Evaluation works with workflows
- ✅ Scores are within 5% of old scores

### Phase 12 (Staging)
- ✅ No critical errors
- ✅ Performance within 10% of baseline
- ✅ All tests pass

### Phase 14 (Production)
- ✅ No user-reported issues
- ✅ Performance acceptable
- ✅ Evaluation accuracy maintained

---

## Next Steps

1. **Review Plan**: Review with team
2. **Approve Timeline**: Get approval for 8-week timeline
3. **Start Phase 0**: Begin preparation
4. **Weekly Reviews**: Review progress weekly
5. **Adjust as Needed**: Adjust plan based on learnings

---

**Status**: ✅ **Ready for Implementation**

**Estimated Effort**: 8 weeks (with testing and optimization)

**Risk Level**: ⚠️ **MEDIUM** (mitigated by feature flags and gradual migration)

