# Fix Gemini API Quota Issue

## Problem
You're getting quota errors with `gemini-2.0-flash-exp` because it has very strict free tier limits.

## Solution

### Step 1: Update `.env` File

Edit `server/.env` and add:

```bash
USE_LANGGRAPH_WORKFLOWS=true

# Switch to stable model with better free tier quotas
GEMINI_MODEL=gemini-1.5-flash-latest
LLM_MODEL=gemini-1.5-flash-latest
LLM_VALIDATION_MODEL=gemini-1.5-flash-latest
```

### Step 2: Restart Server

```bash
cd server
# Stop server (Ctrl+C)
# Start again
uvicorn app.main:app --reload --port 8001
```

### Step 3: Test

Try sending a message again. It should work now!

---

## What Changed

- **Default model** in `config.py`: Changed from `gemini-2.0-flash-exp` to `gemini-1.5-flash-latest`
- **Better error handling**: Improved retry logic and error messages
- **Model recommendation**: System will suggest switching if using experimental model

---

## Model Comparison

| Model | Free Tier | Status |
|-------|-----------|--------|
| `gemini-2.0-flash-exp` | 0 requests/min | ❌ Experimental, strict quotas |
| `gemini-1.5-flash-latest` | 15 requests/min | ✅ Stable, recommended |
| `gemini-1.5-pro-latest` | 2 requests/min | ⚠️ Slower but higher quality |

---

## If Still Having Issues

1. **Check API Key**: Make sure `GEMINI_API_KEY` is set correctly in `.env`
2. **Wait**: If you hit quota, wait ~60 seconds and try again
3. **Upgrade Plan**: Consider upgrading your Gemini API plan for higher quotas

---

**Status**: ✅ Config updated, restart server to apply changes

