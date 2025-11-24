# Stakeholder Questions - Concise Version

**Version:** 1.0  
**Last Updated:** January 2025  
**Purpose**: Quick reference for stakeholder meetings  
**Target Audience**: Product Manager, Medical Advisor, Engineering Lead  

---

## Critical Questions (Must Answer Before Implementation)

### Q1: Product Model
**Question**: Oral Boards Simulation vs Traditional Test-Taking vs Hybrid?

**Options**: A) Oral Boards | B) Traditional | C) Hybrid

**Recommendation**: **A** (Oral Boards) - aligns with e2e-prd.md

**Impact**: If A: Complete redesign (80% code). If B: Continue current. If C: Most complex.

**Example**:
- **Oral Boards (A)**: Candidate types "I'd like to see the physical exam" → Examiner responds with PE data → Dialogue continues → Proceeds through phases (Case Intro → Workup → Op Plan → Intraop → Complication → Post-op → Debrief)
- **Traditional (B)**: User sees full scenario upfront → Fills form fields (Diagnosis: ___, Reasoning: ___, Treatment Plan: ___) → Submits → Gets graded

---

### Q2: Case vs Test Structure
**Question**: One Case = One Simulation, or Test contains multiple Cases?

**Options**: A) Case = One Simulation | B) Test contains Cases | C) Synonyms

**Recommendation**: **A** (Case = One Simulation)

**Impact**: If A: Replace Test/Scenario with Case/Phase. If B: Need both models.

**Example**:
- **Option A**: "Infected Knee Wound" is a Case → User starts it → Goes through all 7 phases → Completes it → Gets evaluated. One Case = One complete simulation.
- **Option B**: "Surgical Trauma Test" contains multiple Cases: "Infected Knee Wound", "Open Fracture", "Compartment Syndrome" → User takes the Test → Goes through each Case sequentially.

---

### Q3: Specialty Scope
**Question**: Surgical/ABPS, Dermatology, or Multi-specialty for POC?

**Options**: A) Surgical/ABPS | B) Dermatology | C) Multi-specialty

**Recommendation**: **A** (Surgical/ABPS) for POC, expand later

**Impact**: If A/B: Focused POC. If C: More complex, specialty-specific features.

**Example**:
- **Surgical/ABPS (A)**: Cases like "Infected knee wound with exposed hardware", "Breast reduction with hematoma", "Cleft lip repair" → Focus on surgical technique, operative planning, complications
- **Dermatology (B)**: Cases like "Psoriasis management", "Melanoma diagnosis", "Atopic dermatitis treatment" → Focus on diagnosis, treatment protocols, patient counseling
- **Multi-specialty (C)**: Support both surgical and dermatology from the start, plus others → More complex but broader appeal

---

### Q4: Turn Limit Enforcement
**Question**: Hard stop at 18 turns, or warning at 15 + hard stop at 18?

**Options**: A) Hard stop at 18 | B) Warning at 15, hard stop at 18 | C) Soft limit with penalty | D) Allow final response

**Recommendation**: **B** (Warning at 15, hard stop at 18)

**Impact**: If A: Strict but may frustrate. If B: User-friendly, still strict.

**Example**:
- **Turn 15**: Candidate has used 15 turns, has 3 remaining → System shows warning: "⚠️ You have 3 turns remaining"
- **Turn 18**: Candidate sends their 18th message → Case ends immediately → System evaluates
- **Turn 19**: Candidate tries to send another message → System blocks it: "Case completed. You've reached the 18-turn limit."

---

### Q5: Information Disclosure Parsing
**Question**: Keyword matching, LLM intent detection, or hybrid?

**Options**: A) Keyword only | B) LLM only | C) Hybrid (keyword + LLM fallback) | D) LLM with caching

**Recommendation**: **C** (Hybrid: keyword first, LLM fallback)

**Impact**: If A: Fast but less accurate. If B: Accurate but slower. If C: Balanced.

**Example**:
- Candidate types: "I'd like to see the physical exam findings" → System matches keyword "physical exam" → Recognizes as "PE" request → Shows PE data (<50ms)
- Candidate types: "What are the lab results?" → System matches keyword "lab" → Recognizes as "Labs" request → Shows lab data (<50ms)
- Candidate types: "Can you show me the imaging studies?" → System matches keyword "imaging" → Recognizes as "Imaging" request → Shows imaging data (<50ms)
- Candidate types: "I want to know about the cultures" → System matches keyword "culture" → Recognizes as "Cultures" request → Shows culture data (<50ms)
- If keyword matching fails → System uses LLM intent detection → More accurate but slower (500ms-2s)

---

### Q6: Phase Transition Detection
**Question**: Explicit buttons, NLP detection, or both?

**Options**: A) Buttons only | B) NLP only | C) Both (buttons + NLP) | D) NLP primary, buttons fallback

**Recommendation**: **C** (Explicit buttons + NLP detection)

**Impact**: If A: Clear but less natural. If B: Natural but may miss. If C: Best of both.

**Example**:
- **Explicit Button (A)**: Candidate clicks "Next Phase" or "Ready for Operative Plan" button → System transitions to Op Plan phase
- **NLP Detection (B)**: Candidate types "I'm ready to discuss the operative plan" → System detects intent and transitions to Op Plan phase
- **Hybrid (C)**: Candidate can either click button OR type natural language → System handles both → More flexible and user-friendly

---

### Q7: Heuristic Check Configuration
**Question**: Full regex editor, templates only, or templates + simple editor?

**Options**: A) Full regex | B) Templates only | C) Templates + editor | D) Natural language (AI generates)

**Recommendation**: **C** (Templates + simple editor)

**Impact**: If A: Flexible but technical. If B: Simple but limited. If C: Balanced.

**Example**:
- **Regex Pattern (A)**: `/\b(IV|intravenous)\b.*\b(antibiotic|vancomycin|piperacillin)\b/i` - Checks if candidate mentioned IV antibiotics (technical, may intimidate educators)
- **Template (B)**: Educator selects "Early Antibiotics Check" from dropdown → Pre-configured template → Simple but limited customization
- **Templates + Editor (C)**: Educator selects "Check for antibiotics" from dropdown → Specifies "within first 2 turns" → System generates regex → Advanced users can edit regex directly

---

### Q8: LLM Model Selection
**Question**: GPT-4 for both, GPT-4 examiner + GPT-3.5 judge, or Claude-3.5?

**Options**: A) GPT-4 both (~$0.50-1.00/case) | B) GPT-4 examiner + GPT-3.5 judge (~$0.30-0.50/case) | C) Claude-3.5 both (~$0.30-0.60/case) | D) Mixed

**Recommendation**: **A** (GPT-4 for both) for POC, optimize later

**Impact**: If A: Best quality, highest cost. If B: Good quality, moderate cost.

**Example**:
- **Examiner Role (GPT-4)**: Candidate says "I'd like to see the physical exam" → Examiner (GPT-4) generates: "The physical exam shows afebrile 37.6°C, HR 92, lateral erythema 4×6 cm, sinus tract, exposed screw head..."
- **Judge Role (GPT-4)**: After case completion, Judge (GPT-4) evaluates: "Candidate demonstrated excellent early antibiotic coverage (15/15), appropriate hardware strategy (23/25), good flap selection (14/15)... Overall: 85/100"
- **Cost**: With 18 turns + evaluation, GPT-4 costs ~$0.50-1.00 per case. 100 cases/month = $50-100/month.

**Budget Question**: What's the monthly budget for LLM calls?

---

### Q9: Real-time vs Batch Evaluation
**Question**: Evaluate only at end, or real-time hints during case?

**Options**: A) Batch only (after completion) | B) Real-time only | C) Both (hints + final)

**Recommendation**: **A** (Batch only) for POC, add real-time later

**Impact**: If A: Simpler, lower cost. If B: More educational but complex. If C: Best UX but most complex.

**Example**:
- **Batch Only (A)**: Candidate completes all 7 phases → Case ends → System evaluates (2-3 minutes) → Shows results with scores, feedback, safety gates
- **Real-time (B)**: Candidate mentions "IV antibiotics" in Workup phase → System immediately shows: "✅ Good: Early antibiotic coverage detected" → Candidate continues → Final evaluation at end
- **Both (C)**: Real-time hints during case ("✅ Good: Early antibiotics", "⚠️ Consider: Tetanus status") + Comprehensive evaluation at end

---

### Q10: Session Persistence
**Question**: Allow pause/resume, or time-boxed like real oral boards?

**Options**: A) No pause (time-boxed) | B) Pause/resume allowed | C) Pause with time penalty

**Recommendation**: **A** (No pause) for POC, add later if needed

**Impact**: If A: Realistic but less flexible. If B: Flexible but less realistic.

**Example**:
- **No Pause (A)**: Candidate starts case at 2:00 PM → Must complete all 7 phases in one sitting → Case ends at 2:30 PM → Cannot pause and resume later
- **Pause Allowed (B)**: Candidate starts case at 2:00 PM → Pauses at 2:15 PM (after Workup phase) → Resumes at 3:00 PM → Continues from Op Plan phase → Case ends at 3:20 PM
- **Pause with Penalty (C)**: Candidate pauses for 10 minutes → Time penalty applied (e.g., 2 minutes deducted from total time) → Resumes with less time remaining

---

## Important Questions (Should Answer Soon)

### Q11: Complication Branch Triggering
**Question**: Automatic after Post-op, action-based, or examiner-determined?

**Options**: A) Automatic | B) Action-based | C) Examiner-determined | D) Configurable

**Recommendation**: **A** (Automatic if case has complication)

**Example**:
- **Automatic (A)**: Case has complication branch → Candidate completes Post-op phase → System automatically transitions to Complication phase → Examiner: "POD3: flap margin duskiness. Now what?"
- **Action-based (B)**: Candidate misses critical step (e.g., doesn't mention antibiotics) → System triggers complication → Examiner: "The patient develops sepsis. What do you do?"
- **Examiner-determined (C)**: Examiner (AI) evaluates candidate performance → If candidate is struggling, examiner introduces complication → If candidate is doing well, examiner skips complication

---

### Q12: Scoring Display Timing
**Question**: Only at end, real-time hints, or both?

**Options**: A) Only at end | B) Real-time hints | C) Both

**Recommendation**: **A** (Only at end) for POC

**Example**:
- **Only at End (A)**: Candidate completes all 7 phases → Case ends → System evaluates (2-3 minutes) → Shows results page with scores, feedback, safety gates
- **Real-time Hints (B)**: Candidate mentions "IV antibiotics" in Workup phase → System immediately shows: "✅ Good: Early antibiotic coverage detected" → Candidate continues with confidence
- **Both (C)**: Real-time hints during case ("✅ Good: Early antibiotics", "⚠️ Consider: Tetanus status") + Comprehensive scores and feedback at end

---

### Q13: Conversation History Length
**Question**: Full conversation, sliding window, or summarized?

**Options**: A) Full conversation | B) Recent N turns | C) Summarized

**Recommendation**: **A** (Full conversation) with summarization if needed

**Example**:
- **Full Conversation (A)**: All 18 turns stored → Evaluation uses all 18 turns → May exceed 8K tokens if messages are long → Need to truncate or summarize
- **Sliding Window (B)**: Only last 10 turns stored → Evaluation uses recent context → May miss early important actions (e.g., early antibiotics in turn 2)
- **Summarized (C)**: All 18 turns stored → Summarized to key points → Evaluation uses summary → May lose nuance

---

### Q14: Examiner Personality
**Question**: Consistent neutral/skeptical, varies by case, or configurable?

**Options**: A) Consistent | B) Varies by case | C) Configurable

**Recommendation**: **A** (Consistent) for POC

**Example**:
- **Consistent Neutral/Skeptical (A)**: Examiner always says "Good. But why did you choose that approach?" or "What are the risks?" → Same personality across all cases
- **Varies by Case (B)**: Some cases have friendly examiner ("That's a good approach"), others have skeptical examiner ("Are you sure about that?") → Different personality per case
- **Configurable (C)**: Case creator can choose examiner personality → Some cases have supportive examiner, others have challenging examiner

---

### Q15: Golden Responses Visibility
**Question**: Show in feedback, never shown, or before case (learning mode)?

**Options**: A) In feedback | B) Never shown | C) Before case

**Recommendation**: **A** (In feedback after case)

**Example**:
- **Only in Feedback (A)**: Candidate completes case → Gets results → Feedback shows: "Pearls: 'Retain stable hardware with adequate debridement and targeted antibiotics'", "Pitfalls: 'Covering without complete debridement'"
- **Never Shown (B)**: Golden responses only used by LLM judge for evaluation → Candidates never see them → More challenging, but less educational
- **Shown Before Case (C)**: Candidate starts case → Sees "Learning Mode" → Shows pearls/pitfalls before starting → Less challenging, more educational

---

### Q16: LLM Cost Budget
**Question**: What's the monthly budget for LLM API calls?

**Options**: A) <$100/month | B) $100-500/month | C) $500-1000/month | D) >$1000/month

**Impact**: Affects model selection and optimization strategy

---

### Q17: Concurrent Users
**Question**: How many simultaneous sessions to support?

**Options**: A) <50 concurrent | B) 50-200 | C) 200-1000 | D) >1000

**Impact**: Affects infrastructure design

---

### Q18: Response Time SLA
**Question**: Target response time for examiner?

**Options**: A) <1s | B) 1-2.5s (per e2e-prd.md) | C) 2.5-5s | D) >5s

**Recommendation**: **B** (1-2.5s) per e2e-prd.md

---

### Q19: Storage Requirements
**Question**: Expected number of cases and sessions?

**Options**: A) <100 cases, <1000 sessions | B) 100-500 cases, 1K-10K sessions | C) 500-2000 cases, 10K-100K sessions | D) >2000 cases, >100K sessions

**Impact**: Affects database design

---

### Q20: Scaling Strategy
**Question**: Vertical, horizontal, or both?

**Options**: A) Vertical only | B) Horizontal | C) Both (start vertical, scale horizontal)

**Impact**: Affects infrastructure design

---

## Design Questions (Can Answer Later)

### Q21: UI/UX Style
**Question**: Slack-style, WhatsApp-style, Medical exam interface, or Custom?

**Options**: A) Slack-style | B) WhatsApp-style | C) Medical exam interface | D) Custom

**Recommendation**: **C** (Medical exam interface)

---

### Q22: Mobile Support
**Question**: Desktop only, mobile web, or both?

**Options**: A) Desktop only | B) Mobile web | C) Both

**Recommendation**: **C** (Both) for accessibility

---

### Q23: Accessibility
**Question**: Basic, WCAG 2.1 AA, or AAA?

**Options**: A) Basic | B) WCAG 2.1 AA | C) WCAG 2.1 AAA

**Recommendation**: **B** (WCAG 2.1 AA) for POC

---

### Q24: Internationalization
**Question**: English only, English + 1-2 languages, or full i18n?

**Options**: A) English only | B) English + 1-2 languages | C) Full i18n

**Recommendation**: **A** (English only) for POC

---

## Business Questions (Can Answer Later)

### Q25: Target Users
**Question**: Surgical residents, Dermatology residents, All medical professionals, or Multi-specialty?

**Options**: A) Surgical residents | B) Dermatology residents | C) All medical professionals | D) Multi-specialty

**Recommendation**: **A** (Surgical residents) for focused POC

---

### Q26: Pricing Model
**Question**: Free, Subscription, Per-case, or Institutional?

**Options**: A) Free (POC) | B) Subscription | C) Per-case | D) Institutional

**Recommendation**: **A** (Free) for POC

---

### Q27: Content Strategy
**Question**: Internal team, Medical educators, Community contributors, or AI-generated?

**Options**: A) Internal team | B) Medical educators | C) Community contributors | D) AI-generated

**Recommendation**: **B** (Medical educators) for POC quality

---

## Quick Decision Matrix

| Question | Priority | Recommendation | Impact if Different |
|----------|----------|----------------|---------------------|
| Q1: Product Model | 🔴 Critical | Oral Boards | Complete redesign needed |
| Q2: Case Structure | 🔴 Critical | Case = One Simulation | Replace Test/Scenario models |
| Q3: Specialty | 🔴 Critical | Surgical/ABPS | Affects case library |
| Q4: Turn Limit | 🔴 Critical | Warning at 15, stop at 18 | Affects UX |
| Q5: Info Parsing | 🔴 Critical | Hybrid (keyword + LLM) | Affects dialogue system |
| Q6: Phase Transition | 🔴 Critical | Buttons + NLP | Affects UX |
| Q7: Heuristic Config | 🔴 Critical | Templates + editor | Affects case creation |
| Q8: LLM Model | 🔴 Critical | GPT-4 both | Affects cost & quality |
| Q9: Evaluation | 🔴 Critical | Batch only | Affects architecture |
| Q10: Session | 🔴 Critical | No pause | Affects session management |
| Q11: Complications | ⚠️ Important | Automatic | Affects case design |
| Q12: Scoring Display | ⚠️ Important | Only at end | Affects UX |
| Q13: History Length | ⚠️ Important | Full conversation | Affects evaluation quality |
| Q14: Examiner | ⚠️ Important | Consistent | Affects prompt engineering |
| Q15: Golden Responses | ⚠️ Important | In feedback | Affects educational value |
| Q16: Cost Budget | ⚠️ Important | TBD | Affects optimization |
| Q17: Concurrent Users | ⚠️ Important | TBD | Affects architecture |
| Q18: Response Time | ⚠️ Important | 1-2.5s | Affects UX |
| Q19: Storage | ⚠️ Important | TBD | Affects scaling |
| Q20: Scaling | ⚠️ Important | TBD | Affects deployment |
| Q21: UI Style | 🟢 Later | Medical exam interface | Affects UI design |
| Q22: Mobile | 🟢 Later | Both | Affects UI design |
| Q23: Accessibility | 🟢 Later | WCAG 2.1 AA | Affects dev time |
| Q24: i18n | 🟢 Later | English only | Affects architecture |
| Q25: Target Users | 🟢 Later | Surgical residents | Affects marketing |
| Q26: Pricing | 🟢 Later | Free (POC) | Affects business model |
| Q27: Content | 🟢 Later | Medical educators | Affects content pipeline |

---

## Recommended Decision Timeline

### Week 1 (Before Implementation)
- [ ] Answer Q1-Q10 (Critical questions)
- [ ] Answer Q11-Q15 (Important questions)
- [ ] Answer Q16-Q20 (Technical questions)

### Week 2 (During Implementation)
- [ ] Answer Q21-Q24 (Design questions)
- [ ] Answer Q25-Q27 (Business questions)

---

## Next Steps

1. **Schedule Stakeholder Meeting**: Review all questions
2. **Prioritize Questions**: Focus on critical ones first
3. **Document Decisions**: Update architecture doc with decisions
4. **Proceed with Implementation**: Start Phase 1 after critical questions answered

---

**Document Status**: Concise Version - For Quick Reference  
**Full Version**: See `STAKEHOLDER_QUESTIONS.md` for detailed explanations and examples

