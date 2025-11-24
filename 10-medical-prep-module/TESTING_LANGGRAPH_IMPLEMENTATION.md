# Testing LangGraph & Agent-Based Implementation

**Status**: Ready for Testing  
**Current State**: Feature flag OFF (using old services)  
**Goal**: Test new LangGraph workflows with agents

---

## ✅ Yes, Old Implementation Still Exists!

The old services are **still there** and **still being used**:

- ✅ `DialogueService` - Still exists at `server/app/services/medical_prep/dialogue_service.py`
- ✅ `EvaluationService` - Still exists at `server/app/services/medical_prep/evaluation_service.py`
- ✅ All old services are intact and working

**Why?** This is intentional! We use an **adapter pattern** that routes to either:
- Old services (when flag is OFF) ← **Currently active**
- New workflows (when flag is ON) ← **Ready to test**

---

## How to Test New Implementation

### Step 1: Enable Feature Flag

**Option A: Using Environment Variable (Recommended)**

Create or update `.env` file in `server/` directory:

```bash
# server/.env
USE_LANGGRAPH_WORKFLOWS=true
```

**Option B: Update Config File**

Edit `server/app/core/config.py`:

```python
# Feature Flags
USE_AGENT_ARCHITECTURE: bool = False
USE_LANGGRAPH_WORKFLOWS: bool = True  # Change to True
```

---

### Step 2: Restart Server

```bash
cd server
# Stop current server (Ctrl+C if running)
# Start server again
uvicorn app.main:app --reload --port 8001
```

**Or if using a process manager:**
```bash
# Restart your server process
```

---

### Step 3: Verify Feature Flag is Active

Check server logs on startup. You should see:

```
INFO: LangGraph dialogue workflow initialized
INFO: LangGraph evaluation workflow initialized
```

If you see errors, check:
- LangGraph is installed: `pip install langgraph>=0.0.20`
- All imports are correct
- No syntax errors in workflow files

---

## Testing Checklist

### ✅ Test 1: Dialogue System

**What to Test**:
- Send messages in a dialogue session
- Check examiner responses
- Test information requests (e.g., "I'd like to see the physical exam")
- Test phase transitions (e.g., "Let's move to the operative plan")

**How to Test**:

1. **Start a Session**:
   ```bash
   POST /api/v1/medical-prep/sessions
   {
     "case_id": "your_case_id",
     "user_id": "your_user_id"
   }
   ```

2. **Send a Message**:
   ```bash
   POST /api/v1/medical-prep/dialogue/sessions/{session_id}/message
   {
     "message": "I'd like to see the physical exam findings"
   }
   ```

3. **Check Response**:
   - Should get examiner response
   - Should handle information disclosure if requested
   - Should detect intent correctly

**Expected Behavior**:
- ✅ Examiner responds appropriately
- ✅ Information requests are handled
- ✅ Phase transitions work
- ✅ Turn logs are created
- ✅ Session state is updated

**What's Different**:
- Uses `DialogueWorkflow` instead of `DialogueService`
- Uses agents (ExaminerAgent, IntentDetectorAgent, etc.)
- LangGraph orchestrates the flow

---

### ✅ Test 2: Evaluation System

**What to Test**:
- Complete a session
- Evaluate the session
- Check score report
- Verify feedback generation

**How to Test**:

1. **Complete a Session** (or use existing completed session)

2. **Evaluate Session**:
   ```bash
   POST /api/v1/medical-prep/evaluation/sessions/{session_id}/evaluate
   ```

3. **Check Results**:
   ```bash
   GET /api/v1/medical-prep/evaluation/sessions/{session_id}/results
   ```

**Expected Behavior**:
- ✅ Heuristic checks run
- ✅ LLM evaluation runs
- ✅ Safety gates checked
- ✅ Overall score calculated
- ✅ Feedback generated
- ✅ Score report saved

**What's Different**:
- Uses `EvaluationWorkflow` instead of `EvaluationService`
- Uses agents (HeuristicEvaluatorAgent, LLMJudgeAgent, etc.)
- LangGraph orchestrates the flow

---

## Changes Required

### Minimal Changes (Just Enable Flag)

**Only 1 change needed**:

1. **Enable Feature Flag**:
   ```bash
   # In server/.env
   USE_LANGGRAPH_WORKFLOWS=true
   ```

2. **Restart Server**

That's it! The adapters handle everything else.

---

### Optional: Verify Dependencies

**Check LangGraph is installed**:

```bash
cd server
pip list | grep langgraph
```

**Should see**:
```
langgraph         0.0.20 (or higher)
```

**If not installed**:
```bash
pip install langgraph>=0.0.20
```

---

## What Happens When You Enable the Flag

### Before (Flag OFF)

```
API Request
    ↓
DialogueServiceAdapter
    ↓ (checks flag: False)
DialogueService (old)
    ↓
Response
```

### After (Flag ON)

```
API Request
    ↓
DialogueServiceAdapter
    ↓ (checks flag: True)
DialogueWorkflow (new)
    ↓
ExaminerAgent → IntentDetectorAgent → InformationDisclosureAgent → etc.
    ↓
Response
```

---

## Testing Scenarios

### Scenario 1: Basic Dialogue

**Test**: Send a simple message

```bash
POST /api/v1/medical-prep/dialogue/sessions/{id}/message
{
  "message": "I would start IV antibiotics"
}
```

**Check**:
- ✅ Response received
- ✅ Examiner responds appropriately
- ✅ Turn log created
- ✅ No errors in logs

---

### Scenario 2: Information Request

**Test**: Request information

```bash
POST /api/v1/medical-prep/dialogue/sessions/{id}/message
{
  "message": "Can I see the physical exam findings?"
}
```

**Check**:
- ✅ Intent detected (information_request)
- ✅ Information disclosed
- ✅ Examiner response includes information
- ✅ Disclosed information tracked in session

---

### Scenario 3: Phase Transition

**Test**: Request phase transition

```bash
POST /api/v1/medical-prep/dialogue/sessions/{id}/message
{
  "message": "Let's move to the operative plan"
}
```

**Check**:
- ✅ Intent detected (phase_transition)
- ✅ Phase transitioned
- ✅ Session phase updated
- ✅ Phase transition logged

---

### Scenario 4: Evaluation

**Test**: Evaluate completed session

```bash
POST /api/v1/medical-prep/evaluation/sessions/{id}/evaluate
```

**Check**:
- ✅ Heuristic checks run
- ✅ LLM evaluation runs
- ✅ Safety gates checked
- ✅ Score calculated
- ✅ Feedback generated
- ✅ Score report saved

---

## Monitoring & Debugging

### Check Logs

**Look for these log messages**:

**When workflow is used**:
```
INFO: LangGraph dialogue workflow initialized
INFO: Processing with workflow
INFO: Intent detected: information_request
INFO: Running heuristic checks for session {id}
INFO: Running LLM evaluation for session {id}
```

**If errors occur**:
```
ERROR: Error processing with workflow: {error}
WARNING: Falling back to old DialogueService
```

---

### Verify Which Implementation is Running

**Check adapter logs**:

```python
# In dialogue_service_adapter.py or evaluation_service_adapter.py
# Look for these log messages:

# Using workflow:
"LangGraph dialogue workflow initialized"
"Processing with workflow"

# Using old service:
"Falling back to old DialogueService"
```

---

## Rollback Plan

If you encounter issues:

### Quick Rollback

**Option 1**: Disable flag in `.env`
```bash
USE_LANGGRAPH_WORKFLOWS=false
```

**Option 2**: Disable flag in `config.py`
```python
USE_LANGGRAPH_WORKFLOWS: bool = False
```

**Then restart server** - System immediately uses old services

---

## Comparison Testing

### Test Both Implementations

**Step 1**: Test with flag OFF
- Run test cases
- Record results
- Note behavior

**Step 2**: Test with flag ON
- Run same test cases
- Record results
- Compare with flag OFF results

**Step 3**: Compare
- Responses should be similar (may have minor differences)
- Scores should be comparable
- Functionality should be identical

---

## Expected Differences

### Minor Differences (OK)

- **Response wording**: LLM may phrase things slightly differently
- **Timing**: Workflow may be slightly faster/slower
- **Log messages**: Different log format

### Major Differences (Investigate)

- **Missing functionality**: Something that worked before doesn't work
- **Errors**: New errors appearing
- **Incorrect scores**: Scores significantly different
- **Missing data**: Data not being saved

---

## Troubleshooting

### Issue: Workflow not initializing

**Check**:
1. LangGraph installed: `pip install langgraph>=0.0.20`
2. Feature flag is `True`
3. No import errors in workflow files
4. Check server logs for errors

**Fix**:
```bash
pip install langgraph>=0.0.20
# Restart server
```

---

### Issue: Errors when using workflow

**Check**:
1. Server logs for error details
2. Workflow state structure matches
3. Agents are properly initialized

**Fix**:
- Check error logs
- Verify all agents exist
- Check workflow state structure

---

### Issue: Fallback to old service

**Check**:
1. Feature flag is `True`
2. Workflow initialized successfully
3. No errors in workflow execution

**Fix**:
- Check logs for initialization errors
- Verify workflow file syntax
- Check agent imports

---

## Summary

### To Test New Implementation:

1. **Enable Feature Flag**:
   ```bash
   # In server/.env
   USE_LANGGRAPH_WORKFLOWS=true
   ```

2. **Restart Server**

3. **Test**:
   - Send dialogue messages
   - Evaluate sessions
   - Check logs

4. **Compare**: Results should be similar to old implementation

### Old Implementation Status:

- ✅ **Still exists** and **still works**
- ✅ **Currently active** (flag is OFF)
- ✅ **Can switch back** anytime (set flag to False)

### Changes Required:

- **Minimal**: Just enable feature flag
- **No code changes** needed
- **No API changes** needed
- **No database changes** needed

---

**Ready to test!** Just enable the flag and restart the server.

