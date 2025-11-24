# Phase 12: Testing Guide - Enable Feature Flag in Staging

**Status**: ✅ Ready for Testing

## Overview

Phase 12 is about testing the LangGraph implementation in a staging-like environment before production. Since you're in development, this guide helps you test everything thoroughly.

## Pre-Testing Checklist

- ✅ Phase 9: Phase State Machine created
- ✅ Phase 10: Support Agents created
- ✅ Phase 11: Agents enhanced
- ✅ Feature flag exists: `USE_LANGGRAPH_WORKFLOWS`
- ✅ Adapters are in place

## Testing Steps

### Step 1: Enable Feature Flag

**Option 1: Via `.env` file**
```bash
# In server/.env
USE_LANGGRAPH_WORKFLOWS=true
```

**Option 2: Via `config.py`**
```python
# In server/app/core/config.py
USE_LANGGRAPH_WORKFLOWS: bool = True
```

### Step 2: Restart Server

```bash
cd server
uvicorn app.main:app --reload --port 8001
```

### Step 3: Verify Workflow Initialization

Check server logs for:
```
LangGraph dialogue workflow initialized
LangGraph evaluation workflow initialized
```

### Step 4: Test Dialogue Flow

**Test Cases:**

1. **Basic Message**
   - Send a regular message
   - Verify examiner responds
   - Check logs show workflow execution

2. **Information Request**
   - Send: "Can I see the labs?"
   - Verify information is disclosed
   - Check intent detection worked

3. **Phase Transition**
   - Send: "Let's move to the operative plan"
   - Verify phase transition occurs
   - Check phase updated in session

4. **Multiple Turns**
   - Have a full conversation
   - Verify context is maintained
   - Check turn count increments

### Step 5: Test Evaluation Flow

**Test Cases:**

1. **Complete Session**
   - Complete a full case
   - Trigger evaluation
   - Verify evaluation workflow runs

2. **Check Score Report**
   - Verify score report is created
   - Check all domains are scored
   - Verify feedback is generated

### Step 6: Compare with Old Service

**Test with Feature Flag OFF:**
```bash
# Set USE_LANGGRAPH_WORKFLOWS=false
# Restart server
# Run same test cases
# Compare outputs
```

**Compare:**
- Response quality
- Response time
- Scores (should be similar)
- Error handling

### Step 7: Performance Testing

**Metrics to Check:**
- Response time per message
- Evaluation time
- Memory usage
- Error rate

**Expected:**
- Response time: Similar or slightly slower (acceptable)
- Evaluation time: Similar
- Memory: Slightly higher (acceptable)
- Error rate: Should be 0%

### Step 8: Error Handling

**Test Error Scenarios:**
1. Invalid session ID
2. Missing case data
3. LLM API errors
4. Database errors

**Verify:**
- Errors are handled gracefully
- User-friendly error messages
- System doesn't crash
- Logs show errors clearly

## Test Results Template

```markdown
## Test Results - [Date]

### Dialogue Flow
- [ ] Basic message: ✅/❌
- [ ] Information request: ✅/❌
- [ ] Phase transition: ✅/❌
- [ ] Multiple turns: ✅/❌

### Evaluation Flow
- [ ] Evaluation runs: ✅/❌
- [ ] Score report created: ✅/❌
- [ ] Feedback generated: ✅/❌

### Performance
- Response time: [X]ms (baseline: [Y]ms)
- Evaluation time: [X]s (baseline: [Y]s)
- Memory usage: [X]MB

### Errors
- Errors encountered: [List]
- Error handling: ✅/❌

### Comparison with Old Service
- Response quality: Similar/Better/Worse
- Scores: Similar (within 5%)
- Performance: Similar/Better/Worse

### Overall
- Status: ✅ Ready / ⚠️ Issues Found / ❌ Not Ready
- Issues: [List]
```

## Common Issues & Solutions

### Issue: Workflow not initializing
**Solution**: Check LangGraph is installed, check logs for errors

### Issue: Responses different from old service
**Solution**: This is expected - workflows may have slight differences. Verify quality is acceptable.

### Issue: Performance slower
**Solution**: Check if within acceptable range (<20% slower). Optimize if needed.

### Issue: Errors in workflow
**Solution**: Check logs, verify all agents are working, check database connections

## Next Steps

After successful testing:
- ✅ Document any issues found
- ✅ Proceed to Phase 13 (Fix Issues) if needed
- ✅ Or proceed to Phase 14 (Production) if all good

## Rollback Plan

If issues found:
1. Set `USE_LANGGRAPH_WORKFLOWS=false`
2. Restart server
3. System uses old service
4. Fix issues
5. Re-test

---

**Status**: Ready for testing! 🧪

