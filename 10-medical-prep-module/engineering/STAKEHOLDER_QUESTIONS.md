# Stakeholder Questions - Oral Boards Simulation Platform

**Version:** 1.0  
**Last Updated:** January 2025  
**Purpose**: Clarify critical unknowns before implementation  
**Target Audience**: Product Manager, Medical Advisor, Engineering Lead  

---

## Table of Contents

1. [Critical Questions (Must Answer)](#critical-questions-must-answer)
2. [Important Questions (Should Answer)](#important-questions-should-answer)
3. [Technical Questions](#technical-questions)
4. [Design Questions](#design-questions)
5. [Business Questions](#business-questions)

---

## Critical Questions (Must Answer)

### Q1: Product Model Confirmation

**Question**: Which product model are we building?

**Details**: 
This is the most fundamental decision that affects everything else. We have conflicting requirements:
- The e2e-prd.md document clearly describes an **oral boards simulation** where candidates have a dialogue with an AI examiner, work through cases phase-by-phase, and request information dynamically.
- The original PRD describes a **traditional test-taking** model where users fill out forms with diagnosis, reasoning, and treatment plans.
- We've already built some frontend components for the traditional model.

**Real Example**:
- **Oral Boards Model**: Candidate types "I'd like to see the physical exam findings" → Examiner responds with PE data → Candidate continues dialogue → Proceeds through phases (Case Intro → Workup → Op Plan → Intraop → Complication → Post-op → Debrief)
- **Traditional Model**: User sees full scenario upfront → Fills out form fields (Diagnosis: ___, Reasoning: ___, Treatment Plan: ___) → Submits → Gets graded

**Sub-questions**:
1. Should we simulate the oral boards examiner-candidate interaction format?
2. Or should users fill out structured forms with their responses?
3. Can we support both models, or must we choose one?

**Options**:
- **A**: Oral Boards Simulation (examiner-candidate dialogue, phase-based, single case per simulation)
- **B**: Traditional Test-Taking (form-based responses, multiple scenarios per test)
- **C**: Hybrid (support both models)

**Impact**: 
- **If A**: Complete redesign needed (80% of code), but aligns with e2e-prd.md requirements
- **If B**: Continue with current implementation, but doesn't match e2e-prd.md
- **If C**: Most complex, support both models, doubles development effort

**Recommendation**: **Option A** (Oral Boards) based on e2e-prd.md

**Decision Required**: ✅ **CRITICAL** - Must decide before implementation

---

### Q2: Case vs Test Structure

**Question**: What is the relationship between "Cases" and "Tests"?

**Details**:
We need to clarify the terminology and structure. The e2e-prd.md uses "Case" to mean one complete oral boards simulation (with all phases from Case Intro to Debrief). The original PRD uses "Test" to mean a collection of multiple "Scenarios". Our current database models use Test/Scenario structure. We need to decide if these are the same concept or different.

**Real Example**:
- **Option A (Case = One Simulation)**: "Infected Knee Wound" is a Case. User starts it, goes through all 7 phases, completes it, gets evaluated. One Case = One complete simulation.
- **Option B (Test contains Cases)**: "Surgical Trauma Test" contains multiple Cases: "Infected Knee Wound", "Open Fracture", "Compartment Syndrome". User takes the Test, goes through each Case sequentially.
- **Option C (Same thing)**: Case and Test are just different names for the same thing.

**Sub-questions**:
1. Are "Cases" and "Tests" the same thing, or different concepts?
2. Can one test contain multiple cases that a user completes sequentially?
3. Or is it: One Case = One Complete Simulation (user completes one case at a time)?
4. Should we maintain the Test concept for grouping/organization, or eliminate it?

**Options**:
- **A**: Case = One Complete Simulation (no "Test" concept)
- **B**: Test contains multiple Cases (user completes all cases in a test)
- **C**: Case and Test are synonyms (just different terminology)

**Impact**:
- **If A**: Replace Test/Scenario models with Case/Phase models, simpler structure
- **If B**: Need both Test and Case models, more complex but allows grouping
- **If C**: Just rename existing models, minimal changes

**Recommendation**: **Option A** (Case = One Complete Simulation)

**Decision Required**: ✅ **CRITICAL** - Affects data model design

---

### Q3: Specialty Scope

**Question**: What specialties are we targeting for the POC?

**Details**:
We have conflicting specialty requirements across documents. The e2e-prd.md focuses on surgical cases (ABPS oral boards format), while simmed-prd.md mentions dermatology. We need to decide which specialty to focus on for the POC, as this affects case creation, evaluation rubrics, and feature development.

**Real Example**:
- **Surgical/ABPS**: Cases like "Infected knee wound with exposed hardware", "Breast reduction with hematoma", "Cleft lip repair". Focus on surgical technique, operative planning, complications.
- **Dermatology**: Cases like "Psoriasis management", "Melanoma diagnosis", "Atopic dermatitis treatment". Focus on diagnosis, treatment protocols, patient counseling.
- **Multi-specialty**: Support both surgical and dermatology from the start, plus others. More complex but broader appeal.

**Sub-questions**:
1. Is this surgical boards only (ABPS oral boards format)?
2. Or dermatology (as mentioned in simmed-prd.md)?
3. Or should we support multiple specialties from the start?
4. What's the primary target audience for the POC?
5. Can we add more specialties later, or must we decide now?

**Options**:
- **A**: Single specialty (Surgical/ABPS) for POC
- **B**: Single specialty (Dermatology) for POC
- **C**: Multi-specialty from start (Surgery, Dermatology, Emergency Medicine, etc.)

**Impact**:
- **If A or B**: Simpler, focused POC, easier to validate, can expand later
- **If C**: More complex, need specialty-specific features, broader appeal but more development time

**Recommendation**: **Option A** (Surgical/ABPS) for POC, expand later

**Decision Required**: ✅ **CRITICAL** - Affects case library and features

---

### Q4: Turn Limit Enforcement

**Question**: How strictly should we enforce the 18-turn limit?

**Details**:
The e2e-prd.md specifies a maximum of 18 candidate turns per case. This is meant to simulate the time-boxed nature of real oral boards. However, we need to decide how strictly to enforce this limit and what happens when users approach or reach it. This affects user experience and session management.

**Real Example**:
- **Turn 15**: Candidate has used 15 turns, has 3 remaining. Should we show a warning?
- **Turn 18**: Candidate sends their 18th message. Should the case end immediately, or allow them to finish their thought?
- **Turn 19**: Candidate tries to send another message. Should we block it, allow it with a penalty, or allow it as a "final response"?

**Sub-questions**:
1. Should we show a warning when candidate reaches 15 turns (3 remaining)?
2. Should we hard stop at 18 turns (no exceptions)?
3. Or allow a grace period for completion (e.g., allow one final response)?
4. What happens if candidate tries to send a 19th message?
5. Should we allow candidates to continue with a score penalty, or strictly enforce the limit?

**Options**:
- **A**: Hard stop at 18 turns (no exceptions, case ends immediately)
- **B**: Warning at 15 turns, hard stop at 18 (user-friendly but still strict)
- **C**: Warning at 15, soft limit at 18 (can continue with score penalty)
- **D**: Warning at 15, hard stop at 18, but allow "final response" (one extra turn to finish)

**Impact**:
- **If A**: Strict, realistic, but may frustrate users who are cut off mid-thought
- **If B**: User-friendly with warning, still strict, balances realism and UX
- **If C**: Flexible but complex, may reduce realism, harder to evaluate consistently
- **If D**: Balanced approach, allows completion but maintains limit

**Recommendation**: **Option B** (Warning at 15, hard stop at 18)

**Decision Required**: ✅ **CRITICAL** - Affects UX and session management

---

### Q5: Information Disclosure Parsing

**Question**: How should we parse candidate requests for information?

**Details**:
Candidates will request information in natural language, like "What's the physical exam?" or "Can I see the labs?" We need to parse these requests and match them to the allowed disclosure types (HPI, PE, Labs, Imaging, Cultures, OR_Findings, etc.). This needs to be fast (for good UX) and accurate (so candidates get the information they need).

**Real Example**:
- Candidate types: "I'd like to see the physical exam findings"
- System needs to recognize this as a request for "PE" (Physical Examination)
- Candidate types: "What are the lab results?"
- System needs to recognize this as a request for "Labs"
- Candidate types: "Can you show me the imaging studies?"
- System needs to recognize this as a request for "Imaging"
- Candidate types: "I want to know about the cultures"
- System needs to recognize this as a request for "Cultures"

**Sub-questions**:
1. Should we use simple keyword matching (fast but may miss variations)?
2. Or use LLM-based intent detection (accurate but slower and more expensive)?
3. Or combine both approaches (keyword first, LLM fallback)?
4. What's the acceptable accuracy rate (e.g., 95%+)?
5. What's the acceptable latency (e.g., <200ms)?
6. How do we handle ambiguous requests (e.g., "show me the results")?

**Options**:
- **A**: Keyword matching only (fast, but less accurate, may miss natural variations)
- **B**: LLM intent detection only (accurate, but slower, more expensive per request)
- **C**: Hybrid (keyword first, LLM fallback if keyword doesn't match)
- **D**: Hybrid (LLM for all requests, with caching for common patterns)

**Impact**:
- **If A**: Fast (<50ms) but may miss 10-20% of requests, frustrating for users
- **If B**: Accurate (95%+) but slower (500ms-2s), more expensive ($0.01-0.02 per request)
- **If C**: Balanced (fast for common requests, accurate for edge cases), moderate cost
- **If D**: Most accurate but most expensive, may be overkill for POC

**Recommendation**: **Option C** (Hybrid: keyword first, LLM fallback)

**Decision Required**: ✅ **CRITICAL** - Affects dialogue system design

---

### Q6: Phase Transition Detection

**Question**: How should we detect phase transitions?

**Details**:
Cases progress through phases: Case Intro → Workup → Op Plan → Intraop → Complication → Post-op → Debrief. We need to detect when a candidate is ready to move to the next phase. The e2e-prd.md mentions transitions triggered by signals like "candidate_requests_op_plan". We need to decide how to detect these signals - through explicit UI controls, natural language processing, or both.

**Real Example**:
- **Explicit Button**: Candidate clicks "Next Phase" or "Ready for Operative Plan" button → System transitions to Op Plan phase
- **NLP Detection**: Candidate types "I'm ready to discuss the operative plan" → System detects intent and transitions to Op Plan phase
- **Hybrid**: Candidate can either click button OR type natural language → System handles both

**Sub-questions**:
1. Should we provide explicit buttons (e.g., "Next Phase", "Ready for Workup")?
2. Or detect natural language signals (e.g., "I'm ready for the operative plan")?
3. Or support both methods (buttons + NLP)?
4. What if candidate doesn't explicitly request transition - should examiner prompt them?
5. Should we allow candidates to go back to previous phases, or only forward progression?
6. What happens if candidate tries to skip phases?

**Options**:
- **A**: Explicit buttons only (clear UX but less natural, feels like a form)
- **B**: NLP detection only (natural conversation flow but may miss signals)
- **C**: Hybrid (explicit buttons + NLP detection, candidate can use either)
- **D**: Hybrid (NLP primary, explicit buttons as fallback if NLP doesn't detect)

**Impact**:
- **If A**: Clear UX, easy to implement, but less natural, may feel like a form
- **If B**: Natural conversation flow, but may miss transitions, candidates may get stuck
- **If C**: Best of both worlds, natural flow with clear fallback, more complex to implement
- **If D**: Natural with fallback, but may confuse users about when to use buttons

**Recommendation**: **Option C** (Explicit buttons + NLP detection)

**Decision Required**: ✅ **CRITICAL** - Affects UX design

---

### Q7: Heuristic Check Configuration

**Question**: How should educators configure heuristic checks?

**Details**:
Heuristic checks are fast, deterministic pattern-matching rules that validate candidate responses (e.g., "Did candidate mention IV antibiotics within first 2 turns?"). The e2e-prd.md shows these use regex patterns like `/\b(IV|intravenous)\b.*\b(antibiotic|vancomycin|piperacillin)\b/i`. However, medical educators creating cases may not be technical enough to write regex. We need to balance flexibility (allowing custom checks) with usability (making it easy for non-technical users).

**Real Example**:
- **Regex Pattern**: `/\b(IV|intravenous)\b.*\b(antibiotic|vancomycin|piperacillin|cefepime|zosyn)\b/i` - Checks if candidate mentioned IV antibiotics
- **Template**: "Early Antibiotics Check" - Pre-configured template that educators can select and customize
- **Simple Editor**: Educators select "Check for antibiotics" from dropdown, specify "within first 2 turns", system generates regex
- **Natural Language**: Educator types "Check if candidate mentions IV antibiotics in first 2 turns" → AI generates regex pattern

**Sub-questions**:
1. Is regex/pattern matching too technical for medical educators?
2. Should we provide pre-built templates for common checks (e.g., "Early Antibiotics", "Tetanus Update")?
3. Or create a simple visual editor where educators can select check types and configure parameters?
4. Should we allow advanced users to write custom regex, or hide that complexity?
5. What's the typical technical proficiency of our target educators?
6. Can we use AI to generate regex patterns from natural language descriptions?

**Options**:
- **A**: Full regex editor (flexible, allows any pattern, but technical, may intimidate educators)
- **B**: Template library only (simple, educators just select templates, but limited customization)
- **C**: Templates + simple editor (educators can use templates or create simple checks via UI, advanced users can write regex)
- **D**: Natural language description (educators describe checks in plain English, AI generates regex patterns)

**Impact**:
- **If A**: Most flexible but may be too technical, educators may avoid creating cases
- **If B**: Easiest for educators but limited customization, may not cover all use cases
- **If C**: Balanced approach, accessible to most educators, flexible for advanced users
- **If D**: Most user-friendly but complex to implement, requires AI integration, may have accuracy issues

**Recommendation**: **Option C** (Templates + simple editor)

**Decision Required**: ✅ **CRITICAL** - Affects case creation UX

---

### Q8: LLM Model Selection

**Question**: Which LLM models should we use?

**Details**:
We need to select LLM models for two roles: (1) **Examiner** - generates examiner prompts and responses during the dialogue, and (2) **Judge** - evaluates candidate performance after case completion. The e2e-prd.md mentions "gpt-X (primary)" for examiner and "clin-eval (LLM judge)" for evaluation. Cost is a major concern as GPT-4 is expensive, but we need high quality for medical evaluation. We also need consistency - the same response should get the same score.

**Real Example**:
- **Examiner Role**: Candidate says "I'd like to see the physical exam" → Examiner (GPT-4) generates: "The physical exam shows afebrile 37.6°C, HR 92, lateral erythema 4×6 cm, sinus tract, exposed screw head..."
- **Judge Role**: After case completion, Judge (GPT-4) evaluates: "Candidate demonstrated excellent early antibiotic coverage (15/15), appropriate hardware strategy (23/25), good flap selection (14/15)... Overall: 85/100"
- **Cost per Case**: With 18 turns + evaluation, GPT-4 costs ~$0.50-1.00 per case. If we do 100 cases/month = $50-100/month.

**Sub-questions**:
1. Should we use GPT-4 or Claude-3.5 for the examiner role (dialogue generation)?
2. Should we use GPT-4 or GPT-3.5 for the judge role (evaluation)?
3. What's the acceptable cost per case (e.g., <$0.50, <$1.00)?
4. What's the monthly budget for LLM API calls?
5. Do we need fallback models if primary model is unavailable?
6. Should we use different models for different purposes (e.g., GPT-4 for judge, GPT-3.5 for examiner)?

**Options**:
- **A**: GPT-4 for both examiner and judge (best quality, highest cost ~$0.50-1.00 per case)
- **B**: GPT-4 for examiner, GPT-3.5 for judge (balanced quality, moderate cost ~$0.30-0.50 per case)
- **C**: Claude-3.5 for both (good quality, moderate cost ~$0.30-0.60 per case)
- **D**: GPT-4 for examiner, Claude-3.5 for judge (mixed, ~$0.40-0.70 per case)

**Cost Estimates** (per case, ~18 turns + evaluation):
- GPT-4: ~$0.50-1.00 per case
- GPT-3.5: ~$0.10-0.20 per case
- Claude-3.5: ~$0.30-0.60 per case

**Impact**:
- **If A**: Best quality, most consistent evaluation, but highest cost ($50-100/month for 100 cases)
- **If B**: Good quality, acceptable evaluation, moderate cost ($30-50/month for 100 cases)
- **If C**: Good quality, may have consistency issues, moderate cost ($30-60/month for 100 cases)
- **If D**: Mixed quality, may have consistency issues, moderate cost ($40-70/month for 100 cases)

**Recommendation**: **Option A** (GPT-4 for both) for POC, optimize later

**Decision Required**: ✅ **CRITICAL** - Affects cost and quality

**Budget Question**: What's the monthly budget for LLM calls?

---

### Q9: Real-time vs Batch Evaluation

**Question**: When should evaluation happen?

**Details**:
We need to decide when candidate responses are evaluated. The e2e-prd.md shows evaluation happens after case completion (batch evaluation). However, we could provide real-time feedback during the case (e.g., "Good, you mentioned antibiotics early" or "Consider asking about tetanus status"). This could be more educational but adds complexity and cost.

**Real Example**:
- **Batch Only**: Candidate completes all 7 phases → Case ends → System evaluates (2-3 minutes) → Shows results with scores, feedback, safety gates
- **Real-time**: Candidate mentions "IV antibiotics" in Workup phase → System immediately shows: "✅ Good: Early antibiotic coverage detected" → Candidate continues → Final evaluation at end
- **Both**: Real-time hints during case ("✅ Good: Early antibiotics", "⚠️ Consider: Tetanus status") + Comprehensive evaluation at end

**Sub-questions**:
1. Should we provide real-time feedback during the case (e.g., "Good, you mentioned antibiotics")?
2. Or only evaluate after case completion (batch evaluation)?
3. Or provide both (real-time hints + final comprehensive evaluation)?
4. If real-time, should it be just hints or full scoring?
5. How does real-time feedback affect candidate behavior (does it help or distract)?

**Options**:
- **A**: Batch only (after case completion, comprehensive evaluation)
- **B**: Real-time only (evaluate each turn, provide immediate feedback)
- **C**: Both (real-time hints during case + final comprehensive evaluation at end)

**Impact**:
- **If A**: Simpler architecture, lower cost (one evaluation per case), aligns with e2e-prd.md, but no learning during case
- **If B**: More educational, candidates learn as they go, but complex (evaluate every turn), expensive (18+ evaluations per case), may distract from case flow
- **If C**: Best UX (learning during case + comprehensive feedback at end), but most complex and expensive

**Recommendation**: **Option A** (Batch only) for POC, add real-time later

**Decision Required**: ✅ **CRITICAL** - Affects architecture complexity

---

### Q10: Session Persistence

**Question**: Can candidates pause/resume cases?

**Details**:
Real oral boards are time-boxed - candidates cannot pause and resume. However, web-based simulations may need pause/resume functionality (e.g., if candidate gets interrupted, needs to take a call, or has technical issues). We need to decide if we want to maintain the realism of time-boxed exams or provide flexibility for web users.

**Real Example**:
- **No Pause**: Candidate starts case at 2:00 PM → Must complete all 7 phases in one sitting → Case ends at 2:30 PM → Cannot pause and resume later
- **Pause Allowed**: Candidate starts case at 2:00 PM → Pauses at 2:15 PM (after Workup phase) → Resumes at 3:00 PM → Continues from Op Plan phase → Case ends at 3:20 PM
- **Pause with Penalty**: Candidate pauses for 10 minutes → Time penalty applied (e.g., 2 minutes deducted from total time) → Resumes with less time remaining

**Sub-questions**:
1. Should cases be time-boxed like real oral boards (no pause/resume)?
2. Or allow candidates to pause and resume later (within time limits)?
3. If pause is allowed, what's the maximum pause duration (e.g., 24 hours)?
4. Should we apply a time penalty for pausing (e.g., deduct paused time from total)?
5. What happens if candidate doesn't resume within timeout period (e.g., session expires)?
6. Should we allow pause only between phases, or anytime during dialogue?

**Options**:
- **A**: No pause/resume (time-boxed like real oral boards, must complete in one sitting)
- **B**: Pause/resume allowed (candidates can pause anytime, resume later within time limits)
- **C**: Pause allowed but with time penalty (pause time deducted from total time, maintains time pressure)

**Impact**:
- **If A**: Realistic, maintains time pressure, simpler to implement, but less flexible, may frustrate users with interruptions
- **If B**: Flexible, user-friendly, accommodates interruptions, but less realistic, may reduce time pressure, more complex to implement
- **If C**: Balanced approach, maintains some time pressure while allowing flexibility, but complex to implement and explain

**Recommendation**: **Option A** (No pause) for POC, add later if needed

**Decision Required**: ✅ **CRITICAL** - Affects session management

---

## Important Questions (Should Answer)

### Q11: Complication Branch Triggering

**Question**: How are complication branches triggered?

**Details**:
Some cases have optional complication branches (e.g., "POD3: flap margin duskiness" in the knee wound case). We need to decide when and how these complications are triggered. The e2e-prd.md shows complications triggered by events like "postop_day3". We need to determine if complications should be automatic, conditional on candidate actions, or examiner-determined.

**Real Example**:
- **Automatic**: Case has complication branch → Candidate completes Post-op phase → System automatically transitions to Complication phase → Examiner: "POD3: flap margin duskiness. Now what?"
- **Action-based**: Candidate misses critical step (e.g., doesn't mention antibiotics) → System triggers complication → Examiner: "The patient develops sepsis. What do you do?"
- **Examiner-determined**: Examiner (AI) evaluates candidate performance → If candidate is struggling, examiner introduces complication → If candidate is doing well, examiner skips complication

**Sub-questions**:
1. Should complications be automatic after Post-op phase (if case has complication)?
2. Or triggered based on candidate actions (e.g., if they miss something critical)?
3. Or should the examiner (AI) decide when to introduce complications?
4. Do all cases have complications, or are they optional?
5. Should complications be configurable per case (some cases have them, some don't)?
6. Can candidates skip complications, or are they mandatory if present?

**Options**:
- **A**: Automatic after Post-op phase (if case has complication branch)
- **B**: Based on candidate actions (if they miss critical steps, trigger complication)
- **C**: Examiner decides (AI determines if complication is needed based on performance)
- **D**: Configurable per case (case creator decides trigger mechanism)

**Impact**:
- **If A**: Predictable, consistent, easier to implement, but less dynamic
- **If B**: More realistic, adaptive, but complex to implement, may frustrate candidates
- **If C**: Most realistic, adaptive, but complex, may be inconsistent
- **If D**: Most flexible, but complex to configure and implement

**Recommendation**: **Option A** (Automatic if case has complication)

**Decision Required**: ⚠️ **IMPORTANT** - Affects case design

---

### Q12: Scoring Display Timing

**Question**: When should scores be displayed?

**Details**:
We need to decide when candidates see their scores and feedback. The e2e-prd.md shows evaluation happens after case completion. However, we could show scores during the case (real-time feedback) or only at the end. This affects learning experience and candidate behavior.

**Real Example**:
- **Only at End**: Candidate completes all 7 phases → Case ends → System evaluates (2-3 minutes) → Shows results page with scores, feedback, safety gates
- **Real-time Hints**: Candidate mentions "IV antibiotics" in Workup phase → System immediately shows: "✅ Good: Early antibiotic coverage detected" → Candidate continues with confidence
- **Both**: Real-time hints during case ("✅ Good: Early antibiotics", "⚠️ Consider: Tetanus status") + Comprehensive scores and feedback at end

**Sub-questions**:
1. Should scores be displayed immediately after case completion?
2. Or should we show real-time hints during the case (without full scores)?
3. Or both (hints during case + full scores at end)?
4. If real-time, should it be just hints or actual scores?
5. How does real-time feedback affect candidate behavior (does it help or distract)?
6. Should candidates be able to see their progress during the case?

**Options**:
- **A**: Only at end (after case completion, comprehensive evaluation)
- **B**: Real-time hints (during case, immediate feedback on actions)
- **C**: Both (real-time hints during case + comprehensive scores at end)

**Impact**:
- **If A**: Aligns with e2e-prd.md, maintains realism, no distractions, but no learning during case
- **If B**: More educational, candidates learn as they go, but may distract from case flow, may reduce challenge
- **If C**: Best learning experience, but most complex, may reduce realism

**Recommendation**: **Option A** (Only at end) for POC

**Decision Required**: ⚠️ **IMPORTANT** - Affects UX

---

### Q13: Conversation History Length

**Question**: How much conversation history should we maintain?

**Details**:
LLMs have token limits (e.g., GPT-4 has 8K-32K context window). For evaluation, we need the full conversation history to assess candidate performance across all phases. However, with 18 turns and detailed examiner/candidate messages, we may exceed token limits. We need to decide how to handle this.

**Real Example**:
- **Full Conversation**: All 18 turns stored → Evaluation uses all 18 turns → May exceed 8K tokens if messages are long → Need to truncate or summarize
- **Sliding Window**: Only last 10 turns stored → Evaluation uses recent context → May miss early important actions (e.g., early antibiotics in turn 2)
- **Summarized**: All 18 turns stored → Summarized to key points → Evaluation uses summary → May lose nuance

**Sub-questions**:
1. Should we maintain full conversation history for evaluation?
2. Or only recent N turns (sliding window approach)?
3. Or summarize the conversation to fit token limits?
4. What's the token limit we need to work within (e.g., 8K, 32K)?
5. How do we handle cases that exceed token limits?
6. Should we use different strategies for examiner (needs recent context) vs judge (needs full context)?

**Options**:
- **A**: Full conversation (up to token limit, truncate if needed)
- **B**: Recent N turns (sliding window, e.g., last 10 turns)
- **C**: Summarized history (compress conversation to key points)

**Impact**:
- **If A**: Best evaluation quality, full context, but may exceed token limits, need truncation strategy
- **If B**: Fits token limits, but may miss early important actions, evaluation quality may suffer
- **If C**: Fits token limits, maintains key points, but may lose nuance, summarization adds complexity

**Recommendation**: **Option A** (Full conversation) with summarization if needed

**Decision Required**: ⚠️ **IMPORTANT** - Affects evaluation quality

---

### Q14: Examiner Personality

**Question**: Should examiner have consistent personality?

**Details**:
The e2e-prd.md specifies the examiner should be "neutral, skeptical, and push for rationale and specifics". We need to decide if this personality should be consistent across all cases, or if it can vary. Consistent personality helps with evaluation consistency, but may be less engaging.

**Real Example**:
- **Consistent Neutral/Skeptical**: Examiner always says "Good. But why did you choose that approach?" or "What are the risks?" → Same personality across all cases
- **Varies by Case**: Some cases have friendly examiner ("That's a good approach"), others have skeptical examiner ("Are you sure about that?") → Different personality per case
- **Configurable**: Case creator can choose examiner personality → Some cases have supportive examiner, others have challenging examiner

**Sub-questions**:
1. Should examiner be consistently neutral and skeptical (per e2e-prd.md)?
2. Or can examiner personality vary by case (e.g., friendly vs challenging)?
3. Should examiner personality be configurable per case?
4. How does personality consistency affect evaluation quality?
5. Does varying personality make cases more engaging or less realistic?
6. Should we allow different examiner styles (e.g., supportive, challenging, neutral)?

**Options**:
- **A**: Consistent neutral/skeptical (per e2e-prd.md, same personality across all cases)
- **B**: Varies by case (different personality per case, e.g., friendly vs challenging)
- **C**: Configurable per case (case creator chooses examiner personality)

**Impact**:
- **If A**: Consistent evaluation, aligns with e2e-prd.md, easier to implement, but may be less engaging
- **If B**: More engaging, varied experience, but may affect evaluation consistency, more complex
- **If C**: Most flexible, allows customization, but complex to implement, may affect evaluation consistency

**Recommendation**: **Option A** (Consistent) for POC

**Decision Required**: ⚠️ **IMPORTANT** - Affects prompt engineering

---

### Q15: Golden Responses Visibility

**Question**: Should golden responses (pearls/pitfalls) be shown to candidates?

**Details**:
Golden responses are reference answers used by the LLM judge for evaluation. They include "pearls" (what candidates should know) and "pitfalls" (common mistakes to avoid). We need to decide if these should be shown to candidates, and when. Showing them could be educational, but may reduce the challenge.

**Real Example**:
- **Only in Feedback**: Candidate completes case → Gets results → Feedback shows: "Pearls: 'Retain stable hardware with adequate debridement and targeted antibiotics'", "Pitfalls: 'Covering without complete debridement'"
- **Never Shown**: Golden responses only used by LLM judge for evaluation → Candidates never see them → More challenging, but less educational
- **Shown Before Case**: Candidate starts case → Sees "Learning Mode" → Shows pearls/pitfalls before starting → Less challenging, more educational

**Sub-questions**:
1. Should golden responses (pearls/pitfalls) be shown to candidates?
2. If yes, when should they be shown (before case, after case, or both)?
3. Or should they only be used for evaluation (never shown to candidates)?
4. Should we have a "learning mode" where candidates can see pearls/pitfalls before starting?
5. How does showing golden responses affect the challenge level?
6. Should we show them in feedback to help candidates learn?

**Options**:
- **A**: Only in feedback (after case completion, shown in results)
- **B**: Never shown (evaluation only, candidates never see them)
- **C**: Shown before case (learning mode, candidates see them before starting)

**Impact**:
- **If A**: Educational, helps candidates learn, maintains challenge during case, but may reduce surprise
- **If B**: Most challenging, maintains realism, but less educational, candidates may not learn from mistakes
- **If C**: Most educational, helps candidates prepare, but reduces challenge, may feel like cheating

**Recommendation**: **Option A** (In feedback after case)

**Decision Required**: ⚠️ **IMPORTANT** - Affects educational value

---

## Technical Questions

### Q16: LLM Cost Budget

**Question**: What's the monthly budget for LLM API calls?

**Details**:
LLM API calls are expensive. GPT-4 costs ~$0.50-1.00 per case (18 turns + evaluation). We need to determine the monthly budget to guide model selection and optimization strategy. This affects whether we can use GPT-4 for both examiner and judge, or need to optimize with cheaper models.

**Real Example**:
- **100 cases/month**: GPT-4 = $50-100/month, GPT-3.5 = $10-20/month, Claude-3.5 = $30-60/month
- **500 cases/month**: GPT-4 = $250-500/month, GPT-3.5 = $50-100/month, Claude-3.5 = $150-300/month
- **1000 cases/month**: GPT-4 = $500-1000/month, GPT-3.5 = $100-200/month, Claude-3.5 = $300-600/month

**Sub-questions**:
1. What's the expected monthly volume of cases (e.g., 100, 500, 1000)?
2. What's the acceptable monthly budget for LLM calls?
3. Should we optimize for cost (use cheaper models) or quality (use GPT-4)?
4. Can we use different models for different purposes (e.g., GPT-4 for examiner, GPT-3.5 for judge)?
5. Should we implement caching or other cost optimization strategies?
6. What's the cost per case we're targeting (e.g., <$0.50, <$1.00)?

**Options**:
- **A**: <$100/month (use GPT-3.5 for judge, optimize costs)
- **B**: $100-500/month (GPT-4 for both, moderate volume)
- **C**: $500-1000/month (GPT-4, high volume)
- **D**: >$1000/month (scale aggressively, no cost constraints)

**Impact**: 
- **If A**: Cost-effective, but may sacrifice evaluation quality
- **If B**: Balanced cost and quality, good for POC
- **If C**: High quality, but expensive, need high volume to justify
- **If D**: Best quality, but very expensive, need significant revenue

**Decision Required**: ⚠️ **IMPORTANT** - Affects cost optimization

---

### Q17: Concurrent Users

**Question**: How many simultaneous sessions do we need to support?

**Details**:
We need to determine how many concurrent case sessions we need to support. This affects infrastructure design, scaling strategy, and deployment architecture. Each session requires LLM calls, database connections, and memory.

**Real Example**:
- **POC (10-50 concurrent)**: Single backend instance can handle → Simple deployment → No scaling needed
- **Production (100-200 concurrent)**: Need horizontal scaling → Multiple backend instances → Load balancer required
- **High Volume (500-1000 concurrent)**: Need cluster/distributed architecture → Multiple instances + database replication → Complex deployment

**Sub-questions**:
1. How many concurrent sessions do we expect for POC (e.g., 10-50)?
2. How many concurrent sessions do we expect for production (e.g., 100-1000)?
3. What's the peak load we need to handle (e.g., during exam season)?
4. Should we design for POC scale or production scale from the start?
5. What's the acceptable response time degradation under load?
6. Do we need auto-scaling, or can we use fixed capacity?

**Options**:
- **A**: <50 concurrent (single instance, simple deployment)
- **B**: 50-200 concurrent (horizontal scaling, multiple instances)
- **C**: 200-1000 concurrent (cluster, distributed architecture)
- **D**: >1000 concurrent (distributed, auto-scaling, complex infrastructure)

**Impact**: 
- **If A**: Simplest deployment, lowest cost, but limited capacity
- **If B**: Moderate complexity, good for production, requires load balancing
- **If C**: Complex deployment, high capacity, requires distributed architecture
- **If D**: Most complex, highest capacity, requires sophisticated infrastructure

**Decision Required**: ⚠️ **IMPORTANT** - Affects architecture

---

### Q18: Response Time SLA

**Question**: What's acceptable latency for examiner responses?

**Details**:
The e2e-prd.md specifies "≤ 2.5 s/turn average" for examiner responses. However, LLM calls are slow (typically 1-3 seconds). We need to determine the acceptable latency target and optimization strategy. This affects user experience and system design.

**Real Example**:
- **<1s**: Very fast, requires aggressive caching, may sacrifice quality → Good UX but complex
- **1-2.5s**: Acceptable per e2e-prd.md, typical LLM response time → Good balance
- **2.5-5s**: Slower but acceptable, may frustrate some users → Acceptable but not ideal
- **>5s**: Too slow, poor UX, users may abandon → Unacceptable

**Sub-questions**:
1. What's the target response time (e.g., <1s, 1-2.5s, 2.5-5s)?
2. What's the acceptable maximum response time (e.g., 95th percentile)?
3. Should we use caching to improve response times?
4. Can we pre-generate common examiner responses?
5. Should we show loading indicators for long responses?
6. What's the acceptable degradation under load?

**Options**:
- **A**: <1s (very fast, requires aggressive caching and optimization)
- **B**: 1-2.5s (acceptable, per e2e-prd.md, typical LLM response time)
- **C**: 2.5-5s (slower but acceptable, may need optimization)
- **D**: >5s (too slow, unacceptable)

**Impact**: 
- **If A**: Best UX, but requires complex caching, may sacrifice quality
- **If B**: Good balance, aligns with e2e-prd.md, achievable with LLM
- **If C**: Acceptable but not ideal, may frustrate users
- **If D**: Poor UX, users may abandon, unacceptable

**Decision Required**: ⚠️ **IMPORTANT** - Affects UX

---

### Q19: Storage Requirements

**Question**: How many cases and sessions do we expect?

**Details**:
We need to estimate the number of cases and sessions to design the database schema and storage strategy. Each case contains phases, disclosures, rubric, etc. Each session contains dialogue history, turn logs, evaluation results, etc. This affects database design, indexing, and storage costs.

**Real Example**:
- **POC (Small)**: 10-50 cases, 100-500 sessions → ~1-5 GB storage → Simple database design
- **Production (Medium)**: 100-500 cases, 1,000-10,000 sessions → ~10-50 GB storage → Need indexing, optimization
- **Large Scale**: 500-2000 cases, 10,000-100,000 sessions → ~50-500 GB storage → Need partitioning, archiving
- **Very Large**: >2000 cases, >100,000 sessions → >500 GB storage → Need distributed database, archiving strategy

**Sub-questions**:
1. How many cases do we expect for POC (e.g., 10-50)?
2. How many cases do we expect for production (e.g., 100-1000)?
3. How many sessions per case (e.g., 10-100)?
4. How long should we retain session data (e.g., 30 days, 1 year, forever)?
5. Should we archive old sessions, or keep all data?
6. What's the expected growth rate (e.g., 10% per month)?

**Options**:
- **A**: <100 cases, <1000 sessions (small, simple database design)
- **B**: 100-500 cases, 1,000-10,000 sessions (medium, need indexing and optimization)
- **C**: 500-2000 cases, 10,000-100,000 sessions (large, need partitioning and archiving)
- **D**: >2000 cases, >100,000 sessions (very large, need distributed database and archiving)

**Impact**: 
- **If A**: Simplest database design, lowest cost, but limited capacity
- **If B**: Moderate complexity, good for production, requires optimization
- **If C**: Complex database design, high capacity, requires partitioning
- **If D**: Most complex, highest capacity, requires distributed architecture

**Decision Required**: ⚠️ **IMPORTANT** - Affects scaling

---

### Q20: Scaling Strategy

**Question**: Horizontal vs vertical scaling?

**Details**:
We need to decide on scaling strategy. Vertical scaling (larger instances) is simpler but has limits. Horizontal scaling (multiple instances) is more complex but better for handling load. This affects infrastructure design, deployment complexity, and cost.

**Real Example**:
- **Vertical Only**: Single large instance (e.g., 8 CPU, 32 GB RAM) → Simple deployment → Limited to instance size → Cost: ~$200-500/month
- **Horizontal**: Multiple smaller instances (e.g., 3 instances × 2 CPU, 8 GB RAM) → Complex deployment → Scales to many instances → Cost: ~$150-400/month
- **Both**: Start with vertical (single large instance) → Scale to horizontal (multiple instances) when needed → Flexible but requires migration

**Sub-questions**:
1. Should we use vertical scaling (larger instances) or horizontal scaling (multiple instances)?
2. Or start with vertical and scale to horizontal when needed?
3. What's the expected load growth (e.g., linear, exponential)?
4. Should we use auto-scaling, or manual scaling?
5. What's the cost difference between vertical and horizontal?
6. What's the acceptable downtime for scaling operations?

**Options**:
- **A**: Vertical only (single large instance, simpler but limited)
- **B**: Horizontal (multiple instances, complex but scalable)
- **C**: Both (start vertical, scale horizontal when needed)

**Impact**: 
- **If A**: Simplest deployment, lowest complexity, but limited capacity, may hit limits
- **If B**: Most scalable, best for load, but complex deployment, requires load balancing
- **If C**: Flexible, good for growth, but requires migration strategy, moderate complexity

**Decision Required**: ⚠️ **IMPORTANT** - Affects deployment

---

## Design Questions

### Q21: UI/UX Style

**Question**: What style of chat interface do we want?

**Details**:
The chat interface is the primary interaction point for candidates. We need to decide on the visual style and layout. It should feel professional (medical context) but also engaging. We also need to display structured information (Labs, Imaging, etc.) which may not fit traditional chat interfaces.

**Real Example**:
- **Slack-style**: Familiar chat interface with channels, threads → Clean, professional → Good for structured information → But may feel too casual for medical exam
- **WhatsApp-style**: Simple chat bubbles, mobile-friendly → Clean, simple → Good for mobile → But may not handle structured information well
- **Medical Exam Interface**: Professional, clinical design with information panels → Feels like medical software → Good for structured information → But may feel less engaging
- **Custom Design**: Unique, branded interface → Stands out → Can optimize for our use case → But requires more design work

**Sub-questions**:
1. Should we use a familiar chat style (Slack, WhatsApp) or custom medical exam interface?
2. How should we display structured information (Labs, Imaging) in a chat interface?
3. Should the interface feel casual/engaging or professional/clinical?
4. Do we need separate panels for information display, or integrate into chat?
5. What's the visual hierarchy (chat vs information vs controls)?
6. Should we use medical terminology and clinical design elements?

**Options**:
- **A**: Slack-style (familiar, clean, good for structured information)
- **B**: WhatsApp-style (simple, mobile-friendly, casual)
- **C**: Medical exam interface (professional, clinical, optimized for medical context)
- **D**: Custom design (unique, branded, optimized for our use case)

**Impact**: 
- **If A**: Familiar UX, easier adoption, but may feel too casual
- **If B**: Simple UX, mobile-friendly, but may not handle structured information well
- **If C**: Professional feel, good for medical context, but may feel less engaging
- **If D**: Best fit for use case, but requires more design work

**Recommendation**: **Option C** (Medical exam interface) for professional feel

**Decision Required**: ⚠️ **IMPORTANT** - Affects UI design

---

### Q22: Mobile Support

**Question**: Mobile web or desktop only?

**Details**:
Medical professionals use mobile devices frequently, but oral boards are typically taken on desktop. We need to decide if we should support mobile web, desktop only, or both. Responsive design adds complexity but improves accessibility.

**Real Example**:
- **Desktop Only**: Optimized for large screens (1920×1080) → Simpler design → But excludes mobile users → May reduce accessibility
- **Mobile Web**: Optimized for small screens (375×667) → Responsive design → Good for mobile users → But may compromise desktop experience
- **Both**: Responsive design that works on all screen sizes → Best accessibility → But more complex, requires testing on multiple devices

**Sub-questions**:
1. Should we support mobile web, or desktop only?
2. What percentage of users will use mobile vs desktop?
3. Should we optimize for mobile-first or desktop-first?
4. How do we handle complex information display (Labs, Imaging) on small screens?
5. Should we have different layouts for mobile vs desktop?
6. What's the minimum screen size we need to support (e.g., iPhone SE, iPad)?

**Options**:
- **A**: Desktop only (simpler, optimized for large screens)
- **B**: Mobile web (responsive, optimized for small screens)
- **C**: Both (responsive design, works on all screen sizes)

**Impact**: 
- **If A**: Simplest design, best desktop experience, but excludes mobile users
- **If B**: Good for mobile users, but may compromise desktop experience
- **If C**: Best accessibility, works everywhere, but more complex, requires more testing

**Recommendation**: **Option C** (Both) for accessibility

**Decision Required**: ⚠️ **IMPORTANT** - Affects UI design

---

### Q23: Accessibility

**Question**: What level of WCAG compliance?

**Details**:
Medical professionals may have disabilities (visual, motor, cognitive). Legal requirements (ADA, Section 508) may apply. We need to decide on the level of accessibility compliance. Higher compliance improves accessibility but adds development time.

**Real Example**:
- **Basic**: Keyboard navigation, basic screen reader support → Minimal compliance → ~10% additional development time
- **WCAG 2.1 AA**: Standard compliance (color contrast, keyboard navigation, screen readers, focus indicators) → Good accessibility → ~20-30% additional development time
- **WCAG 2.1 AAA**: Comprehensive compliance (all AA requirements + enhanced) → Best accessibility → ~40-50% additional development time

**Sub-questions**:
1. What level of WCAG compliance do we need (Basic, AA, AAA)?
2. Are there legal requirements (ADA, Section 508) that apply?
3. What percentage of users may have disabilities?
4. Should we prioritize keyboard navigation, screen readers, or both?
5. How do we handle complex information display (Labs, Imaging) for screen readers?
6. What's the acceptable additional development time (e.g., 10%, 30%, 50%)?

**Options**:
- **A**: Basic (keyboard navigation, minimal compliance)
- **B**: WCAG 2.1 AA (standard compliance, good accessibility)
- **C**: WCAG 2.1 AAA (comprehensive compliance, best accessibility)

**Impact**: 
- **If A**: Minimal development time, but limited accessibility, may not meet legal requirements
- **If B**: Standard compliance, good accessibility, meets most legal requirements, moderate development time
- **If C**: Best accessibility, meets all legal requirements, but significant development time

**Recommendation**: **Option B** (WCAG 2.1 AA) for POC

**Decision Required**: ⚠️ **IMPORTANT** - Affects development time

---

### Q24: Internationalization

**Question**: Multi-language support needed?

**Details**:
We need to decide if we should support multiple languages. The POC may be English only, but production may need multi-language support. Internationalization (i18n) adds complexity to architecture, UI, and content management.

**Real Example**:
- **English Only**: All UI, cases, examiner prompts in English → Simplest → No i18n needed → ~0% additional complexity
- **English + 1-2 Languages**: Support Spanish, French → Moderate complexity → Need translation system → ~20-30% additional complexity
- **Full i18n**: Support many languages (10+) → High complexity → Need translation management, RTL support → ~50-100% additional complexity

**Sub-questions**:
1. Should POC be English only, or multi-language from start?
2. What languages do we need for production (e.g., Spanish, French, Chinese)?
3. Should we translate UI, cases, or both?
4. Do we need RTL (right-to-left) support for Arabic/Hebrew?
5. Should we use professional translators or AI translation?
6. How do we handle medical terminology translation (may need medical translators)?

**Options**:
- **A**: English only (POC, simplest, no i18n needed)
- **B**: English + 1-2 languages (production, moderate complexity)
- **C**: Full i18n (many languages, high complexity)

**Impact**: 
- **If A**: Simplest, fastest development, but limits international users
- **If B**: Moderate complexity, good for key markets, requires translation system
- **If C**: High complexity, broadest reach, but significant development and maintenance effort

**Recommendation**: **Option A** (English only) for POC

**Decision Required**: ⚠️ **IMPORTANT** - Affects architecture

---

## Business Questions

### Q25: Target Users

**Question**: Who are the primary users for POC?

**Details**:
We have conflicting target user requirements across documents. The e2e-prd.md focuses on surgical residents (ABPS oral boards), while simmed-prd.md mentions dermatology. We need to decide on the primary target audience for the POC, as this affects marketing, features, and case content.

**Real Example**:
- **Surgical Residents**: Target ABPS oral boards candidates → Focus on surgical cases (knee wound, breast reduction, cleft lip) → Features: operative planning, technique, complications
- **Dermatology Residents**: Target dermatology board candidates → Focus on dermatology cases (psoriasis, melanoma, dermatitis) → Features: diagnosis, treatment protocols, patient counseling
- **All Medical Professionals**: Target all specialties → Broad appeal → But complex, need specialty-specific features
- **Multi-specialty**: Target multiple specialties from start → Broadest appeal → But most complex

**Sub-questions**:
1. Should POC target surgical residents only (ABPS oral boards)?
2. Or dermatology residents (as per simmed-prd.md)?
3. Or all medical professionals (broad appeal)?
4. Or multiple specialties from start (multi-specialty)?
5. What's the primary use case (exam prep, continuing education, skill assessment)?
6. Should we focus on one specialty for POC and expand later?

**Options**:
- **A**: Surgical residents (ABPS oral boards, focused POC)
- **B**: Dermatology residents (dermatology focus, as per simmed-prd.md)
- **C**: All medical professionals (broad appeal, complex)
- **D**: Multi-specialty from start (broadest appeal, most complex)

**Impact**: 
- **If A**: Focused POC, easier to validate, aligns with e2e-prd.md, can expand later
- **If B**: Focused POC, aligns with simmed-prd.md, but different from e2e-prd.md
- **If C**: Broad appeal, but complex, may dilute focus
- **If D**: Broadest appeal, but most complex, may delay POC

**Recommendation**: **Option A** (Surgical residents) for focused POC

**Decision Required**: ⚠️ **IMPORTANT** - Affects marketing and features

---

### Q26: Pricing Model

**Question**: What's the pricing model?

**Details**:
We need to decide on the pricing model for POC and production. The POC may be free, but production needs a sustainable pricing model. This affects feature prioritization, revenue projections, and business model.

**Real Example**:
- **Free (POC)**: No cost to users → Good for adoption → But no revenue → Need funding/subsidies
- **Subscription ($X/month)**: Users pay monthly fee (e.g., $29/month) → Predictable revenue → But may limit adoption → Good for regular users
- **Per-case ($X per case)**: Users pay per case (e.g., $5 per case) → Pay-as-you-go → Good for occasional users → But unpredictable revenue
- **Institutional (Site License)**: Institutions pay annual fee (e.g., $10,000/year) → High revenue → But requires sales → Good for medical schools/hospitals

**Sub-questions**:
1. Should POC be free, or charge from start?
2. What's the target pricing for production (subscription, per-case, institutional)?
3. What's the expected revenue per user (e.g., $10/month, $5 per case)?
4. Should we have different pricing tiers (e.g., free, basic, premium)?
5. Should we offer institutional licensing for medical schools/hospitals?
6. How does pricing affect adoption and user acquisition?

**Options**:
- **A**: Free (POC, no revenue, good for adoption)
- **B**: Subscription ($X/month, predictable revenue, good for regular users)
- **C**: Per-case ($X per case, pay-as-you-go, good for occasional users)
- **D**: Institutional (site license, high revenue, requires sales)

**Impact**: 
- **If A**: Best for adoption, but no revenue, need funding
- **If B**: Predictable revenue, but may limit adoption, good for regular users
- **If C**: Flexible pricing, but unpredictable revenue, good for occasional users
- **If D**: High revenue potential, but requires sales effort, good for institutions

**Recommendation**: **Option A** (Free) for POC

**Decision Required**: ⚠️ **IMPORTANT** - Affects business model

---

### Q27: Content Strategy

**Question**: Who creates the cases?

**Details**:
We need high-quality cases for the POC. Case creation is time-consuming (each case requires phases, disclosures, rubric, heuristic checks, golden responses). We need to decide who creates cases and how to ensure quality. This affects content pipeline, quality control, and scalability.

**Real Example**:
- **Internal Team**: Our team creates all cases → Controlled quality → But limited capacity → ~1-2 cases per week
- **Medical Educators**: Expert medical educators create cases → High quality → But requires compensation → ~5-10 cases per month
- **Community Contributors**: Medical professionals contribute cases → Scalable → But quality varies → Need review process → ~10-50 cases per month
- **AI-Generated**: AI generates cases from prompts → Fast → But needs validation → Medical experts review → ~20-100 cases per month

**Sub-questions**:
1. Should we create cases internally, or outsource to medical educators?
2. Or allow community contributors to create cases?
3. Or use AI to generate cases (with expert validation)?
4. What's the quality control process (e.g., expert review, peer review)?
5. How many cases do we need for POC (e.g., 10, 50, 100)?
6. What's the expected case creation rate (e.g., 1 per week, 10 per month)?

**Options**:
- **A**: Internal team (controlled quality, but limited capacity)
- **B**: Medical educators (expert content, high quality, but requires compensation)
- **C**: Community contributors (scalable, but quality varies, needs review)
- **D**: AI-generated (fast, but needs validation, requires expert review)

**Impact**: 
- **If A**: Best quality control, but slow, limited capacity
- **If B**: High quality, expert content, but requires budget for educators
- **If C**: Scalable, community-driven, but quality varies, needs review process
- **If D**: Fastest, scalable, but needs validation, may have quality issues

**Recommendation**: **Option B** (Medical educators) for POC quality

**Decision Required**: ⚠️ **IMPORTANT** - Affects content pipeline

---

## Question Priority Summary

### 🔴 Must Answer Before Implementation (Critical)

1. **Q1**: Product Model (Oral Boards vs Traditional)
2. **Q2**: Case vs Test Structure
3. **Q3**: Specialty Scope
4. **Q4**: Turn Limit Enforcement
5. **Q5**: Information Disclosure Parsing
6. **Q6**: Phase Transition Detection
7. **Q7**: Heuristic Check Configuration
8. **Q8**: LLM Model Selection
9. **Q9**: Real-time vs Batch Evaluation
10. **Q10**: Session Persistence

### ⚠️ Should Answer Soon (Important)

11. **Q11**: Complication Branch Triggering
12. **Q12**: Scoring Display Timing
13. **Q13**: Conversation History Length
14. **Q14**: Examiner Personality
15. **Q15**: Golden Responses Visibility
16. **Q16**: LLM Cost Budget
17. **Q17**: Concurrent Users
18. **Q18**: Response Time SLA
19. **Q19**: Storage Requirements
20. **Q20**: Scaling Strategy

### 🟢 Can Answer Later (Nice-to-Know)

21. **Q21**: UI/UX Style
22. **Q22**: Mobile Support
23. **Q23**: Accessibility
24. **Q24**: Internationalization
25. **Q25**: Target Users
26. **Q26**: Pricing Model
27. **Q27**: Content Strategy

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

**Document Status**: Ready for Stakeholder Review  
**Next Action**: Schedule meeting to answer critical questions

