# Feature Flag Guide

**Purpose**: Control which implementation is used (old services vs. new LangGraph workflows)

---

## What is a Feature Flag?

A **feature flag** is a configuration setting that allows you to enable or disable a feature without changing code. It's like a light switch for features.

In our case, we have a feature flag that controls whether to use:
- **Old implementation**: Traditional service-based code (current, stable)
- **New implementation**: LangGraph agent-based workflows (new, being tested)

---

## Feature Flag Details

### Location

**File**: `server/app/core/config.py`

**Definition**:
```python
# Feature Flags
USE_AGENT_ARCHITECTURE: bool = False  # Enable agent-based implementation
USE_LANGGRAPH_WORKFLOWS: bool = False  # Enable LangGraph workflows
```

### Current Value

**Default**: `False` (disabled)

This means:
- ✅ System uses **old service-based code** (current implementation)
- ❌ System does **NOT** use new LangGraph workflows

---

## How It Works

### When `USE_LANGGRAPH_WORKFLOWS = False` (Default)

```
User Request
    ↓
API Route
    ↓
Adapter (checks flag: False)
    ↓
Old Service (DialogueService / EvaluationService)
    ↓
Response
```

**Behavior**: System works exactly as it did before migration

---

### When `USE_LANGGRAPH_WORKFLOWS = True` (Enabled)

```
User Request
    ↓
API Route
    ↓
Adapter (checks flag: True)
    ↓
LangGraph Workflow (new agent-based)
    ↓
Response
```

**Behavior**: System uses new LangGraph workflows with agents

---

## Where It's Used

### 1. Dialogue Service Adapter

**File**: `server/app/adapters/dialogue_service_adapter.py`

```python
if settings.USE_LANGGRAPH_WORKFLOWS and self.workflow:
    # Use new LangGraph workflow
    return await self._process_with_workflow(...)
else:
    # Use old DialogueService
    return await self.old_service.process_message(...)
```

**Controls**: Whether dialogue uses LangGraph workflow or old `DialogueService`

---

### 2. Evaluation Service Adapter

**File**: `server/app/adapters/evaluation_service_adapter.py`

```python
if settings.USE_LANGGRAPH_WORKFLOWS and self.workflow:
    # Use new LangGraph workflow
    return await self._evaluate_with_workflow(...)
else:
    # Use old EvaluationService
    return await self.old_service.evaluate_session(...)
```

**Controls**: Whether evaluation uses LangGraph workflow or old `EvaluationService`

---

## How to Enable/Disable

### Option 1: Change in Code (Development)

**File**: `server/app/core/config.py`

```python
# Disable (default)
USE_LANGGRAPH_WORKFLOWS: bool = False

# Enable
USE_LANGGRAPH_WORKFLOWS: bool = True
```

**Note**: Requires code change and restart

---

### Option 2: Environment Variable (Recommended)

**File**: `.env` (in server directory)

```bash
# Disable (default)
USE_LANGGRAPH_WORKFLOWS=false

# Enable
USE_LANGGRAPH_WORKFLOWS=true
```

**Note**: No code change needed, just restart server

---

### Option 3: Runtime Configuration (Future)

Could be added to admin panel or database configuration (not implemented yet)

---

## Testing Strategy

### Phase 1: Test with Flag OFF (Current)

**Status**: ✅ **DEFAULT**

- System uses old services
- Should work exactly as before
- No risk, no changes

**Action**: Verify everything works as expected

---

### Phase 2: Test with Flag ON (Staging)

**Status**: ⚠️ **TESTING**

- System uses new LangGraph workflows
- Compare outputs with old implementation
- Monitor for errors

**Action**: 
1. Enable flag in staging environment
2. Test dialogue and evaluation
3. Compare results
4. Monitor logs

---

### Phase 3: Enable in Production

**Status**: 🎯 **FUTURE**

- Enable flag in production
- Monitor closely
- Have rollback plan ready

**Action**:
1. Enable flag
2. Monitor for issues
3. Rollback if needed (set flag to `False`)

---

## What Gets Switched

### Dialogue System

**Old (Flag OFF)**:
- `DialogueService` → `ExaminerService`
- Monolithic service
- Direct method calls

**New (Flag ON)**:
- `DialogueWorkflow` → `ExaminerAgent` → `IntentDetectorAgent` → etc.
- LangGraph workflow
- Agent-based orchestration

---

### Evaluation System

**Old (Flag OFF)**:
- `EvaluationService` → `HeuristicEvaluationService` → `LLMEvaluationService` → etc.
- Sequential service calls
- Direct orchestration

**New (Flag ON)**:
- `EvaluationWorkflow` → `HeuristicEvaluatorAgent` → `LLMJudgeAgent` → etc.
- LangGraph workflow
- Agent-based orchestration

---

## Benefits of Feature Flag

### ✅ Safety
- Can enable/disable without code changes
- Quick rollback if issues occur
- Test in production without risk

### ✅ Gradual Migration
- Migrate one component at a time
- Test incrementally
- Low risk at each step

### ✅ A/B Testing
- Compare old vs. new implementations
- Measure performance differences
- Validate correctness

### ✅ Zero Downtime
- Switch implementations without restart (if using runtime config)
- No service interruption
- Seamless transition

---

## Current Status

### Feature Flag State

```python
USE_LANGGRAPH_WORKFLOWS: bool = False  # DISABLED (default)
```

### System Behavior

- **Dialogue**: Uses `DialogueService` (old)
- **Evaluation**: Uses `EvaluationService` (old)
- **Status**: Stable, production-ready

### New Code Status

- **Dialogue Workflow**: ✅ Created, ready to use
- **Evaluation Workflow**: ✅ Created, ready to use
- **Agents**: ✅ All created and ready
- **Adapters**: ✅ Integrated and routing correctly

---

## Enabling the Feature Flag

### Step 1: Enable in Development

**File**: `server/app/core/config.py` or `.env`

```python
USE_LANGGRAPH_WORKFLOWS: bool = True
```

### Step 2: Restart Server

```bash
# Restart FastAPI server
# The adapter will detect the flag change and use workflows
```

### Step 3: Test

- Test dialogue: Send messages, check responses
- Test evaluation: Complete a session, evaluate it
- Compare: Check if results match old implementation

### Step 4: Monitor

- Check logs for errors
- Monitor performance
- Verify correctness

---

## Rollback Plan

If issues occur:

### Quick Rollback

**Option 1**: Set flag to `False` in code
```python
USE_LANGGRAPH_WORKFLOWS: bool = False
```

**Option 2**: Set flag to `False` in `.env`
```bash
USE_LANGGRAPH_WORKFLOWS=false
```

**Option 3**: Remove flag from `.env` (defaults to `False`)

### Restart Server

```bash
# Restart to apply changes
# System will immediately use old services
```

---

## Summary

### What is it?
A configuration setting that controls which implementation is used

### Where is it?
`server/app/core/config.py` (or `.env` file)

### Current value?
`False` (disabled - uses old services)

### How to enable?
Set `USE_LANGGRAPH_WORKFLOWS=True` in config or `.env`

### What does it control?
- Dialogue: Old `DialogueService` vs. New `DialogueWorkflow`
- Evaluation: Old `EvaluationService` vs. New `EvaluationWorkflow`

### Why use it?
- Safe migration
- Easy rollback
- Gradual testing
- Zero downtime switching

---

**Status**: Feature flag is ready and working. System currently uses old services (safe default).

