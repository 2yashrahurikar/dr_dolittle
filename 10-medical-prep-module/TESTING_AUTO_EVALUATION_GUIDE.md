# Testing Auto-Evaluation Feature - Complete Guide

**Status**: Ready for Testing  
**Feature**: Auto-evaluation trigger and status tracking

---

## 🧪 Testing Overview

### What to Test

1. **Auto-Evaluation Trigger**
   - Session completion triggers evaluation automatically
   - Evaluation runs in background
   - Status updates correctly

2. **Evaluation Status Tracking**
   - Status changes: `pending` → `evaluating` → `completed`
   - Status polling endpoint works
   - Error handling (status becomes `failed`)

3. **End-to-End Flow**
   - Complete session → Auto-evaluate → Get results
   - Frontend can poll and display results

---

## 📋 Pre-Testing Setup

### 1. Ensure Feature Flag is Enabled

```bash
# Check server/.env
USE_LANGGRAPH_WORKFLOWS=true
```

### 2. Start Server

```bash
cd server
uvicorn app.main:app --reload --port 8001
```

### 3. Verify Server Logs

Look for:
```
LangGraph dialogue workflow initialized
LangGraph evaluation workflow initialized
```

---

## 🧪 Test Cases

### Test 1: Basic Auto-Evaluation Flow

**Steps**:
1. Start a session for a case
2. Have a conversation (send a few messages)
3. Complete the session
4. Check evaluation status immediately
5. Poll status until completed
6. Verify score report exists

**API Calls**:
```bash
# 1. Start session
POST /api/v1/medical-prep/sessions/start
{
  "case_id": "your_case_id"
}

# 2. Send messages (repeat a few times)
POST /api/v1/medical-prep/dialogue/sessions/{session_id}/message
{
  "message": "I'd like to see the physical exam findings"
}

# 3. Complete session
POST /api/v1/medical-prep/sessions/{session_id}/complete

# 4. Check status immediately
GET /api/v1/medical-prep/sessions/{session_id}/evaluation/status

# 5. Poll status (repeat every 2 seconds)
GET /api/v1/medical-prep/sessions/{session_id}/evaluation/status

# 6. Get results when status is "completed"
GET /api/v1/medical-prep/evaluation/sessions/{session_id}/results
```

**Expected Results**:
- ✅ Session status becomes `completed`
- ✅ Evaluation status starts as `pending`
- ✅ Status changes to `evaluating` within 1-2 seconds
- ✅ Status changes to `completed` after evaluation (10-30 seconds)
- ✅ `score_report_id` is set when completed
- ✅ Score report can be retrieved

---

### Test 2: Status Polling

**Steps**:
1. Complete a session
2. Poll status endpoint every 2 seconds
3. Track status changes
4. Verify final status

**API Calls**:
```bash
# Poll status
GET /api/v1/medical-prep/sessions/{session_id}/evaluation/status
```

**Expected Response Sequence**:
```json
// First call (immediately after completion)
{
  "session_id": "session123",
  "status": "pending",
  "score_report_id": null,
  "message": "Evaluation pending"
}

// Second call (1-2 seconds later)
{
  "session_id": "session123",
  "status": "evaluating",
  "score_report_id": null,
  "message": "Grading in progress..."
}

// Final call (10-30 seconds later)
{
  "session_id": "session123",
  "status": "completed",
  "score_report_id": "report456",
  "message": "Evaluation completed"
}
```

---

### Test 3: Error Handling

**Steps**:
1. Create a session with invalid case data
2. Try to complete and evaluate
3. Verify error handling

**Expected**:
- ✅ Status becomes `failed` if evaluation errors
- ✅ Error logged in server logs
- ✅ User can retry evaluation manually

---

### Test 4: Manual Evaluation (Fallback)

**Steps**:
1. Complete a session
2. Wait for auto-evaluation to fail (or manually trigger)
3. Manually call evaluation endpoint
4. Verify it works

**API Call**:
```bash
POST /api/v1/medical-prep/evaluation/sessions/{session_id}/evaluate
```

**Expected**:
- ✅ Manual evaluation works
- ✅ Status updates correctly
- ✅ Results are the same as auto-evaluation

---

## 🔧 Testing Tools

### Option 1: Using cURL

```bash
# Set variables
SESSION_ID="your_session_id"
CASE_ID="your_case_id"
TOKEN="your_auth_token"

# Complete session
curl -X POST "http://localhost:8001/api/v1/medical-prep/sessions/${SESSION_ID}/complete" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json"

# Poll status
curl -X GET "http://localhost:8001/api/v1/medical-prep/sessions/${SESSION_ID}/evaluation/status" \
  -H "Authorization: Bearer ${TOKEN}"

# Get results (when completed)
curl -X GET "http://localhost:8001/api/v1/medical-prep/evaluation/sessions/${SESSION_ID}/results" \
  -H "Authorization: Bearer ${TOKEN}"
```

### Option 2: Using Postman

1. Create collection with:
   - Start session
   - Send message
   - Complete session
   - Poll status (with delay)
   - Get results

2. Use Postman's "Collection Runner" to automate

### Option 3: Using Python Script

See `server/scripts/test_auto_evaluation.py` (create this)

---

## 📊 Monitoring During Test

### Server Logs

Watch for:
```
INFO: Auto-evaluating session {session_id}
INFO: Running heuristic checks for session {session_id}
INFO: Running LLM evaluation for session {session_id}
INFO: Checking safety gates for session {session_id}
INFO: Calculating overall score for session {session_id}
INFO: Generating feedback for session {session_id}
INFO: Auto-evaluation completed for session {session_id}, score report: {report_id}
```

### Database Check

```python
# Check session status
db.sessions.find_one({"_id": ObjectId(session_id)})

# Check score report
db.score_reports.find_one({"_id": ObjectId(score_report_id)})
```

---

## ✅ Success Criteria

### Auto-Evaluation Trigger
- ✅ Evaluation starts automatically when session completes
- ✅ No manual intervention required
- ✅ Runs in background (non-blocking)

### Status Tracking
- ✅ Status updates correctly: `pending` → `evaluating` → `completed`
- ✅ Status polling endpoint returns correct status
- ✅ `score_report_id` set when completed

### Results
- ✅ Score report created successfully
- ✅ All evaluation components run (heuristic, LLM, safety gates)
- ✅ Feedback generated correctly
- ✅ Results can be retrieved

### Error Handling
- ✅ Errors handled gracefully
- ✅ Status becomes `failed` on error
- ✅ Errors logged for debugging
- ✅ Manual evaluation still works as fallback

---

## 🐛 Troubleshooting

### Issue: Evaluation not starting

**Check**:
- ✅ Feature flag enabled?
- ✅ Server logs show "Auto-evaluating session"?
- ✅ Session status is `completed`?

**Fix**:
- Check server logs for errors
- Verify `complete_session()` is called
- Check database for session status

---

### Issue: Status stuck at "evaluating"

**Check**:
- ✅ Evaluation still running? (check logs)
- ✅ LLM API working? (check quota/errors)
- ✅ Database connection OK?

**Fix**:
- Wait longer (evaluation can take 30-60 seconds)
- Check server logs for errors
- Verify LLM API key and quota

---

### Issue: Status becomes "failed"

**Check**:
- ✅ Server logs for error details
- ✅ LLM API errors?
- ✅ Database errors?

**Fix**:
- Review error logs
- Check LLM API quota
- Retry evaluation manually

---

## 📝 Test Checklist

- [ ] Session completion triggers evaluation
- [ ] Status starts as `pending`
- [ ] Status changes to `evaluating` within 2 seconds
- [ ] Status changes to `completed` after evaluation
- [ ] `score_report_id` is set when completed
- [ ] Score report can be retrieved
- [ ] Status polling endpoint works
- [ ] Error handling works (status becomes `failed`)
- [ ] Manual evaluation still works
- [ ] Server logs show correct flow

---

## 🚀 Next Steps After Testing

1. **If All Tests Pass**: ✅ Ready for production!
2. **If Issues Found**: Fix and re-test
3. **Performance**: Check evaluation time (should be < 60 seconds)

---

**Ready to test!** Use the test cases above to verify everything works. 🧪

