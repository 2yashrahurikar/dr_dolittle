# Admin Case Generation Feature

**Status**: ✅ Complete  
**Feature**: LLM-based case generation from scenario for admins

---

## 📋 Overview

This feature allows admins to generate complete medical cases from a simple scenario description. The LLM generates all phases, disclosures, rubric, and golden responses automatically.

---

## 🎯 Features

### Backend

1. **LLM Case Generator Service** (`server/app/services/medical_prep/llm_case_generator_service.py`)
   - Generates complete cases from scenario using LLM
   - Infers specialty if not provided
   - Creates all 7 phases with appropriate disclosures
   - Generates rubric and golden responses

2. **Admin API Endpoint** (`POST /api/v1/medical-prep/cases/generate`)
   - Admin-only endpoint
   - Takes scenario, optional specialty, and difficulty
   - Returns list of all cases (including newly generated one)
   - Validates admin permissions

3. **Case Service Enhancement**
   - Added `create_case_from_model()` method
   - Supports creating cases from Case model instances

### Frontend

1. **Admin Form** (`client/app/admin/generate-case/page.tsx`)
   - Scenario input (textarea, 10-500 characters)
   - Specialty selection (optional, auto-detect)
   - Difficulty selection (Beginner, Intermediate, Advanced, Expert)
   - Real-time validation
   - Success/error messages
   - Loading states

2. **Case List Display**
   - Shows all cases after generation
   - Displays case details (title, specialty, difficulty, tags)
   - Published/draft status
   - View button for each case

3. **Admin Dashboard Integration**
   - Added "Generate Case" card to admin dashboard
   - Quick access to case generation

---

## 🔧 API Details

### Endpoint

```
POST /api/v1/medical-prep/cases/generate
```

### Request Body

```json
{
  "scenario": "45-year-old male with infected knee wound and exposed hardware 2 weeks post-ORIF",
  "specialty": "Surgery",  // Optional
  "difficulty": "Intermediate"  // Optional, defaults to Intermediate
}
```

### Response

Returns `CaseListResponse` with all cases:

```json
{
  "cases": [
    {
      "id": "...",
      "title": "Generated Case Title",
      "vignette_one_liner": "...",
      "specialty": "Surgery",
      "difficulty": "Intermediate",
      "phases": [...],
      "rubric": {...},
      "golden_responses": {...},
      "is_published": true,
      ...
    },
    ...
  ],
  "total": 10,
  "limit": 100,
  "skip": 0,
  "has_more": false
}
```

### Authentication

- Requires admin role
- Uses JWT token authentication

---

## 📁 Files Created/Modified

### Backend

1. **New Files**:
   - `server/app/services/medical_prep/llm_case_generator_service.py` - LLM case generator
   - `server/scripts/generate_test_cases.py` - CLI script for generating random cases
   - `server/scripts/test_auto_evaluation.py` - Testing script

2. **Modified Files**:
   - `server/app/api/routes/medical_prep/cases.py` - Added `/generate` endpoint
   - `server/app/services/medical_prep/case_service.py` - Added `create_case_from_model()`
   - `server/app/schemas/medical_prep/case_schemas.py` - Added `CaseGenerationRequest` schema

### Frontend

1. **New Files**:
   - `client/app/admin/generate-case/page.tsx` - Admin case generation form

2. **Modified Files**:
   - `client/lib/api/endpoints.ts` - Added `GENERATE_CASE` endpoint
   - `client/lib/api/medical-prep/cases.ts` - Added `generateCaseFromScenario()` function
   - `client/app/admin/dashboard/page.tsx` - Added "Generate Case" card

---

## 🚀 Usage

### Admin UI

1. Navigate to Admin Dashboard
2. Click "Generate Case" card
3. Fill in scenario description
4. (Optional) Select specialty
5. Select difficulty level
6. Click "Generate Case"
7. View generated case in the list below

### API Usage

```bash
curl -X POST "http://localhost:8001/api/v1/medical-prep/cases/generate" \
  -H "Authorization: Bearer <admin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "scenario": "45-year-old male with infected knee wound",
    "specialty": "Surgery",
    "difficulty": "Intermediate"
  }'
```

---

## 🧪 Testing

### Manual Testing

1. **Admin Access**:
   - Login as admin
   - Navigate to `/admin/generate-case`
   - Verify form is accessible

2. **Case Generation**:
   - Enter scenario: "45-year-old male with infected knee wound"
   - Select specialty: "Surgery"
   - Select difficulty: "Intermediate"
   - Click "Generate Case"
   - Verify success message
   - Verify case appears in list

3. **Validation**:
   - Try submitting with empty scenario (should fail)
   - Try submitting with < 10 characters (should fail)
   - Try submitting with > 500 characters (should fail)

4. **Error Handling**:
   - Test with invalid API response
   - Test with network error
   - Verify error messages display correctly

### API Testing

```bash
# Test with valid request
POST /api/v1/medical-prep/cases/generate
{
  "scenario": "Test scenario",
  "specialty": "Surgery",
  "difficulty": "Intermediate"
}

# Test without admin role (should return 403)
# Test with invalid scenario (should return 400)
```

---

## 🔍 What Gets Generated

The LLM generates:

1. **Case Metadata**:
   - Title
   - Vignette one-liner
   - Tags
   - Specialty (inferred if not provided)
   - Difficulty

2. **Patient Background**:
   - Age, sex
   - Comorbidities
   - Allergies
   - Medications
   - Tetanus status

3. **All 7 Phases**:
   - Case Intro
   - Workup (with HPI, PE, Labs, Imaging)
   - Op Plan
   - Intraop (with OR Findings)
   - Complication
   - Post-op
   - Debrief

4. **Evaluation Rubric**:
   - Domain weights (sum to 100)
   - Hard safety gates

5. **Golden Responses**:
   - Pearls (key learning points)
   - Pitfalls (common mistakes)

---

## ⚠️ Important Notes

1. **LLM Dependency**: This feature requires LLM API access (Gemini)
2. **Generation Time**: Case generation can take 10-30 seconds
3. **Quality**: Generated cases should be reviewed before publishing
4. **Cost**: Each generation uses LLM tokens (costs apply)
5. **Admin Only**: Only users with admin role can generate cases

---

## 🐛 Troubleshooting

### Issue: Case generation fails

**Check**:
- LLM API key configured?
- LLM API quota available?
- Server logs for errors

**Fix**:
- Verify `.env` has `GEMINI_API_KEY`
- Check LLM API quota
- Review server logs

### Issue: Generated case is incomplete

**Check**:
- LLM response parsing
- Server logs for warnings

**Fix**:
- Review `llm_case_generator_service.py` fallback logic
- Check LLM response format

### Issue: 403 Forbidden error

**Check**:
- User role is admin?
- JWT token valid?

**Fix**:
- Verify user role in database
- Check authentication token

---

## 📚 Related Documentation

- `TESTING_AUTO_EVALUATION_GUIDE.md` - Testing guide
- `QUICK_TESTING_GUIDE.md` - Quick reference
- `LANGGRAPH_MIGRATION_PLAN.md` - Architecture details

---

**Feature Complete!** ✅ Admins can now generate cases from scenarios using AI.

