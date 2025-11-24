# Gemini API Setup Guide

## ✅ Configuration Updates

The Gemini service has been updated to use the **latest models** from Google's official documentation:
https://ai.google.dev/gemini-api/docs/models

### Latest Models Supported

The service now automatically tries these models in order of preference:

1. **`gemini-1.5-flash-latest`** (default) - Latest stable flash model (fast & cost-effective)
2. **`gemini-1.5-pro-latest`** - Latest stable pro model (more capable)
3. **`gemini-2.0-flash-exp`** - Latest experimental flash model
4. **`gemini-1.5-flash`** - Specific version fallback
5. **`gemini-1.5-pro`** - Specific version fallback
6. **`gemini-1.0-pro-latest`** - Older but stable
7. **`gemini-1.0-pro`** - Legacy model

## 🔑 API Key Configuration

### ⚠️ Security Issue Fixed

**Before**: API key was hardcoded in `config.py` (security risk!)
**After**: API key is loaded from environment variable (`.env` file)

### Setting Up Your API Key

1. **Get your Gemini API Key**:
   - Visit https://makersuite.google.com/app/apikey
   - Or visit https://ai.google.dev/
   - Create a new API key

2. **Create `.env` file** in the `server/` directory:
   ```bash
   cd server
   cp .env.example .env  # If .env.example exists
   # Or create .env manually
   ```

3. **Add your API key to `.env`**:
   ```env
   GEMINI_API_KEY=your-actual-api-key-here
   ```

4. **Verify it's loaded**:
   - The config file will automatically load from `.env`
   - The service checks for the API key on startup
   - If missing, you'll see a warning in logs

### Environment Variable Priority

The `pydantic_settings.BaseSettings` class loads environment variables in this order:
1. Environment variables (highest priority)
2. `.env` file in the server directory
3. Default values in `config.py` (lowest priority)

## 📝 Current Configuration

**File**: `server/app/core/config.py`

```python
# Gemini Configuration
GEMINI_API_KEY: str = ""  # Load from environment variable GEMINI_API_KEY
GEMINI_MODEL: str = "gemini-1.5-flash-latest"  # Latest stable model
GEMINI_EMBEDDING_MODEL: str = "models/embedding-001"
```

**Important**: 
- The `GEMINI_API_KEY` default is empty string - **you must set it in `.env`**
- Never commit your actual API key to git
- Make sure `.env` is in `.gitignore`

## 🧪 Testing

After setting up your API key:

1. **Restart the server**:
   ```bash
   cd server
   uvicorn app.main:app --reload --port 8001
   ```

2. **Check logs** - you should see:
   ```
   Gemini service initialized
   ```

3. **Test in chat**:
   - Navigate to `/chat` in your frontend
   - Send a message
   - Check server logs for: `"Successfully used Gemini model: [model_name]"`

## 📚 Reference

- **Latest Models**: https://ai.google.dev/gemini-api/docs/models
- **API Key Setup**: https://ai.google.dev/gemini-api/docs/api-key
- **API Documentation**: https://ai.google.dev/gemini-api/docs

## 🔧 Troubleshooting

### Error: "Gemini API key not configured"
- **Solution**: Make sure `GEMINI_API_KEY` is set in your `.env` file
- **Check**: Restart the server after adding the key

### Error: "404 models/gemini-xxx is not found"
- **Solution**: The service will automatically try different models
- **Check**: Server logs will show which models were tried
- **Note**: Some models may not be available for all API keys

### Error: "Could not use any Gemini model"
- **Possible causes**:
  1. API key doesn't have access to Gemini models
  2. API key is invalid
  3. Rate limits exceeded
- **Solution**: 
  - Verify your API key at https://makersuite.google.com/app/apikey
  - Check API quota/limits in Google Cloud Console
  - Try switching to OpenAI: set `LLM_PROVIDER=openai` in config

