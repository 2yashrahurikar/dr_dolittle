# Oral Boards Simulation - Testing Guide

**Version:** 1.0  
**Date:** January 2025  
**Status:** Ready for Testing

---

## 🎯 What You Can Test Now

All core functionality is implemented and ready for testing:

### ✅ Available Features

1. **Case Management**
   - Browse cases (filter by specialty, difficulty, tags)
   - View case details
   - Create new cases (educators/admins)
   - Edit existing cases
   - Publish/unpublish cases

2. **Session Management**
   - Start a session for a case
   - Track turn count (warning at 15, hard stop at 18)
   - View session timer
   - Complete sessions

3. **Dialogue System**
   - Send messages to examiner
   - Receive LLM-generated examiner responses
   - View dialogue history
   - Real-time conversation flow

4. **Information Disclosure**
   - Request specific information (HPI, PE, Labs, Imaging, etc.)
   - Use quick request buttons
   - View disclosed information panel
   - Track what information has been revealed

5. **Phase Transitions**
   - Click "Next Phase" button
   - Use phase-specific transition buttons
   - View phase progress indicator
   - Track phase transitions

6. **Evaluation System**
   - Complete a case session
   - View evaluation results
   - See overall score and domain breakdown
   - Review safety gate results
   - Read detailed feedback

7. **Case Creation (Educators/Admins)**
   - Create new cases through UI
   - Configure all phases
   - Set rubric weights and safety gates
   - Add golden responses (pearls and pitfalls)
   - Edit existing cases

---

## 🚀 Getting Started

### 1. Install Dependencies

```bash
# Install missing package
cd server
uv pip install langchain-google-genai --system

# Or if using virtual environment
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -r requirements.txt
```

### 2. Set Up Environment Variables

Make sure you have a `.env` file in the `server/` directory with:

```env
# MongoDB
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=medical_prep

# Gemini API
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.0-flash-exp
LLM_MODEL=gemini-2.0-flash-exp
LLM_PROVIDER=google

# JWT
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
```

### 3. Start Backend Server

```bash
cd server
uvicorn app.main:app --reload --port 8000
```

### 4. Start Frontend (in another terminal)

```bash
cd client
npm install  # If not already done
npm run dev
```

### 5. Seed Test Data

```bash
cd server
python -m scripts.seed_oral_boards_cases
```

This will create 3 test cases:
1. **Infected Knee Wound with Exposed Hardware** (Advanced, Surgery)
2. **Reduction Mammaplasty with Post-Op Hematoma** (Intermediate, Plastic Surgery)
3. **Infant Unilateral Complete Cleft Lip** (Intermediate, Plastic Surgery)

---

## 🧪 Testing Scenarios

### Scenario 1: Complete Case Flow (Candidate)

**Objective:** Test the complete candidate journey from case selection to results.

**Steps:**
1. **Login/Register** as a regular user
2. **Browse Cases**
   - Go to `/medical-prep/cases`
   - Filter by specialty (e.g., "Surgery")
   - Select "Infected Knee Wound with Exposed Hardware"
3. **View Case Details**
   - Review case information
   - Check patient background
   - See phases
4. **Start Session**
   - Click "Start Case"
   - Verify session starts
   - Check turn counter shows 0/18
5. **Case Intro Phase**
   - Send initial message: "I'd like to assess this patient"
   - Request HPI: Click "Request HPI" or type "Can I get the history?"
   - Request ROS: Click "Request ROS" or type "What's the review of systems?"
   - Verify examiner responds appropriately
6. **Workup Phase**
   - Request transition: Click "Next Phase" or type "Let's move to workup"
   - Request PE: "Can I see the physical exam?"
   - Request Labs: "What labs do we have?"
   - Request Imaging: "Any imaging available?"
   - Request Cultures: "What do the cultures show?"
7. **Op Plan Phase**
   - Transition to Op Plan
   - Discuss operative plan with examiner
   - Examiner should ask about specific details
8. **Intraop Phase**
   - Transition to Intraop
   - Request OR findings: "What do we find in the OR?"
   - Discuss surgical findings
9. **Complication Phase** (if applicable)
   - Transition to Complication
   - Discuss complication management
10. **Post-op Phase**
    - Transition to Post-op
    - Discuss post-operative protocol
11. **Debrief Phase**
    - Transition to Debrief
    - Complete the case
12. **View Results**
    - Should redirect to results page
    - Verify overall score is displayed
    - Check domain breakdown
    - Review safety gates
    - Read feedback (strengths, gaps, action items)

**Expected Results:**
- All phases transition smoothly
- Information disclosure works correctly
- Turn counter increments properly
- Warning appears at turn 15
- Hard stop at turn 18
- Evaluation completes successfully
- Results page shows all data

---

### Scenario 2: Case Creation (Educator)

**Objective:** Test the case creation workflow for educators.

**Steps:**
1. **Login** as an educator or admin
2. **Navigate to Cases**
   - Go to `/medical-prep/cases`
   - Click "Create Case" button
3. **Fill Basic Information**
   - Title: "Test Case"
   - Vignette: "Test case for validation"
   - Specialty: "Surgery"
   - Difficulty: "Intermediate"
   - Add tags: "test", "validation"
4. **Configure Patient Background**
   - Age: 40
   - Sex: M
   - Tetanus status: "up_to_date"
   - Add comorbidities, allergies, meds
5. **Add Required Phases**
   - Click to add each required phase:
     - Case Intro
     - Workup
     - Op Plan
     - Intraop
     - Post-op
     - Debrief
   - Configure each phase:
     - Add examiner prompts
     - Select allowed disclosures
     - Set phase rules
6. **Configure Rubric**
   - Set domain weights (must sum to 100%)
   - Add safety gates
7. **Add Golden Responses**
   - Add pearls (key learning points)
   - Add pitfalls (common mistakes)
8. **Save Case**
   - Click "Create Case"
   - Verify case is created
   - Check case appears in list
9. **Edit Case**
   - Go to case detail page
   - Click "Edit Case"
   - Make changes
   - Save and verify updates
10. **Publish Case**
    - Go to case detail page
    - Publish the case (if button available)
    - Verify case is now visible to all users

**Expected Results:**
- Case creation form validates correctly
- All required phases must be added
- Rubric weights must sum to 100%
- Case saves successfully
- Case appears in browse list
- Edit functionality works
- Publish/unpublish works

---

### Scenario 3: Information Disclosure

**Objective:** Test information request functionality.

**Steps:**
1. **Start a session** for any case
2. **Request Information via Buttons**
   - Click "Request HPI" button
   - Click "Request PE" button
   - Click "Request Labs" button
   - Verify information appears in Information Panel
3. **Request Information via Natural Language**
   - Type: "Can I get the history of present illness?"
   - Type: "What does the physical exam show?"
   - Type: "Show me the lab results"
   - Verify LLM parses intent correctly
   - Verify information is disclosed
4. **Test Phase Restrictions**
   - Try requesting information not allowed in current phase
   - Verify request is denied or information not available
5. **Check Information Panel**
   - Verify all disclosed information is displayed
   - Check information is organized by type

**Expected Results:**
- Quick request buttons work
- Natural language parsing works
- Phase-based restrictions enforced
- Information panel updates correctly
- Previously disclosed info persists

---

### Scenario 4: Phase Transitions

**Objective:** Test phase transition functionality.

**Steps:**
1. **Start a session**
2. **Use "Next Phase" Button**
   - Click "Next Phase" button
   - Verify phase transitions
   - Check phase indicator updates
3. **Use Phase-Specific Buttons**
   - Click phase-specific "Go" buttons
   - Verify transitions to correct phase
4. **Test Natural Language Transitions**
   - Type: "Let's move to workup"
   - Type: "I think we're ready for the operative plan"
   - Verify NLP detects transition intent
5. **Test Invalid Transitions**
   - Try skipping phases
   - Verify state machine prevents invalid transitions
6. **Check Phase History**
   - Verify phase transitions are tracked
   - Check phase history in session

**Expected Results:**
- Explicit buttons work
- NLP detection works
- Invalid transitions prevented
- Phase history tracked correctly
- Phase indicator updates

---

### Scenario 5: Turn Limits

**Objective:** Test turn limit enforcement.

**Steps:**
1. **Start a session**
2. **Send Messages**
   - Send multiple messages
   - Track turn count
3. **Check Warning at Turn 15**
   - Continue until turn 15
   - Verify warning message appears
   - Verify turn counter shows warning
4. **Test Hard Stop at Turn 18**
   - Continue until turn 18
   - Verify session completes automatically
   - Verify message indicates turn limit reached
5. **Verify Session Completion**
   - Check session status is "completed"
   - Verify evaluation is triggered

**Expected Results:**
- Turn counter increments correctly
- Warning appears at turn 15
- Hard stop at turn 18
- Session completes automatically
- Evaluation triggers

---

### Scenario 6: Evaluation System

**Objective:** Test evaluation and results display.

**Steps:**
1. **Complete a Case**
   - Go through all phases
   - Complete the case
2. **View Results Page**
   - Should redirect automatically
   - Or navigate to `/medical-prep/cases/{id}/results?sessionId={sessionId}`
3. **Check Overall Score**
   - Verify score is displayed (0-100)
   - Check score is calculated correctly
4. **Review Domain Breakdown**
   - Check each domain score
   - Verify progress bars display correctly
5. **Check Safety Gates**
   - Verify safety gate status
   - Check which gates passed/failed
6. **Read Feedback**
   - Review strengths
   - Review gaps
   - Review action items
   - Review critical errors
   - Review pearls and pitfalls

**Expected Results:**
- Results page loads correctly
- Overall score displayed
- Domain scores displayed
- Safety gates status shown
- Feedback is comprehensive
- All data is accurate

---

## 🐛 Known Issues & Limitations

### Current Limitations

1. **Heuristic Checks**
   - Heuristic checks are defined but not yet fully integrated into dialogue
   - Safety gates are checked during evaluation but not in real-time

2. **Complication Branches**
   - Complication branches are defined in model but not yet fully implemented
   - Complications are handled as a regular phase for now

3. **LLM Evaluation**
   - LLM evaluation response parsing may need refinement
   - Structured output parsing could be improved

4. **Error Handling**
   - Some error messages could be more user-friendly
   - Network error handling could be improved

### Known Issues

1. **Import Error**
   - If you see `ModuleNotFoundError: No module named 'langchain_google_genai'`:
     - Run: `uv pip install langchain-google-genai --system`
     - Or add to `pyproject.toml` and reinstall

2. **LLM API Key**
   - Make sure `GEMINI_API_KEY` is set in `.env`
   - Without it, LLM calls will fail

3. **MongoDB Connection**
   - Ensure MongoDB is running
   - Check `MONGODB_URL` in `.env`

---

## 📊 Test Data

### Seeded Cases

After running the seed script, you'll have 3 test cases:

1. **Infected Knee Wound with Exposed Hardware**
   - Specialty: Surgery
   - Difficulty: Advanced
   - Tags: trauma, infection, hardware, flap
   - All 7 phases configured
   - Safety gates: IV antibiotics, tetanus check, flap consideration

2. **Reduction Mammaplasty with Post-Op Hematoma**
   - Specialty: Plastic Surgery
   - Difficulty: Intermediate
   - Tags: breast, aesthetic, hematoma, emergency
   - All 6 phases (no Intraop phase)
   - Safety gates: hematoma recognition, NAC perfusion, evacuation

3. **Infant Unilateral Complete Cleft Lip**
   - Specialty: Plastic Surgery
   - Difficulty: Intermediate
   - Tags: pediatrics, cleft, craniofacial, feeding
   - All 7 phases configured
   - Safety gates: timing discussion, feeding address, NAM consideration

---

## 🔍 Debugging Tips

### Backend Issues

1. **Check Logs**
   ```bash
   tail -f server/logs/app.log
   tail -f server/logs/error.log
   ```

2. **Test API Directly**
   ```bash
   # List cases
   curl http://localhost:8000/api/v1/medical-prep/cases
   
   # Start session
   curl -X POST http://localhost:8000/api/v1/medical-prep/sessions/start \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"case_id": "CASE_ID"}'
   ```

3. **Check Database**
   ```bash
   # Connect to MongoDB
   mongosh
   use medical_prep
   db.cases.find().pretty()
   db.sessions.find().pretty()
   ```

### Frontend Issues

1. **Check Browser Console**
   - Open DevTools (F12)
   - Check Console for errors
   - Check Network tab for API calls

2. **Check API Responses**
   - Open Network tab
   - Inspect API responses
   - Verify data structure

3. **Clear Cache**
   - Hard refresh (Ctrl+Shift+R or Cmd+Shift+R)
   - Clear browser cache
   - Clear localStorage if needed

---

## ✅ Testing Checklist

### Core Functionality
- [ ] Browse cases with filters
- [ ] View case details
- [ ] Start a session
- [ ] Send messages in dialogue
- [ ] Request information (buttons and natural language)
- [ ] Transition between phases
- [ ] Complete a case
- [ ] View evaluation results
- [ ] Create a new case (educator)
- [ ] Edit an existing case (educator)
- [ ] Publish/unpublish case (educator)

### Edge Cases
- [ ] Turn limit warning (15 turns)
- [ ] Turn limit hard stop (18 turns)
- [ ] Invalid phase transitions
- [ ] Information requests in wrong phase
- [ ] Session completion
- [ ] Error handling (network errors, API errors)
- [ ] Empty states (no cases, no sessions)

### UI/UX
- [ ] Loading states display correctly
- [ ] Error messages are clear
- [ ] Forms validate correctly
- [ ] Buttons are enabled/disabled appropriately
- [ ] Navigation works correctly
- [ ] Responsive design (mobile, tablet, desktop)

---

## 📝 Reporting Issues

When reporting issues, please include:

1. **Steps to Reproduce**
   - Detailed steps to reproduce the issue

2. **Expected Behavior**
   - What should happen

3. **Actual Behavior**
   - What actually happens

4. **Environment**
   - Browser and version
   - OS
   - Backend logs (if applicable)
   - Frontend console errors (if applicable)

5. **Screenshots/Logs**
   - Screenshots of the issue
   - Relevant log entries
   - Network request/response details

---

## 🎉 Success Criteria

A successful test should demonstrate:

1. ✅ Users can complete full case simulations
2. ✅ Phase progression works correctly
3. ✅ Information disclosure functions properly
4. ✅ Evaluation produces results
5. ✅ Educators can create and manage cases
6. ✅ All UI components work as expected
7. ✅ Error handling is graceful
8. ✅ Performance is acceptable (<2.5s per LLM call)

---

**Happy Testing! 🚀**

