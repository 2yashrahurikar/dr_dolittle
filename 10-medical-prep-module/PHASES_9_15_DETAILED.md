# Phases 9-15: Optional Enhancement Phases

**Status**: ⏳ Not Implemented (Optional)  
**Priority**: Low to Medium (Enhancements, not critical)

---

## Overview

Phases 9-15 are **optional enhancements** that build on top of the core migration (Phases 0-8). The system is fully functional without them, but they add advanced features and optimizations.

---

## Phase 9: Create Phase State Machine

**Duration**: 3 days  
**Risk**: ⚠️ **LOW**  
**Priority**: **LOW** (Nice to have)

### What It Does

Creates a dedicated LangGraph workflow specifically for managing phase transitions as a state machine.

### Current State

- ✅ Phase transitions are handled by `PhaseTransitionAgent` in the dialogue workflow
- ✅ Works fine, but transitions are embedded in dialogue flow

### What Phase 9 Adds

A **dedicated state machine** that explicitly models the phase flow:

```
Case Intro → Workup → Op Plan → Intraop → [Complication?] → Post-op → Debrief → End
```

### Why It's Optional

- Current implementation already handles phase transitions
- This would be a refactor for better organization, not new functionality
- Can be added later if needed

### Code Example

```python
# server/app/workflows/phase_state_machine.py
def create_phase_state_machine():
    workflow = StateGraph(PhaseState)
    
    # Each phase is a node
    phases = ["case_intro", "workup", "op_plan", "intraop", 
              "complication", "post_op", "debrief"]
    
    for phase in phases:
        workflow.add_node(phase, create_phase_node(phase))
    
    # Define transitions
    workflow.set_entry_point("case_intro")
    workflow.add_edge("case_intro", "workup")
    workflow.add_edge("workup", "op_plan")
    # ... etc
```

### Benefits

- ✅ Clearer phase flow visualization
- ✅ Easier to add phase-specific logic
- ✅ Better separation of concerns

### When to Do It

- If you want to add complex phase-specific logic
- If you need to visualize phase flow
- If you want to add phase timers or phase-specific rules

---

## Phase 10: Add Support Agents

**Duration**: 3 days  
**Risk**: ⚠️ **LOW**  
**Priority**: **MEDIUM** (Useful features)

### What It Does

Creates support agents that help with context management, timing, and completion detection.

### Agents to Create

#### 1. **ContextManagerAgent** 📚
**Purpose**: Manages conversation context and token limits

**What it does**:
- Optimizes dialogue history for LLM calls
- Prevents token limit issues
- Summarizes old messages when context gets too long
- Provides context strategies (recent, summary, key points)

**Why it's useful**:
- Long dialogues can exceed token limits
- Need to keep important context while removing old messages
- Different agents need different context strategies

**Example**:
```python
agent = ContextManagerAgent(max_tokens=8000)
optimized_context = await agent.optimize_context(
    dialogue_history=long_history,
    agent_type="examiner",
    strategy="recent"  # or "summary", "key_points"
)
```

---

#### 2. **TimerAgent** ⏱️
**Purpose**: Manages phase timers and time warnings

**What it does**:
- Tracks time spent in each phase
- Warns when approaching time limits
- Suggests moving to next phase if time is running out
- Provides time-based signals

**Why it's useful**:
- Cases have time limits per phase
- Need to warn candidates about time
- Can auto-advance if time expires

**Example**:
```python
agent = TimerAgent()
time_status = await agent.check_time(
    phase="Workup",
    time_limit=10,  # minutes
    elapsed=8  # minutes
)
# Returns: {"warning": "2 minutes remaining", "should_advance": false}
```

---

#### 3. **CompletionDetectorAgent** ✅
**Purpose**: Automatically detects when a case is complete

**What it does**:
- Uses LLM to check if candidate has covered all required steps
- Detects "adequate medical management"
- Auto-completes session when appropriate
- Triggers evaluation automatically

**Why it's useful**:
- Currently, users must manually complete sessions
- Can detect completion from dialogue
- Enables auto-evaluation

**Example**:
```python
agent = CompletionDetectorAgent()
completion = await agent.check_completion(
    session=session,
    case=case
)
# Returns: {
#   "is_complete": true,
#   "reason": "all_phases_covered",
#   "missing_requirements": []
# }
```

### When to Do It

- **ContextManagerAgent**: If you're hitting token limits or want better context management
- **TimerAgent**: If you want time-based features or warnings
- **CompletionDetectorAgent**: If you want auto-completion (highly recommended!)

**Recommendation**: Do **CompletionDetectorAgent** first (most useful), then others as needed.

---

## Phase 11: Enhance Agents

**Duration**: 2 days  
**Risk**: ⚠️ **MEDIUM** (More complex logic)  
**Priority**: **LOW** (Optimization)

### What It Does

Enhances agents beyond simple wrappers by adding:
- Agent-specific tools
- Better prompts
- More sophisticated logic
- LangChain ReAct agents

### Current State

- ✅ Agents are simple wrappers around existing services
- ✅ They work, but could be more intelligent

### What Phase 11 Adds

#### Enhanced Intent Detector with Tools

```python
class IntentDetectorAgent:
    def __init__(self):
        # Use LangChain ReAct agent with tools
        self.agent = create_react_agent(
            llm=self.llm,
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
            ]
        )
```

### Benefits

- ✅ More intelligent agent behavior
- ✅ Better reasoning capabilities
- ✅ Can use tools for complex tasks
- ✅ More accurate intent detection

### When to Do It

- If you want more sophisticated agent behavior
- If current agents aren't accurate enough
- If you want to add agent-specific tools

---

## Phase 12: Enable Feature Flag (Staging)

**Duration**: 2 days  
**Risk**: ⚠️ **MEDIUM** (First production-like use)  
**Priority**: **MEDIUM** (Testing phase)

### What It Does

Enables the LangGraph workflows in a staging environment for testing.

### Current State

- ✅ Feature flag exists (`USE_LANGGRAPH_WORKFLOWS`)
- ✅ You've enabled it locally
- ⏳ Not tested in staging/production environment

### What Phase 12 Does

1. Set feature flag to `True` in staging
2. Monitor for issues
3. Compare outputs with old service
4. Performance testing
5. End-to-end testing

### Testing Checklist

- ✅ Complete case simulation
- ✅ Evaluation workflow
- ✅ Phase transitions
- ✅ Error handling
- ✅ Performance (response times)
- ✅ Compare scores with old service

### When to Do It

- After thorough local testing
- Before production deployment
- When ready to validate in staging

---

## Phase 13: Fix Issues & Optimize

**Duration**: 3 days  
**Risk**: ⚠️ **LOW** (Bug fixes only)  
**Priority**: **LOW** (As needed)

### What It Does

Fixes any issues found during Phase 12 (staging testing) and optimizes:
- Agent prompts
- Error handling
- Logging
- Performance

### When to Do It

- After Phase 12 (staging testing)
- If issues are found
- For optimization

---

## Phase 14: Enable in Production

**Duration**: 2 days  
**Risk**: ⚠️ **MEDIUM** (Production deployment)  
**Priority**: **MEDIUM** (Final step)

### What It Does

Enables LangGraph workflows in production environment.

### Steps

1. Set feature flag to `True` in production config
2. Monitor closely (first 24-48 hours)
3. Have rollback plan ready
4. Watch for:
   - Errors
   - Performance issues
   - User complaints
   - Score discrepancies

### Rollback Plan

If issues occur:
1. Set `USE_LANGGRAPH_WORKFLOWS = False` (immediate rollback)
2. System automatically uses old service
3. Investigate issues
4. Fix and re-enable

### When to Do It

- After successful staging testing (Phase 12)
- After fixing any issues (Phase 13)
- When confident in stability

---

## Phase 15: Remove Old Services

**Duration**: 3 days  
**Risk**: ⚠️ **MEDIUM** (Removing code)  
**Priority**: **LOW** (Cleanup, after stable period)

### What It Does

Removes deprecated service files after a stable period (2-4 weeks).

### Current State

- ✅ Old services still exist (for backward compatibility)
- ✅ Adapters use them when feature flag is OFF
- ✅ Can switch back if needed

### What Phase 15 Does

After 2-4 weeks of stable production use:
1. Remove old service files:
   - `dialogue_service.py`
   - `examiner_service.py`
   - `evaluation_service.py` (orchestration part)
2. Update adapters (remove old service references)
3. Clean up imports

### Files to Remove

```bash
# After stable period
rm server/app/services/medical_prep/dialogue_service.py
rm server/app/services/medical_prep/examiner_service.py
# Keep services that became agents (heuristic, LLM, safety gate, scoring)
```

### When to Do It

- **Only after 2-4 weeks of stable production use**
- When confident old services are no longer needed
- For code cleanup

### Risk

- ⚠️ Can't rollback to old service after removal
- ✅ But adapters still provide interface, so low risk

---

## Summary Table

| Phase | Duration | Risk | Priority | What It Does | When to Do |
|-------|----------|------|----------|--------------|------------|
| **9** | 3 days | Low | Low | Phase state machine | If you want better phase organization |
| **10** | 3 days | Low | **Medium** | Support agents (Context, Timer, Completion) | **CompletionDetector recommended** |
| **11** | 2 days | Medium | Low | Enhance agents with tools | If you want smarter agents |
| **12** | 2 days | Medium | **Medium** | Enable in staging | Before production |
| **13** | 3 days | Low | Low | Fix issues | After staging testing |
| **14** | 2 days | Medium | **Medium** | Enable in production | After staging success |
| **15** | 3 days | Medium | Low | Remove old code | After 2-4 weeks stable |

---

## Recommendations

### High Priority (Do These)

1. **Phase 10 - CompletionDetectorAgent** ⭐
   - Enables auto-completion
   - Very useful feature
   - Relatively simple to implement

2. **Phase 12 - Staging Testing** ⭐
   - Important before production
   - Validates everything works

3. **Phase 14 - Production Enablement** ⭐
   - Final step for full migration

### Medium Priority (Nice to Have)

4. **Phase 10 - ContextManagerAgent**
   - If hitting token limits
   - If want better context management

5. **Phase 10 - TimerAgent**
   - If want time-based features

### Low Priority (Optional)

6. **Phase 9 - Phase State Machine**
   - Only if you want better phase organization

7. **Phase 11 - Enhance Agents**
   - Only if current agents aren't good enough

8. **Phase 13 - Fix Issues**
   - As needed after staging

9. **Phase 15 - Remove Old Code**
   - After stable period (2-4 weeks)

---

## Current Status

**You're at**: Phase 8 complete ✅

**Next steps**:
1. Test the current implementation (you've enabled the feature flag)
2. If you want auto-completion: Do **Phase 10 - CompletionDetectorAgent**
3. When ready for production: Do **Phase 12 → 13 → 14**

**You don't need to do all phases!** The system is fully functional with Phases 0-8.

---

**Status**: ✅ Core migration complete. Phases 9-15 are optional enhancements.

