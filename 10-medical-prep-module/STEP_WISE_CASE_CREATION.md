# Step-wise Case Creation Feature

**Status**: ✅ Complete  
**Feature**: Multi-step case creation with LLM generation and editing

---

## 📋 Overview

This feature implements a step-wise workflow for creating oral board cases:

1. **Step 1: Enter Scenario** - User enters a scenario description
2. **Step 2: Generate** - LLM generates all case details (phases, disclosures, rubric, golden responses)
3. **Step 3: Edit** - User reviews and edits the generated properties
4. **Step 4: Submit** - User submits to create the case

---

## 🎯 Features

### Step 1: Scenario Input
- Textarea for scenario description (10-500 characters)
- Optional specialty selection (auto-detect if not provided)
- Difficulty level selection
- Real-time character count
- Validation before proceeding

### Step 2: LLM Generation
- Calls `/generate-preview` API endpoint
- Shows loading spinner with progress message
- Generates complete case structure:
  - All 7 phases with disclosures
  - Patient background
  - Evaluation rubric
  - Golden responses (pearls and pitfalls)
- **Does NOT save to database** (preview only)

### Step 3: Edit Generated Case
- Full CaseBuilder form with all generated data prefilled
- All fields are editable
- User can modify:
  - Title, vignette, tags
  - Patient background
  - All phase details
  - Rubric weights
  - Golden responses
- "Back to Scenario" button to regenerate

### Step 4: Submit
- Creates case via regular create endpoint
- Shows success message
- Auto-closes dialog
- Refreshes cases list

---

## 🔧 Implementation

### Backend

**New API Endpoint**: `POST /api/v1/medical-prep/cases/generate-preview`
- Generates case using LLM
- **Does NOT save to database**
- Returns generated case for preview/editing
- Available to educators and admins

**Existing Endpoint**: `POST /api/v1/medical-prep/cases/generate`
- Still available for direct generation (saves immediately)
- Used by admin generate case page

### Frontend

**Component**: `CreateCaseDialog`
- Multi-step dialog component
- Step indicator showing progress
- Handles all workflow steps
- Integrated into admin cases page

**API Client**: `generateCasePreview()`
- New function in `cases.ts`
- Calls preview endpoint
- Returns Case object (not saved)

---

## 📊 Workflow

```
┌─────────────────┐
│  Step 1:        │
│  Enter Scenario │
│  + Specialty    │
│  + Difficulty   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Step 2:        │
│  Generate       │
│  (LLM API Call) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Step 3:        │
│  Edit Generated │
│  Case Details   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Step 4:        │
│  Submit         │
│  (Create Case)  │
└─────────────────┘
```

---

## 🎨 UI/UX Features

### Step Indicator
- Visual progress indicator at top
- Shows current step
- Completed steps marked with checkmark
- 4 steps: Scenario → Generate → Edit → Submit

### Loading States
- Step 2: "Generating case details..." with spinner
- Step 4: "Creating your case..." with spinner
- Disabled buttons during loading

### Error Handling
- Error messages displayed at each step
- Can go back to previous step on error
- Clear error messages from API

### Success Handling
- Success message shown
- Auto-closes after 1.5 seconds
- Refreshes cases list automatically

---

## 🔌 API Details

### Generate Preview Endpoint

```
POST /api/v1/medical-prep/cases/generate-preview
```

**Request**:
```json
{
  "scenario": "45-year-old male with infected knee wound",
  "specialty": "Surgery",  // Optional
  "difficulty": "Intermediate"  // Optional
}
```

**Response**:
```json
{
  "id": "preview-uuid",
  "title": "Generated Case Title",
  "vignette_one_liner": "...",
  "phases": [...],
  "rubric": {...},
  "golden_responses": {...},
  "is_published": false,
  "metadata": {"is_preview": true}
}
```

**Note**: The returned case has a temporary UUID and is NOT saved to the database.

---

## 📁 Files Modified/Created

### Backend
- `server/app/api/routes/medical_prep/cases.py` - Added `/generate-preview` endpoint
- `server/app/services/medical_prep/llm_case_generator_service.py` - Used for generation

### Frontend
- `client/components/medical-prep/CreateCaseDialog.tsx` - Complete rewrite with step-wise workflow
- `client/lib/api/endpoints.ts` - Added `GENERATE_CASE_PREVIEW` endpoint
- `client/lib/api/medical-prep/cases.ts` - Added `generateCasePreview()` function
- `client/app/admin/cases/page.tsx` - Uses new dialog component

---

## ✅ Benefits

1. **Better UX**: Step-wise process is more intuitive
2. **AI-Powered**: LLM generates complete case structure
3. **Editable**: User can review and modify before saving
4. **No Wasted Cases**: Preview doesn't create incomplete cases
5. **Flexible**: Can regenerate if not satisfied

---

## 🧪 Testing

### Test Workflow

1. **Open Dialog**:
   - Navigate to `/admin/cases`
   - Click "Create Case" button
   - Dialog opens with Step 1

2. **Enter Scenario**:
   - Enter: "45-year-old male with infected knee wound"
   - Select specialty: "Surgery" (optional)
   - Select difficulty: "Intermediate"
   - Click "Generate Case"

3. **Wait for Generation**:
   - See loading spinner
   - Wait 10-30 seconds
   - Case details appear prefilled

4. **Edit Case**:
   - Review generated details
   - Edit any fields as needed
   - Modify phases, rubric, etc.

5. **Submit**:
   - Click "Create Case" button in form
   - See success message
   - Dialog closes
   - Case appears in list

### Edge Cases

- **Empty scenario**: Validation prevents proceeding
- **Generation fails**: Error shown, can retry
- **Edit and go back**: Can regenerate with new scenario
- **Submit fails**: Error shown, can retry

---

## 🚀 Usage

1. Click "Create Case" in admin cases page
2. Enter scenario and click "Generate Case"
3. Review and edit generated case
4. Click "Create Case" to submit
5. Case is created and appears in list

---

**Feature Complete!** ✅ Users can now create cases using a step-wise workflow with AI generation.

