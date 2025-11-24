# AI Agent Architecture Design for Oral Boards Simulation

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Comprehensive Agent Design

---

## Table of Contents

1. [Agent Overview](#agent-overview)
2. [Core Dialogue Agents](#core-dialogue-agents)
3. [Evaluation Agents](#evaluation-agents)
4. [Orchestration Agents](#orchestration-agents)
5. [Support Agents](#support-agents)
6. [Agent Interaction Patterns](#agent-interaction-patterns)
7. [Agent Communication](#agent-communication)
8. [Implementation Examples](#implementation-examples)

---

## Agent Overview

### Agent Categories

```
┌─────────────────────────────────────────────────────────────┐
│                    Agent Ecosystem                           │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  1. Core Dialogue Agents (Real-time interaction)             │
│     - Examiner Agent                                         │
│     - Intent Detector Agent                                 │
│     - Information Disclosure Agent                          │
│     - Phase Transition Agent                                │
│                                                               │
│  2. Evaluation Agents (Post-completion)                       │
│     - Heuristic Evaluator Agent                             │
│     - LLM Judge Agent                                       │
│     - Safety Gate Agent                                     │
│     - Feedback Generator Agent                              │
│                                                               │
│  3. Orchestration Agents (Coordination)                      │
│     - Dialogue Orchestrator Agent                           │
│     - Evaluation Orchestrator Agent                        │
│     - Session Manager Agent                                │
│                                                               │
│  4. Support Agents (Auxiliary)                               │
│     - Context Manager Agent                                 │
│     - Completion Detector Agent                             │
│     - Timer Agent                                           │
│     - Ranking Agent                                         │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## Core Dialogue Agents

### 1. Examiner Agent 🎓

**Purpose**: Generate examiner responses in oral boards style

**Responsibilities**:
- Generate contextual examiner responses
- Ask probing questions based on candidate answers
- Maintain examiner personality (neutral, skeptical, probing)
- Reference case context and dialogue history
- Enforce phase-specific behavior

**Use Cases**:
1. **Initial Prompt**: Generate phase-specific initial prompts
2. **Follow-up Questions**: Ask probing questions based on candidate responses
3. **Information Disclosure**: Disclose information when requested
4. **Phase Transitions**: Signal readiness for phase transitions

**Inputs**:
- Candidate message
- Dialogue history
- Current phase
- Case context
- Disclosed information

**Outputs**:
- Examiner response text
- Suggested follow-up questions
- Phase transition signals

**Example**:
```python
examiner_agent = ExaminerAgent(
    personality="neutral_skeptical",
    temperature=0.2
)

response = await examiner_agent.generate_response(
    candidate_message="I would start IV antibiotics",
    context={
        "phase": "Workup",
        "dialogue_history": [...],
        "case": case
    }
)
# Returns: "Good. Which antibiotics would you choose and why?"
```

**Tools**:
- `get_case_context`: Retrieve case information
- `get_dialogue_history`: Get conversation history
- `get_phase_prompts`: Get phase-specific prompts
- `format_disclosure`: Format information for disclosure

---

### 2. Intent Detector Agent 🔍

**Purpose**: Detect candidate's intent from natural language

**Responsibilities**:
- Classify candidate message intent
- Detect information requests (PE, Labs, Imaging, etc.)
- Detect phase transition requests
- Detect regular responses
- Extract entities (information types, phase names)

**Use Cases**:
1. **Information Request Detection**: "What's the physical exam?" → `information_request: PE`
2. **Phase Transition Detection**: "I'm ready for operative plan" → `phase_transition: Op Plan`
3. **Regular Response**: "I would start antibiotics" → `regular_response`

**Inputs**:
- Candidate message
- Current phase
- Available information types
- Available phases

**Outputs**:
- Intent classification
- Extracted entities
- Confidence scores

**Example**:
```python
intent_agent = IntentDetectorAgent()

intent = await intent_agent.detect(
    message="What's the physical examination?",
    current_phase="Workup",
    available_info_types=["PE", "Labs", "Imaging"]
)
# Returns: {
#   "intent": "information_request",
#   "entity": "PE",
#   "confidence": 0.95
# }
```

**Tools**:
- `classify_intent`: Classify message intent
- `extract_information_type`: Extract requested information type
- `extract_phase_name`: Extract phase name from message
- `check_keywords`: Check for specific keywords

---

### 3. Information Disclosure Agent 📋

**Purpose**: Handle information disclosure requests

**Responsibilities**:
- Validate if information is allowed in current phase
- Retrieve disclosure data from case
- Format disclosure for display
- Track disclosed information
- Handle unavailable requests gracefully

**Use Cases**:
1. **Valid Request**: "What's the physical exam?" in Workup phase → Disclose PE
2. **Invalid Request**: "What are OR findings?" in Workup phase → "Not available"
3. **Structured Data**: Format Labs/Imaging as tables

**Inputs**:
- Information type (PE, Labs, Imaging, etc.)
- Current phase
- Case configuration
- Already disclosed information

**Outputs**:
- Disclosure data (formatted)
- Availability status
- Disclosure message

**Example**:
```python
info_agent = InformationDisclosureAgent()

disclosure = await info_agent.handle_request(
    info_type="PE",
    phase="Workup",
    case=case
)
# Returns: {
#   "available": True,
#   "data": "Afebrile 37.6°C, HR 92, BP 132/82...",
#   "formatted": "PE: Afebrile 37.6°C, HR 92..."
# }
```

**Tools**:
- `check_allowed`: Check if info type is allowed
- `get_disclosure_data`: Retrieve data from case
- `format_labs`: Format Labs as table
- `format_imaging`: Format Imaging as table
- `format_cultures`: Format Cultures as table

---

### 4. Phase Transition Agent 🔄

**Purpose**: Detect and execute phase transitions

**Responsibilities**:
- Detect phase transition intent from candidate messages
- Validate phase transitions (state machine)
- Execute phase transitions
- Update session state
- Emit transition signals

**Use Cases**:
1. **Explicit Request**: "I'm ready for operative plan" → Transition to Op Plan
2. **Time-based**: Time limit reached → Auto-transition
3. **Examiner-triggered**: Examiner determines readiness → Transition
4. **Complication Branch**: Trigger complication phase

**Inputs**:
- Candidate message (optional)
- Current phase
- Case configuration
- Session state
- Time remaining

**Outputs**:
- Transition decision
- Target phase
- Transition method
- Updated session state

**Example**:
```python
transition_agent = PhaseTransitionAgent()

transition = await transition_agent.detect_and_transition(
    message="I'm ready to discuss the operative plan",
    current_phase="Workup",
    case=case,
    session=session
)
# Returns: {
#   "transition": True,
#   "from_phase": "Workup",
#   "to_phase": "Op Plan",
#   "method": "candidate_request"
# }
```

**Tools**:
- `detect_transition_intent`: Detect transition from message
- `validate_transition`: Validate if transition is allowed
- `get_next_phase`: Get next phase in sequence
- `check_time_limit`: Check if time limit reached
- `execute_transition`: Execute phase transition

---

## Evaluation Agents

### 5. Heuristic Evaluator Agent ⚡

**Purpose**: Fast pattern matching for safety gates and key actions

**Responsibilities**:
- Run regex/keyword pattern matching
- Check timing constraints (e.g., antibiotics within 2 turns)
- Track heuristic hits
- Flag safety gate failures
- Generate heuristic hit summary

**Use Cases**:
1. **Early Antibiotics Check**: Detect "IV antibiotics" within first 2 workup turns
2. **Tetanus Update Check**: Detect "update tetanus" if status != 'up_to_date'
3. **Hardware Strategy Check**: Detect hardware strategy mention
4. **Named Flap Check**: Detect specific flap mention

**Inputs**:
- Dialogue history (with phase annotations)
- Case configuration (heuristic checks)
- Phase transitions

**Outputs**:
- Heuristic hits dictionary
- Safety gate status
- Timing information

**Example**:
```python
heuristic_agent = HeuristicEvaluatorAgent()

hits = await heuristic_agent.evaluate(
    dialogue_history=session.dialogue_history,
    case=case
)
# Returns: {
#   "early_abx": {
#     "detected": True,
#     "phase": "Workup",
#     "turn": 2,
#     "matched_text": "IV antibiotics covering gram-positive"
#   },
#   "tetanus_update": {
#     "detected": True,
#     "phase": "Workup",
#     "turn": 2
#   }
# }
```

**Tools**:
- `run_regex_check`: Run regex pattern matching
- `check_keywords`: Check for keyword matches
- `check_timing`: Verify timing constraints
- `check_phase_specific`: Check phase-specific rules

---

### 6. LLM Judge Agent ⚖️

**Purpose**: Comprehensive clinical reasoning evaluation

**Responsibilities**:
- Evaluate candidate performance across all domains
- Generate domain scores (Diagnosis, Workup, Op Plan, etc.)
- Reference golden responses (pearls/pitfalls)
- Generate detailed feedback
- Assess clinical reasoning quality

**Use Cases**:
1. **Domain Scoring**: Score each domain (0-100)
2. **Feedback Generation**: Generate strengths, gaps, action items
3. **Clinical Reasoning Assessment**: Evaluate reasoning quality
4. **Golden Response Comparison**: Compare against reference answers

**Inputs**:
- Full dialogue history
- Case configuration (rubric, golden responses)
- Phase transitions
- Heuristic hits (for context)

**Outputs**:
- Domain scores dictionary
- Overall score
- Detailed feedback
- Clinical reasoning assessment

**Example**:
```python
judge_agent = LLMJudgeAgent(temperature=0.0)  # Deterministic

evaluation = await judge_agent.evaluate(
    dialogue_history=session.dialogue_history,
    case=case,
    rubric=case.rubric
)
# Returns: {
#   "by_domain": {
#     "diagnosis": 85.0,
#     "workup": 90.0,
#     "op_plan": 88.0,
#     ...
#   },
#   "feedback": {
#     "strengths": [...],
#     "gaps": [...],
#     "action_items": [...]
#   }
# }
```

**Tools**:
- `evaluate_domain`: Evaluate specific domain
- `generate_feedback`: Generate detailed feedback
- `compare_golden_responses`: Compare against reference
- `assess_reasoning`: Assess clinical reasoning quality

---

### 7. Safety Gate Agent 🚨

**Purpose**: Check critical safety requirements

**Responsibilities**:
- Check hard safety gates
- Validate critical actions occurred
- Determine pass/fail for safety gates
- Generate safety gate report
- Flag critical failures

**Use Cases**:
1. **Antibiotics Check**: Must mention IV antibiotics for deep infection
2. **Tetanus Check**: Must update tetanus if due
3. **Debridement Check**: Must mention debridement before coverage
4. **Flap Ischemia Check**: Must recognize and address flap ischemia

**Inputs**:
- Heuristic hits
- Dialogue history
- Case configuration (safety gates)
- Phase transitions

**Outputs**:
- Safety gate status (passed/failed)
- Failed gates list
- Safety gate details

**Example**:
```python
safety_agent = SafetyGateAgent()

gates = await safety_agent.check_gates(
    heuristic_hits=hits,
    case=case,
    session=session
)
# Returns: {
#   "passed": True,
#   "failed": [],
#   "details": {
#     "give_antibiotics_for_deep_infection": {
#       "status": "passed",
#       "detected_in": "Workup",
#       "turn": 2
#     }
#   }
# }
```

**Tools**:
- `check_safety_gate`: Check individual safety gate
- `validate_timing`: Validate timing constraints
- `check_phase_requirement`: Check phase-specific requirements

---

### 8. Feedback Generator Agent 💬

**Purpose**: Generate actionable feedback for candidates

**Responsibilities**:
- Synthesize evaluation results
- Generate strengths list
- Generate gaps/weaknesses list
- Create action items
- Reference golden responses
- Format feedback for display

**Use Cases**:
1. **Strengths Summary**: Highlight what candidate did well
2. **Gaps Identification**: Identify areas for improvement
3. **Action Items**: Provide specific improvement steps
4. **Golden Response Integration**: Reference pearls and pitfalls

**Inputs**:
- LLM evaluation results
- Heuristic hits
- Safety gate status
- Golden responses
- Dialogue history

**Outputs**:
- Formatted feedback
- Strengths list
- Gaps list
- Action items list

**Example**:
```python
feedback_agent = FeedbackGeneratorAgent()

feedback = await feedback_agent.generate(
    llm_scores=evaluation["by_domain"],
    heuristic_hits=hits,
    safety_gates=gates,
    golden_responses=case.golden_responses
)
# Returns: {
#   "strengths": [
#     "Excellent early recognition of infection",
#     "Clear hardware strategy"
#   ],
#   "gaps": [
#     "Could have mentioned DVT prophylaxis earlier"
#   ],
#   "action_items": [
#     "Review DVT prophylaxis guidelines"
#   ]
# }
```

**Tools**:
- `synthesize_strengths`: Generate strengths from evaluation
- `identify_gaps`: Identify areas for improvement
- `create_action_items`: Create specific action items
- `reference_golden_responses`: Reference pearls/pitfalls

---

## Orchestration Agents

### 9. Dialogue Orchestrator Agent 🎭

**Purpose**: Coordinate all dialogue agents

**Responsibilities**:
- Route messages to appropriate agents
- Coordinate agent interactions
- Manage dialogue flow
- Handle errors and retries
- Maintain dialogue state

**Use Cases**:
1. **Message Routing**: Route candidate message to appropriate agents
2. **Agent Coordination**: Coordinate Intent → Information → Examiner flow
3. **Error Handling**: Handle agent failures gracefully
4. **State Management**: Maintain dialogue state across agents

**Inputs**:
- Candidate message
- Session state
- Case configuration

**Outputs**:
- Complete dialogue response
- Updated session state
- Agent execution trace

**Example**:
```python
orchestrator = DialogueOrchestratorAgent(
    intent_agent=intent_agent,
    info_agent=info_agent,
    transition_agent=transition_agent,
    examiner_agent=examiner_agent
)

result = await orchestrator.process_message(
    candidate_message="What's the physical exam?",
    session=session,
    case=case
)
# Returns: {
#   "examiner_response": "PE: Afebrile 37.6°C...",
#   "disclosed_information": {"PE": "..."},
#   "phase_transition": None,
#   "updated_session": session
# }
```

**Agent Interactions**:
```
Candidate Message
    ↓
Dialogue Orchestrator
    ↓
Intent Detector Agent → Information Disclosure Agent → Examiner Agent
    ↓                           ↓
Phase Transition Agent ─────────┘
    ↓
Response Generated
```

---

### 10. Evaluation Orchestrator Agent 📊

**Purpose**: Coordinate evaluation workflow

**Responsibilities**:
- Orchestrate evaluation pipeline
- Run agents in parallel where possible
- Aggregate evaluation results
- Generate final score report
- Handle evaluation errors

**Use Cases**:
1. **Parallel Evaluation**: Run heuristic + LLM evaluation in parallel
2. **Sequential Steps**: Run safety gates → scoring → feedback sequentially
3. **Result Aggregation**: Combine all evaluation results
4. **Report Generation**: Create final score report

**Inputs**:
- Completed session
- Case configuration
- Dialogue history

**Outputs**:
- Complete score report
- Evaluation trace
- Performance metrics

**Example**:
```python
eval_orchestrator = EvaluationOrchestratorAgent(
    heuristic_agent=heuristic_agent,
    judge_agent=judge_agent,
    safety_agent=safety_agent,
    feedback_agent=feedback_agent
)

report = await eval_orchestrator.evaluate(
    session=session,
    case=case
)
# Returns: Complete ScoreReport
```

**Agent Interactions**:
```
Case Completion
    ↓
Evaluation Orchestrator
    ↓
    ├─→ Heuristic Evaluator Agent (parallel)
    │       ↓
    │   Safety Gate Agent
    │
    └─→ LLM Judge Agent (parallel)
            ↓
        Score Calculator
            ↓
        Feedback Generator
            ↓
        Score Report
```

---

### 11. Session Manager Agent 📝

**Purpose**: Manage session state and lifecycle

**Responsibilities**:
- Create new sessions
- Update session state
- Track session progress
- Handle session completion
- Manage session metadata

**Use Cases**:
1. **Session Creation**: Initialize new session
2. **State Updates**: Update turn count, phase, etc.
3. **Completion Handling**: Handle session completion
4. **Progress Tracking**: Track session progress

**Inputs**:
- Session ID
- Updates (turn count, phase, etc.)

**Outputs**:
- Updated session
- Session metadata

**Example**:
```python
session_agent = SessionManagerAgent()

session = await session_agent.create_session(
    case_id=case.id,
    user_id=user.id
)

updated = await session_agent.update_turn_count(
    session_id=session.id,
    turn_count=5
)
```

---

## Support Agents

### 12. Context Manager Agent 🧠

**Purpose**: Manage conversation context and token limits

**Responsibilities**:
- Count tokens in dialogue history
- Truncate or summarize old messages
- Manage context windows
- Optimize context for different agents
- Handle token limit errors

**Use Cases**:
1. **Token Counting**: Count tokens before sending to LLM
2. **Context Truncation**: Truncate if exceeds limits
3. **Context Summarization**: Summarize old messages
4. **Context Optimization**: Optimize context per agent

**Inputs**:
- Dialogue history
- Target token limit
- Agent type (examiner vs judge)

**Outputs**:
- Optimized context
- Token count
- Summarization (if needed)

**Example**:
```python
context_agent = ContextManagerAgent(max_tokens=8000)

optimized = await context_agent.optimize_context(
    dialogue_history=session.dialogue_history,
    agent_type="examiner",  # vs "judge"
    strategy="recent"  # vs "summarized"
)
# Returns: {
#   "context": [...],  # Optimized dialogue history
#   "token_count": 7500,
#   "summarized": False
# }
```

---

### 13. Completion Detector Agent ✅

**Purpose**: Detect when case is complete

**Responsibilities**:
- Detect case completion from dialogue
- Check if all required steps covered
- Validate completion criteria
- Trigger evaluation

**Use Cases**:
1. **Auto-Completion**: Detect when candidate has adequately covered all phases
2. **Turn Limit Check**: Check if turn limit reached
3. **Completion Validation**: Validate completion criteria

**Inputs**:
- Dialogue history
- Current phase
- Turn count
- Case configuration

**Outputs**:
- Completion status
- Completion reason
- Missing requirements (if any)

**Example**:
```python
completion_agent = CompletionDetectorAgent()

completion = await completion_agent.check_completion(
    session=session,
    case=case
)
# Returns: {
#   "is_complete": True,
#   "reason": "all_phases_covered",
#   "missing_requirements": []
# }
```

---

### 14. Timer Agent ⏱️

**Purpose**: Manage phase timers and time limits

**Responsibilities**:
- Track time remaining per phase
- Enforce time limits
- Trigger auto-transitions
- Warn when time running low

**Use Cases**:
1. **Time Tracking**: Track time remaining
2. **Auto-Transition**: Auto-transition when time limit reached
3. **Warnings**: Warn when time running low

**Inputs**:
- Current phase
- Time limit
- Elapsed time

**Outputs**:
- Time remaining
- Warning status
- Auto-transition signal

**Example**:
```python
timer_agent = TimerAgent()

status = await timer_agent.check_time(
    phase="Workup",
    time_limit=240,
    elapsed=200
)
# Returns: {
#   "time_remaining": 40,
#   "warning": "low_time",
#   "auto_transition": False
# }
```

---

### 15. Ranking Agent 🏆

**Purpose**: Calculate and update user rankings

**Responsibilities**:
- Calculate weighted average scores
- Apply difficulty normalization
- Calculate percentile ranks
- Determine tiers
- Update global/category rankings

**Use Cases**:
1. **Score Aggregation**: Aggregate scores across all cases
2. **Ranking Calculation**: Calculate percentile ranks
3. **Tier Assignment**: Assign tiers (Diamond, Gold, etc.)
4. **Ranking Updates**: Update rankings after case completion

**Inputs**:
- User scores history
- Case difficulties
- All user scores (for percentile)

**Outputs**:
- Global rank
- Category ranks
- Tier
- Percentile

**Example**:
```python
ranking_agent = RankingAgent()

ranking = await ranking_agent.update_ranking(
    user_id=user.id,
    new_score=86.35,
    case_difficulty="Advanced"
)
# Returns: {
#   "global_rank": 42,
#   "percentile": 85.3,
#   "tier": "Gold",
#   "category_ranks": {...}
# }
```

---

## Agent Interaction Patterns

### Pattern 1: Dialogue Flow

```
Candidate Message
    ↓
Dialogue Orchestrator Agent
    ↓
Intent Detector Agent
    ├─→ Information Request? → Information Disclosure Agent
    ├─→ Phase Transition? → Phase Transition Agent
    └─→ Regular Response? → (skip to Examiner)
    ↓
Examiner Agent
    ↓
Response Generated
```

### Pattern 2: Evaluation Flow

```
Case Completion
    ↓
Evaluation Orchestrator Agent
    ↓
    ├─→ Heuristic Evaluator Agent ──→ Safety Gate Agent
    │
    └─→ LLM Judge Agent ──→ Score Calculator
            ↓
        Feedback Generator Agent
            ↓
        Score Report
```

### Pattern 3: Phase Transition Flow

```
Candidate Message / Time Limit
    ↓
Phase Transition Agent
    ↓
Validate Transition
    ├─→ Valid? → Execute Transition → Session Manager Agent
    └─→ Invalid? → Return Error
```

### Pattern 4: Information Disclosure Flow

```
Candidate: "What's the physical exam?"
    ↓
Intent Detector Agent → Detects: information_request(PE)
    ↓
Information Disclosure Agent
    ├─→ Check Allowed? → Yes → Get Data → Format → Return
    └─→ Check Allowed? → No → Return "Not available"
    ↓
Examiner Agent → Incorporate disclosure into response
```

---

## Agent Communication

### Communication Methods

1. **Direct Function Calls** (Synchronous)
   - Fast, simple
   - Used for simple operations
   - Example: Context Manager → Examiner Agent

2. **Message Passing** (Asynchronous)
   - Better for complex workflows
   - Used in LangGraph
   - Example: Dialogue Orchestrator → Multiple Agents

3. **Shared State** (State Graph)
   - LangGraph state management
   - Agents read/write shared state
   - Example: All agents in dialogue workflow

4. **Event-Driven** (Pub/Sub)
   - For decoupled agents
   - Used for notifications
   - Example: Timer Agent → Phase Transition Agent

### Agent State Sharing

```python
# Shared state in LangGraph
class DialogueState(TypedDict):
    candidate_message: str
    session_id: str
    current_phase: str
    dialogue_history: List[Dict]
    disclosed_information: Dict
    intent: str  # Set by Intent Detector
    information_request: Optional[str]  # Set by Intent Detector
    phase_transition: Optional[str]  # Set by Phase Transition Agent
    examiner_response: str  # Set by Examiner Agent
```

---

## Implementation Examples

### Example 1: Complete Dialogue Workflow

```python
from langgraph.graph import StateGraph, END
from typing import TypedDict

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

def create_dialogue_workflow():
    """Create complete dialogue workflow with all agents"""
    
    workflow = StateGraph(DialogueState)
    
    # Create agents
    intent_agent = IntentDetectorAgent()
    info_agent = InformationDisclosureAgent()
    transition_agent = PhaseTransitionAgent()
    examiner_agent = ExaminerAgent()
    context_agent = ContextManagerAgent()
    
    # Add nodes
    workflow.add_node("intent_detector", intent_detector_node(intent_agent))
    workflow.add_node("context_optimizer", context_optimizer_node(context_agent))
    workflow.add_node("information_handler", information_handler_node(info_agent))
    workflow.add_node("transition_handler", transition_handler_node(transition_agent))
    workflow.add_node("examiner_generator", examiner_generator_node(examiner_agent))
    
    # Set entry point
    workflow.set_entry_point("intent_detector")
    
    # Add edges
    workflow.add_edge("intent_detector", "context_optimizer")
    workflow.add_conditional_edges(
        "context_optimizer",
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

### Example 2: Evaluation Workflow

```python
def create_evaluation_workflow():
    """Create evaluation workflow with all evaluation agents"""
    
    workflow = StateGraph(EvaluationState)
    
    # Create agents
    heuristic_agent = HeuristicEvaluatorAgent()
    judge_agent = LLMJudgeAgent()
    safety_agent = SafetyGateAgent()
    feedback_agent = FeedbackGeneratorAgent()
    context_agent = ContextManagerAgent()
    
    # Add nodes
    workflow.add_node("context_optimizer", context_optimizer_node(context_agent))
    workflow.add_node("heuristic_evaluator", heuristic_evaluator_node(heuristic_agent))
    workflow.add_node("llm_evaluator", llm_evaluator_node(judge_agent))
    workflow.add_node("safety_gate_checker", safety_gate_checker_node(safety_agent))
    workflow.add_node("score_calculator", score_calculator_node)
    workflow.add_node("feedback_generator", feedback_generator_node(feedback_agent))
    
    # Parallel evaluation
    workflow.set_entry_point("context_optimizer")
    workflow.add_edge("context_optimizer", "heuristic_evaluator")
    workflow.add_edge("context_optimizer", "llm_evaluator")
    
    # Sequential steps
    workflow.add_edge("heuristic_evaluator", "safety_gate_checker")
    workflow.add_edge("safety_gate_checker", "score_calculator")
    workflow.add_edge("llm_evaluator", "score_calculator")
    workflow.add_edge("score_calculator", "feedback_generator")
    workflow.add_edge("feedback_generator", END)
    
    return workflow.compile()
```

---

## Agent Responsibilities Matrix

| Agent | Primary Responsibility | Secondary Responsibility | Interacts With |
|-------|----------------------|-------------------------|----------------|
| **Examiner Agent** | Generate responses | Ask probing questions | Intent Detector, Information Disclosure |
| **Intent Detector** | Classify intent | Extract entities | Information Disclosure, Phase Transition |
| **Information Disclosure** | Handle info requests | Format disclosures | Intent Detector, Examiner |
| **Phase Transition** | Detect transitions | Execute transitions | Intent Detector, Session Manager |
| **Heuristic Evaluator** | Pattern matching | Track hits | Safety Gate |
| **LLM Judge** | Domain scoring | Generate feedback | Feedback Generator |
| **Safety Gate** | Check safety gates | Validate critical actions | Heuristic Evaluator |
| **Feedback Generator** | Generate feedback | Synthesize results | LLM Judge, Safety Gate |
| **Dialogue Orchestrator** | Coordinate dialogue | Route messages | All dialogue agents |
| **Evaluation Orchestrator** | Coordinate evaluation | Aggregate results | All evaluation agents |
| **Context Manager** | Manage context | Optimize tokens | All agents using LLM |
| **Completion Detector** | Detect completion | Validate criteria | Session Manager |
| **Timer Agent** | Track time | Auto-transition | Phase Transition |
| **Ranking Agent** | Calculate ranks | Update rankings | Evaluation Orchestrator |

---

## Agent Use Cases Summary

### Real-Time (During Case)

1. **Candidate sends message** → Dialogue Orchestrator → Intent Detector → Information Disclosure / Phase Transition / Examiner → Response
2. **Time limit reached** → Timer Agent → Phase Transition Agent → Auto-transition
3. **Information requested** → Information Disclosure Agent → Check allowed → Disclose or deny

### Post-Completion (After Case)

1. **Case completes** → Evaluation Orchestrator → Heuristic + LLM (parallel) → Safety Gates → Scoring → Feedback → Report
2. **Score report created** → Ranking Agent → Update rankings → Display results

### Support Operations

1. **Context optimization** → Context Manager → Optimize for agent → Pass to agent
2. **Completion check** → Completion Detector → Check criteria → Trigger evaluation if complete

---

## Benefits of Agent Architecture

1. **Separation of Concerns**: Each agent has single responsibility
2. **Testability**: Test agents independently
3. **Maintainability**: Easy to modify individual agents
4. **Extensibility**: Easy to add new agents
5. **Parallelization**: Run agents in parallel where possible
6. **Observability**: Track agent execution
7. **Error Isolation**: Errors in one agent don't break others
8. **Reusability**: Agents can be reused in different workflows

---

## Next Steps

1. **Start with Core Agents**: Examiner, Intent Detector, Information Disclosure
2. **Add Orchestration**: Dialogue Orchestrator
3. **Add Evaluation Agents**: Heuristic, LLM Judge, Safety Gate
4. **Add Support Agents**: Context Manager, Timer
5. **Integrate with LangGraph**: Create workflows

---

**Status**: ✅ **Comprehensive Agent Architecture Designed**

**Total Agents**: 15 agents across 4 categories

**Priority**: **P1 (High)** - Will significantly improve system architecture

