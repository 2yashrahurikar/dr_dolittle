# Gemini API Quota Issue - Fix Guide

**Problem**: `gemini-2.0-flash-exp` has very strict free tier quotas and you've hit the limit.

**Solution**: Switch to a more stable model with better free tier quotas.

---

## Quick Fix

### Option 1: Switch Model in `.env` (Recommended)

Add to `server/.env`:

```bash
# Use more stable model with better free tier quotas
GEMINI_MODEL=gemini-1.5-flash-latest
LLM_MODEL=gemini-1.5-flash-latest
LLM_VALIDATION_MODEL=gemini-1.5-flash-latest
```

**Why**: `gemini-1.5-flash-latest` has much better free tier quotas than the experimental `gemini-2.0-flash-exp`.

---

### Option 2: Update Config File

Edit `server/app/core/config.py`:

```python
GEMINI_MODEL: str = "gemini-1.5-flash-latest"  # Changed from gemini-2.0-flash-exp
LLM_MODEL: str = "gemini-1.5-flash-latest"  # Changed from gemini-2.0-flash-exp
LLM_VALIDATION_MODEL: str = "gemini-1.5-flash-latest"  # Changed from gemini-2.0-flash-exp
```

---

## Model Comparison

| Model | Free Tier Quota | Status | Recommendation |
|-------|----------------|--------|----------------|
| `gemini-2.0-flash-exp` | Very strict (0 requests/min) | Experimental | ❌ Not for production |
| `gemini-1.5-flash-latest` | 15 requests/min | Stable | ✅ **Recommended** |
| `gemini-1.5-pro-latest` | 2 requests/min | Stable | ⚠️ Slower, higher quality |

**Recommendation**: Use `gemini-1.5-flash-latest` for better quotas.

---

## After Changing Model

1. **Restart Server**:
   ```bash
   # Stop server (Ctrl+C)
   # Start again
   uvicorn app.main:app --reload --port 8001
   ```

2. **Test**: Try sending a message again

---

## Additional Improvements (Optional)

I can also add:
- Better retry logic with exponential backoff
- Automatic retry delay extraction from error
- Fallback to different model if quota exceeded

Let me know if you want these improvements!

