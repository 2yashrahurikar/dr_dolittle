# Quick Start: Testing LangGraph Implementation

## ✅ Yes, Old Implementation Still Exists!

**Status**: 
- ✅ Old `DialogueService` - Still there, still working
- ✅ Old `EvaluationService` - Still there, still working
- ✅ Currently active (feature flag is OFF)

---

## 🚀 Quick Test (3 Steps)

### Step 1: Enable Feature Flag

**Create/Edit**: `server/.env`

```bash
USE_LANGGRAPH_WORKFLOWS=true
```

**OR edit**: `server/app/core/config.py`

```python
USE_LANGGRAPH_WORKFLOWS: bool = True  # Change False to True
```

---

### Step 2: Restart Server

```bash
cd server
# Stop server (Ctrl+C)
# Start again
uvicorn app.main:app --reload --port 8001
```

---

### Step 3: Test!

**Test Dialogue**:
```bash
POST /api/v1/medical-prep/dialogue/sessions/{session_id}/message
{
  "message": "I'd like to see the physical exam"
}
```

**Test Evaluation**:
```bash
POST /api/v1/medical-prep/evaluation/sessions/{session_id}/evaluate
```

---

## 📋 What Changes?

### Minimal Changes Required:

**Only 1 change**: Enable feature flag (see Step 1)

**No other changes needed**:
- ❌ No code changes
- ❌ No API changes  
- ❌ No database changes
- ❌ No client changes

---

## 🔄 How It Works

### Current (Flag OFF):
```
API → Adapter → Old Service → Response
```

### After Enabling (Flag ON):
```
API → Adapter → LangGraph Workflow → Agents → Response
```

---

## 🐛 If Issues Occur

**Quick Rollback**:
```bash
# In server/.env
USE_LANGGRAPH_WORKFLOWS=false
# Restart server
```

**System immediately uses old services** ✅

---

## 📊 What to Check

**In Logs** (when flag is ON):
```
INFO: LangGraph dialogue workflow initialized
INFO: LangGraph evaluation workflow initialized
```

**In Responses**:
- Should work the same as before
- May have minor wording differences (LLM variation)
- Functionality should be identical

---

## ✅ Summary

1. **Old code**: Still exists, still works ✅
2. **Enable flag**: Set `USE_LANGGRAPH_WORKFLOWS=true`
3. **Restart**: Server
4. **Test**: Use API as normal
5. **Rollback**: Set flag to `false` if needed

**That's it!** 🎉

