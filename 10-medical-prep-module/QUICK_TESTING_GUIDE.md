# Quick Testing Guide - Auto-Evaluation & Case Generation

**Quick reference for testing the auto-evaluation feature**

---

## 🧪 Testing Auto-Evaluation

### Quick Test (Using Script)

```bash
# 1. Generate a test case
cd server
python -m scripts.generate_test_cases --count 1 --specialty Surgery

# 2. Note the case ID from output

# 3. Test auto-evaluation
python -m scripts.test_auto_evaluation \
  --case-id <case_id_from_step_1> \
  --user-id <your_user_id> \
  --num-messages 3
```

### Manual Test (Using API)

```bash
# Set variables
CASE_ID="your_case_id"
TOKEN="your_auth_token"

# 1. Start session
SESSION_ID=$(curl -X POST "http://localhost:8001/api/v1/medical-prep/sessions/start" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d "{\"case_id\": \"${CASE_ID}\"}" | jq -r '.session.id')

# 2. Send messages
curl -X POST "http://localhost:8001/api/v1/medical-prep/dialogue/sessions/${SESSION_ID}/message" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"message": "I would like to see the physical exam"}'

# 3. Complete session
curl -X POST "http://localhost:8001/api/v1/medical-prep/sessions/${SESSION_ID}/complete" \
  -H "Authorization: Bearer ${TOKEN}"

# 4. Poll status (repeat every 2 seconds)
curl -X GET "http://localhost:8001/api/v1/medical-prep/sessions/${SESSION_ID}/evaluation/status" \
  -H "Authorization: Bearer ${TOKEN}"

# 5. Get results (when status is "completed")
curl -X GET "http://localhost:8001/api/v1/medical-prep/evaluation/sessions/${SESSION_ID}/results" \
  -H "Authorization: Bearer ${TOKEN}"
```

---

## 🎲 Generating Test Cases

### Generate Random Cases

```bash
cd server

# Generate 5 random cases
python -m scripts.generate_test_cases --count 5

# Generate cases for specific specialty
python -m scripts.generate_test_cases --count 3 --specialty Surgery

# Generate cases with specific difficulty
python -m scripts.generate_test_cases --count 3 --difficulty Advanced

# Generate cases with both specialty and difficulty
python -m scripts.generate_test_cases --count 5 --specialty Emergency_Medicine --difficulty Intermediate
```

### Available Options

- **Specialties**: `Surgery`, `Emergency_Medicine`, `Plastic_Surgery`, `Dermatology`, `Orthopedics`, `General_Medicine`
- **Difficulties**: `Beginner`, `Intermediate`, `Advanced`, `Expert`
- **Count**: Any number (default: 5)

---

## 📋 What Gets Generated

Each generated case includes:

✅ **Complete Schema**:
- Title and vignette
- Patient background (age, sex, comorbidities, allergies, meds)
- All 7 phases (Case Intro → Debrief)
- Phase disclosures (HPI, PE, Labs, Imaging, OR Findings)
- Evaluation rubric with domain weights
- Golden responses (pearls and pitfalls)

✅ **Realistic Medical Data**:
- Appropriate vital signs
- Realistic lab values
- Medical imaging findings
- Phase-appropriate information

---

## 🔍 Verify Generated Cases

```bash
# Check database
mongosh your_database

# List generated cases
db.cases.find({created_by: "system"}).pretty()

# Get specific case
db.cases.findOne({_id: ObjectId("case_id")})
```

---

## ✅ Expected Test Results

### Auto-Evaluation Test

**Expected Flow**:
1. ✅ Session starts
2. ✅ Messages sent successfully
3. ✅ Session completes
4. ✅ Evaluation status: `pending` → `evaluating` → `completed`
5. ✅ Score report created
6. ✅ Results retrievable

**Timing**:
- Status change to `evaluating`: 1-2 seconds
- Evaluation completion: 10-60 seconds
- Total time: ~15-60 seconds

---

## 🐛 Troubleshooting

### Case Generation Fails

**Check**:
- Database connection
- MongoDB running
- User permissions

### Auto-Evaluation Not Starting

**Check**:
- Server logs for "Auto-evaluating session"
- Session status is `completed`
- Feature flag enabled

### Evaluation Stuck

**Check**:
- LLM API quota
- Server logs for errors
- Database connection

---

## 📚 Full Documentation

- **Testing Guide**: `TESTING_AUTO_EVALUATION_GUIDE.md`
- **Case Generator**: `server/app/utils/medical_prep/case_generator.py`
- **Scripts**: `server/scripts/generate_test_cases.py`, `server/scripts/test_auto_evaluation.py`

---

**Ready to test!** 🚀

