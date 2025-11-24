# Setup and Testing Guide

## Quick Setup

### 1. Install Missing Package

Since your Python is externally managed, use `uv` with a virtual environment:

```bash
cd server

# Create virtual environment with uv
uv venv

# Activate it
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
uv pip install -r requirements.txt

# Or install just the missing packages
uv pip install langchain langchain-core langchain-google-genai
```

### 2. Verify Installation

```bash
python -c "from langchain_google_genai import ChatGoogleGenerativeAI; print('✅ Import successful')"
```

### 3. Set Up Environment Variables

Create `.env` file in `server/` directory:

```env
# MongoDB
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=medical_prep

# Gemini API (REQUIRED for LLM features)
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.0-flash-exp
LLM_MODEL=gemini-2.0-flash-exp
LLM_PROVIDER=google

# JWT
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
```

### 4. Seed Test Data

```bash
# Make sure MongoDB is running
# Then run:
python -m scripts.seed_oral_boards_cases
```

This creates 3 test cases:
- Infected Knee Wound with Exposed Hardware
- Reduction Mammaplasty with Post-Op Hematoma
- Infant Unilateral Complete Cleft Lip

### 5. Start Backend

```bash
uvicorn app.main:app --reload --port 8000
```

### 6. Start Frontend (in another terminal)

```bash
cd ../client
npm run dev
```

---

## What You Can Test

See `10-medical-prep-module/engineering/TESTING_GUIDE.md` for complete testing scenarios.

**Quick Test Checklist:**
- [ ] Browse cases at `/medical-prep/cases`
- [ ] View case details
- [ ] Start a session
- [ ] Send messages in dialogue
- [ ] Request information (HPI, PE, Labs, etc.)
- [ ] Transition between phases
- [ ] Complete a case
- [ ] View evaluation results
- [ ] Create a new case (as educator/admin)
- [ ] Edit an existing case

---

## Troubleshooting

### Import Error: `langchain_google_genai`

**Solution:**
```bash
cd server
uv venv
source .venv/bin/activate
uv pip install langchain-google-genai
```

### MongoDB Connection Error

**Solution:**
- Make sure MongoDB is running: `mongod` or `brew services start mongodb-community`
- Check `MONGODB_URL` in `.env`

### Gemini API Error

**Solution:**
- Get API key from: https://makersuite.google.com/app/apikey
- Add to `.env` as `GEMINI_API_KEY`
- Without this, LLM features won't work

---

## Next Steps

1. **Install package** (see above)
2. **Seed test data** (see above)
3. **Start servers** (see above)
4. **Test the system** (see TESTING_GUIDE.md)

