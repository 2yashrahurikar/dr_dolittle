# Gemini API Setup & Configuration

## ✅ Completed: Gemini Integration

### Changes Made

1. **✅ Added Gemini Support**
   - Created `GeminiService` for LLM and embeddings
   - Updated `EmbeddingService` to support Gemini
   - Updated `LLMService` to support Gemini
   - Added provider selection (Gemini/OpenAI)

2. **✅ Configuration Updated**
   - Added `GEMINI_API_KEY` to config
   - Added `GEMINI_MODEL` (default: "gemini-pro")
   - Added `GEMINI_EMBEDDING_MODEL` (default: "models/embedding-001")
   - Added `LLM_PROVIDER` selection (default: "gemini")

3. **✅ Dependencies Added**
   - Added `google-generativeai>=0.3.0` to `pyproject.toml`

4. **✅ Document Upload Endpoint**
   - Created `/api/v1/rag/documents/upload` endpoint
   - Supports PDF, markdown, and text files
   - Processes and stores documents with embeddings

---

## 🔧 Configuration

### Environment Variables

Add to `server/.env`:

```bash
# Gemini Configuration
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_MODEL=gemini-pro
GEMINI_EMBEDDING_MODEL=models/embedding-001

# LLM Provider Selection
LLM_PROVIDER=gemini  # Options: gemini, openai

# Qdrant (if using Podman, update URL if needed)
QDRANT_URL=http://localhost:6333
```

### Qdrant Configuration

If Qdrant is running on Podman:
- Default Podman port mapping is typically `localhost:6333`
- If you've mapped to a different port, update `QDRANT_URL` in config
- Verify Qdrant is accessible: `curl http://localhost:6333/health`

---

## 📋 API Endpoints

### Document Upload

```bash
POST /api/v1/rag/documents/upload
Content-Type: multipart/form-data

# Form data:
file: <file>
```

**Response:**
```json
{
  "success": true,
  "filename": "document.pdf",
  "file_type": "pdf",
  "chunks_count": 25,
  "point_ids": ["...", "..."]
}
```

### Delete Document

```bash
DELETE /api/v1/rag/documents/{filename}
```

**Response:**
```json
{
  "success": true,
  "filename": "document.pdf",
  "deleted_chunks": 25
}
```

---

## 🧪 Testing

### 1. Upload a Document

```bash
curl -X POST http://localhost:8001/api/v1/rag/documents/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@medical_document.pdf"
```

### 2. Test Chat with RAG

1. Navigate to `/chat`
2. Ask a question related to uploaded documents
3. The system will:
   - Use Gemini to generate embeddings
   - Retrieve relevant context from Qdrant
   - Use Gemini to generate response with context
   - Include source citations

### 3. Verify Gemini Connection

The system will log:
- `Gemini service initialized` on startup (if API key is set)
- `Generated response using gemini` in chat logs

---

## 🔄 Provider Switching

To switch between providers, update `LLM_PROVIDER` in config:

```bash
# Use Gemini (default)
LLM_PROVIDER=gemini

# Use OpenAI
LLM_PROVIDER=openai
```

---

## 📁 Files Created/Modified

### New Files
- `server/app/rag/gemini_service.py` - Gemini API service
- `server/app/api/routes/rag.py` - Document upload endpoints

### Modified Files
- `server/app/rag/embedding_service.py` - Added Gemini support
- `server/app/chat/services/llm_service.py` - Added Gemini support
- `server/app/core/config.py` - Added Gemini configuration
- `server/app/main.py` - Added RAG routes
- `server/pyproject.toml` - Added google-generativeai dependency

---

## 🎯 Current Status

**✅ Gemini Integration Complete!**

- ✅ Gemini LLM support
- ✅ Gemini embeddings support
- ✅ Provider selection (Gemini/OpenAI)
- ✅ Document upload endpoint
- ✅ RAG integration with Gemini

**Next:** Test with your Gemini API key!

---

## 💡 Notes

1. **Qdrant on Podman**: Default URL should work if mapped to `localhost:6333`. Update if using different port.

2. **Gemini API Key**: Get your key from [Google AI Studio](https://makersuite.google.com/app/apikey)

3. **Model Selection**: 
   - LLM: `gemini-pro` or `gemini-pro-vision`
   - Embeddings: `models/embedding-001`

4. **Rate Limits**: Be aware of Gemini API rate limits for production use.

---

**Ready to test with Gemini! 🚀**

