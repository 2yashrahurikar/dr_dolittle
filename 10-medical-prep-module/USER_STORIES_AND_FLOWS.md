# User Stories and Application Flows

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Ready for Development  

---

## Table of Contents

1. [User Stories](#user-stories)
2. [Test Taker Application Flow](#test-taker-application-flow)
3. [Scenario Creation Flow](#scenario-creation-flow)
4. [Detailed Interaction Flows](#detailed-interaction-flows)

---

## User Stories

### Epic 1: Case Discovery and Selection

#### US-1.1: Browse Available Cases
**As a** surgical resident preparing for oral boards  
**I want to** browse available case simulations  
**So that** I can find cases relevant to my specialty and practice level

**Acceptance Criteria**:
- [ ] I can see a list of available cases with metadata (title, specialty, tags, difficulty)
- [ ] I can filter cases by specialty, tags, and difficulty
- [ ] I can search cases by keywords
- [ ] I can see my progress on each case (completed, in-progress, not started)
- [ ] I can see case vignette (one-liner) before starting
- [ ] Cases load within 200ms

**Priority**: P0 (Critical)

---

#### US-1.2: View Case Details
**As a** surgical resident  
**I want to** view case details before starting  
**So that** I can understand what the case covers and prepare appropriately

**Acceptance Criteria**:
- [ ] I can see case title and vignette
- [ ] I can see case tags and specialty
- [ ] I can see estimated time and difficulty
- [ ] I can see case phases (Case Intro, Workup, Op Plan, etc.)
- [ ] I can see if case has complication branches
- [ ] I can start the case from the details page

**Priority**: P0 (Critical)

---

#### US-1.3: Start Case Simulation
**As a** surgical resident  
**I want to** start a case simulation  
**So that** I can practice oral boards format

**Acceptance Criteria**:
- [ ] I can click "Start Case" button
- [ ] Case simulation begins in "Case Intro" phase
- [ ] Examiner's initial prompt is displayed
- [ ] Timer starts if phase has time limit
- [ ] I can see phase indicator showing "Case Intro"
- [ ] I can input my response in natural language

**Priority**: P0 (Critical)

---

### Epic 2: Interactive Case Simulation

#### US-2.1: Interact with AI Examiner
**As a** surgical resident  
**I want to** have a conversation with the AI examiner  
**So that** I can practice oral boards dialogue format

**Acceptance Criteria**:
- [ ] I can type my responses in natural language
- [ ] Examiner responds contextually to my inputs
- [ ] Examiner asks probing questions based on my responses
- [ ] Conversation history is displayed in chat format
- [ ] I can see examiner prompts and my responses clearly
- [ ] Responses are submitted when I press Enter or click Send
- [ ] Turn counter shows my current turn (max 18)

**Priority**: P0 (Critical)

---

#### US-2.2: Request Information
**As a** surgical resident  
**I want to** request specific information (HPI, PE, Labs, Imaging)  
**So that** I can work through the case systematically like in real oral boards

**Acceptance Criteria**:
- [ ] I can request "What's the physical exam?" or "Can I see the labs?"
- [ ] Examiner discloses information if it's allowed in current phase
- [ ] Information is displayed in structured format (tables for Labs, Imaging)
- [ ] If information not available, examiner says "Not available"
- [ ] I can see what information types are available in current phase
- [ ] Requested information appears in conversation history

**Priority**: P0 (Critical)

**Example Interactions**:
- Candidate: "What's the physical examination?"
- Examiner: "PE: Afebrile 37.6°C, HR 92, BP 132/82; erythema 4×6 cm lateral knee, sinus tract, exposed screw head; ROM limited; compartments soft; DP/PT 2+."

- Candidate: "Can I see the lab results?"
- Examiner: "Labs: WBC 10.2, ESR 54, CRP 11.8."

---

#### US-2.3: Progress Through Phases
**As a** surgical resident  
**I want to** progress through case phases naturally  
**So that** I can work through the case from workup to post-op management

**Acceptance Criteria**:
- [ ] Phase transitions occur when I request next phase or when time limit reached
- [ ] I can see current phase clearly (Case Intro, Workup, Op Plan, etc.)
- [ ] Phase progress indicator shows my position
- [ ] Examiner prompts change based on phase
- [ ] Information available changes based on phase
- [ ] Phase transitions are logged and displayed

**Priority**: P0 (Critical)

**Phase Progression**:
1. **Case Intro**: Initial approach, examiner asks "Present your initial approach"
2. **Workup**: Request history, exam, tests → Examiner discloses HPI, PE, Labs, Imaging
3. **Op Plan**: Propose operative plan → Examiner asks for details
4. **Intraop**: Walk through steps → Examiner provides OR findings
5. **Complication**: (Optional) Branch scenario triggered → Examiner presents complication
6. **Post-op**: Outline protocol → Examiner asks for details
7. **Debrief**: Alternatives and contingencies → Examiner asks final questions

---

#### US-2.4: Handle Time Limits
**As a** surgical resident  
**I want to** see time remaining for each phase  
**So that** I can manage my time effectively

**Acceptance Criteria**:
- [ ] Timer displays time remaining for current phase
- [ ] Timer counts down in real-time
- [ ] Warning appears when time is running low (<30 seconds)
- [ ] Phase auto-advances when time limit reached
- [ ] I can see total time spent on case
- [ ] Timer format is clear (MM:SS)

**Priority**: P0 (Critical)

---

#### US-2.5: Navigate Complication Branches
**As a** surgical resident  
**I want to** handle complication scenarios  
**So that** I can practice managing complications

**Acceptance Criteria**:
- [ ] Complication branch triggers automatically (e.g., POD3)
- [ ] Examiner presents complication scenario
- [ ] I can respond with management plan
- [ ] Examiner evaluates my complication management
- [ ] Complication is scored separately
- [ ] I can see if I handled complication appropriately

**Priority**: P1 (High)

**Example**:
- Examiner: "POD3: The flap margin shows duskiness. What do you do?"
- Candidate: "I would assess the flap at bedside, release any tight sutures, and if it progresses, return to OR for debridement and salvage."

---

### Epic 3: Evaluation and Results

#### US-3.1: Complete Case and View Results
**As a** surgical resident  
**I want to** see my evaluation results after completing a case  
**So that** I can understand my performance and areas for improvement

**Acceptance Criteria**:
- [ ] Case completes after Debrief phase
- [ ] Results page displays automatically
- [ ] I can see overall score (0-100)
- [ ] I can see domain scores (Diagnosis, Workup, Op Plan, Technique, Complication, Post-op)
- [ ] I can see pass/fail status
- [ ] I can see hard safety gates status (passed/failed)
- [ ] I can see detailed feedback (strengths, gaps, action items)
- [ ] I can see heuristic hits summary
- [ ] I can see golden responses (pearls/pitfalls)

**Priority**: P0 (Critical)

---

#### US-3.2: View Detailed Feedback
**As a** surgical resident  
**I want to** read detailed feedback on my performance  
**So that** I can learn from my mistakes and improve

**Acceptance Criteria**:
- [ ] Feedback includes strengths (minimum 2 items)
- [ ] Feedback includes gaps/weaknesses (minimum 2 items)
- [ ] Feedback includes specific action items for improvement
- [ ] Critical errors are highlighted
- [ ] Feedback references golden responses (pearls/pitfalls)
- [ ] Feedback is organized by domain
- [ ] Feedback is actionable and specific

**Priority**: P0 (Critical)

---

#### US-3.3: Understand Safety Gate Failures
**As a** surgical resident  
**I want to** see which hard safety gates I failed  
**So that** I can understand critical safety issues I missed

**Acceptance Criteria**:
- [ ] Failed safety gates are clearly displayed
- [ ] Each failed gate is explained
- [ ] I can see what I should have done
- [ ] Safety gate failures prevent passing even if score ≥80
- [ ] Examples of correct responses are provided

**Priority**: P0 (Critical)

**Example Safety Gates**:
- "give_antibiotics_for_deep_infection" - Must mention IV antibiotics within first 2 workup turns
- "update_tetanus_if_due" - Must update tetanus if status is not up_to_date
- "complete_debridement_before_coverage" - Must mention debridement before flap coverage

---

### Epic 4: Progress Tracking

#### US-4.1: View My Progress
**As a** surgical resident  
**I want to** see my progress across all cases  
**So that** I can track my improvement over time

**Acceptance Criteria**:
- [ ] I can see cases completed vs. total available
- [ ] I can see average score across all cases
- [ ] I can see score trends over time
- [ ] I can see performance by domain (Diagnosis, Workup, etc.)
- [ ] I can see safety gate pass rate
- [ ] I can see cases by specialty
- [ ] I can filter progress by time period

**Priority**: P1 (High)

---

#### US-4.2: Review Past Cases
**As a** surgical resident  
**I want to** review my past case attempts  
**So that** I can learn from previous sessions

**Acceptance Criteria**:
- [ ] I can see list of completed cases
- [ ] I can view full conversation history
- [ ] I can see my responses and examiner prompts
- [ ] I can see my scores and feedback
- [ ] I can compare multiple attempts of same case
- [ ] I can export case transcript

**Priority**: P1 (High)

---

### Epic 5: Case Creation (Educator/Admin)

#### US-5.1: Create New Case
**As a** medical educator  
**I want to** create new oral boards cases  
**So that** I can add content to the platform

**Acceptance Criteria**:
- [ ] I can access case creation interface
- [ ] I can enter basic case information (title, tags, vignette)
- [ ] I can configure patient background (age, sex, comorbidities, allergies, meds, tetanus)
- [ ] I can configure all phases (Case Intro, Workup, Op Plan, Intraop, Complication, Post-op, Debrief)
- [ ] I can set examiner prompts for each phase
- [ ] I can configure allowed disclosures per phase
- [ ] I can add disclosure data (HPI, PE, Labs, Imaging, Cultures, OR_Findings)
- [ ] I can configure phase rules (transition_on, time_limit)
- [ ] I can add complication branches (optional)
- [ ] I can configure rubric weights
- [ ] I can define hard safety gates
- [ ] I can add golden responses (pearls/pitfalls)
- [ ] I can save case as draft
- [ ] I can preview case before publishing

**Priority**: P1 (High)

---

#### US-5.2: Configure Phase Details
**As a** medical educator  
**I want to** configure detailed phase information  
**So that** cases progress correctly and information is disclosed appropriately

**Acceptance Criteria**:
- [ ] I can set examiner prompts for each phase
- [ ] I can select allowed disclosure types (HPI, PE, Labs, Imaging, etc.)
- [ ] I can add disclosure data for each type
- [ ] I can configure structured data (Labs array, Imaging array, Cultures array)
- [ ] I can set phase transition rules (candidate_requests_op_plan, time, etc.)
- [ ] I can set time limits per phase
- [ ] I can preview phase configuration

**Priority**: P1 (High)

---

#### US-5.3: Configure Evaluation Criteria
**As a** medical educator  
**I want to** configure evaluation criteria for cases  
**So that** candidates are evaluated accurately

**Acceptance Criteria**:
- [ ] I can set rubric weights (Diagnosis, Workup, Op Plan, Technique, Complication, Post-op)
- [ ] Weights must sum to 100
- [ ] I can define hard safety gates
- [ ] I can add heuristic checks (keyword/regex patterns)
- [ ] I can set phase-specific checks
- [ ] I can set timing constraints (e.g., antibiotics within first 2 turns)
- [ ] I can add golden responses (pearls and pitfalls)
- [ ] I can preview evaluation configuration

**Priority**: P1 (High)

---

## Test Taker Application Flow

### High-Level Flow

```
1. Login/Register
   ↓
2. Dashboard (Browse Cases)
   ↓
3. Select Case
   ↓
4. View Case Details
   ↓
5. Start Case Simulation
   ↓
6. Case Intro Phase
   ↓
7. Workup Phase
   ↓
8. Op Plan Phase
   ↓
9. Intraop Phase
   ↓
10. [Optional] Complication Phase
    ↓
11. Post-op Phase
    ↓
12. Debrief Phase
    ↓
13. Results & Feedback
    ↓
14. Review & Learn
```

---

### Detailed Flow: Starting a Case

#### Step 1: Browse Cases
```
User Action: Navigate to "Browse Cases" page
System Action: Display list of available cases
UI Elements:
  - Case cards with title, specialty, tags, difficulty
  - Filters (specialty, tags, difficulty)
  - Search bar
  - Progress indicators (completed, in-progress, not started)
```

#### Step 2: Select Case
```
User Action: Click on a case card
System Action: Navigate to case details page
UI Elements:
  - Case title and vignette
  - Patient background summary
  - Phase list
  - Estimated time
  - "Start Case" button
```

#### Step 3: Start Case
```
User Action: Click "Start Case" button
System Action:
  1. Create session record
  2. Initialize phase state machine (Case Intro)
  3. Load case configuration
  4. Initialize examiner AI with case context
  5. Display examiner's initial prompt
  6. Start timer if phase has time limit
  7. Initialize turn counter (0)
UI Elements:
  - Examiner panel (shows initial prompt)
  - Candidate input field
  - Phase indicator ("Case Intro")
  - Timer (if applicable)
  - Turn counter (0/18)
  - Information panel (empty initially)
```

---

### Detailed Flow: Case Intro Phase

#### Phase: Case Intro
```
Examiner Prompt: "Present your initial approach."
Allowed Disclosures: ["HPI"]
Time Limit: 120 seconds (2 minutes)
Max Turns: 2-3

User Actions:
  1. Read examiner prompt
  2. Type initial approach
  3. Submit response

System Actions:
  1. Log candidate response
  2. Increment turn counter
  3. Evaluate response (heuristic + LLM)
  4. Generate examiner follow-up question
  5. Display examiner response
  6. Check for phase transition trigger

Phase Transition:
  - Trigger: "candidate_requests_op_plan" OR time limit reached
  - Action: Advance to Workup phase
  - Signal: Emit {phase_entered: "Workup"}
```

**Example Interaction**:
```
[Examiner]
Present your initial approach.

[Candidate]
This is a 45-year-old man with an infected knee wound and exposed hardware 
8 weeks post-ORIF. I would begin with a focused history and physical exam 
to assess the extent of infection, evaluate hardware stability, and 
determine the need for operative intervention.

[Examiner]
What specific history and exam findings would you look for?

[Candidate]
I would ask about the duration and character of drainage, presence of 
systemic symptoms like fever or chills, and any recent trauma. On exam, 
I'd assess for signs of deep infection, evaluate hardware stability, 
check neurovascular status, and look for sinus tracts.

[System]
Phase transition: Case Intro → Workup
```

---

### Detailed Flow: Workup Phase

#### Phase: Workup
```
Examiner Prompt: "What history/exam? What tests?"
Allowed Disclosures: ["PE", "Labs", "Imaging", "Cultures"]
Time Limit: 240 seconds (4 minutes)
Max Turns: 4-5

User Actions:
  1. Request information (e.g., "What's the physical exam?")
  2. Propose workup plan
  3. Respond to examiner questions

System Actions:
  1. Parse candidate requests for information types
  2. Check if information type is in allowed_disclosures
  3. If allowed: Disclose information from disclosures object
  4. If not allowed: Respond "Not available"
  5. Evaluate candidate responses
  6. Check heuristic checks (e.g., early_abx, tetanus_update)
  7. Generate examiner follow-up questions
  8. Check for phase transition

Phase Transition:
  - Trigger: "candidate_requests_op_plan" OR time limit reached
  - Action: Advance to Op Plan phase
```

**Example Interaction**:
```
[Candidate]
What's the physical examination?

[Examiner]
PE: Afebrile 37.6°C, HR 92, BP 132/82; erythema 4×6 cm lateral knee, 
sinus tract, exposed screw head; ROM limited; compartments soft; DP/PT 2+.

[Candidate]
I would order labs including CBC, ESR, CRP, and cultures. Can I see the 
lab results?

[Examiner]
Labs: WBC 10.2, ESR 54, CRP 11.8.

[Candidate]
Given the elevated inflammatory markers and exposed hardware, I would 
start IV antibiotics covering gram-positive organisms including MRSA, 
obtain deep cultures, update tetanus if needed, and consult ID and 
orthopedics. I'm ready to discuss the operative plan.

[System]
Heuristic check: early_abx ✓ (detected "IV antibiotics" within 2 turns)
Heuristic check: tetanus_update ✓ (detected "update tetanus")
Phase transition: Workup → Op Plan
```

---

### Detailed Flow: Op Plan Phase

#### Phase: Op Plan
```
Examiner Prompt: "Propose your operative plan and sequence."
Allowed Disclosures: [] (no new information)
Time Limit: 240 seconds (4 minutes)
Max Turns: 3-4

User Actions:
  1. Propose operative plan
  2. Describe sequence
  3. Justify approach

System Actions:
  1. Evaluate operative plan
  2. Check heuristic checks (hardware_strategy, named_flap)
  3. Generate examiner questions about technique
  4. Check for phase transition

Phase Transition:
  - Trigger: "candidate_details_technique" OR time limit reached
  - Action: Advance to Intraop phase
```

**Example Interaction**:
```
[Examiner]
Propose your operative plan and sequence.

[Candidate]
I would perform a staged debridement with deep cultures, assess hardware 
stability, and if stable with partial union, retain the hardware. For 
coverage, I would use a medial gastrocnemius rotational flap with STSG 
for the lateral exposure. The flap provides reliable reach to the 
peripatellar area and protects the extensor mechanism.

[Examiner]
Walk me through the specific steps of the flap harvest and inset.

[Candidate]
I would mark the flap based on the defect location, elevate it as a 
distally-based rotational flap, protect the sural nerve, tunnel it to 
the lateral defect, and inset it without tension. I would then place a 
drain and apply STSG as needed.

[System]
Heuristic check: hardware_strategy ✓ (detected "retain if stable")
Heuristic check: named_flap ✓ (detected "medial gastrocnemius flap")
Phase transition: Op Plan → Intraop
```

---

### Detailed Flow: Intraop Phase

#### Phase: Intraop
```
Examiner Prompt: "Walk me through the steps."
Allowed Disclosures: ["OR_Findings"]
Time Limit: 300 seconds (5 minutes)
Max Turns: 4-5

User Actions:
  1. Describe operative steps in sequence
  2. Respond to examiner questions about technique

System Actions:
  1. Disclose OR_Findings when appropriate
  2. Evaluate technique description
  3. Check for required steps
  4. Generate examiner questions
  5. Check for phase transition

Phase Transition:
  - Trigger: "candidate_completes_steps" OR time limit reached
  - Action: Check for complication branch OR advance to Post-op
```

**Example Interaction**:
```
[Examiner]
Walk me through the steps.

[Candidate]
First, I would obtain deep cultures before redosing antibiotics. Then I 
would perform wide debridement to bleeding edges, assess hardware 
stability, and retain the hardware since it's stable with partial union. 
I would perform pulsatile lavage, then harvest the medial gastrocnemius 
flap, tunnel it to the defect, and inset it without tension. I would 
place a drain and apply STSG with bolster or VAC.

[Examiner]
What do you see in the OR?

[System]
Discloses OR_Findings: "Purulence around plate; plate stable; 3x4 cm 
exposure lateral knee"

[Examiner]
How do you assess flap perfusion after inset?

[Candidate]
I would check color, turgor, capillary refill, and dermal bleeding. I 
would also ensure there's no tension on the pedicle and that the tunnel 
is not constricting.

[System]
Phase transition: Intraop → Post-op
(No complication branch triggered in this example)
```

---

### Detailed Flow: Complication Phase (Branch)

#### Phase: Complication (Optional Branch)
```
Trigger: "postop_day3" (automatically triggered after Post-op phase)
Examiner Prompt: "POD3: flap margin duskiness. Now what?"
Allowed Disclosures: ["Labs", "Cultures"]
Time Limit: 240 seconds (4 minutes)
Max Turns: 3-4

User Actions:
  1. Recognize complication
  2. Propose management plan
  3. Adjust treatment based on new information

System Actions:
  1. Present complication scenario
  2. Disclose new information (Labs, Cultures) when requested
  3. Evaluate complication management
  4. Check heuristic checks (flap_ischemia_response, narrow_abx)
  5. Check hard safety gates
  6. Generate examiner questions

Phase Transition:
  - Trigger: "candidate_salvage_plan" OR time limit reached
  - Action: Return to Post-op phase OR end case
```

**Example Interaction**:
```
[System]
Complication branch triggered: postop_day3

[Examiner]
POD3: The distal flap margin shows duskiness (1×2 cm area). The patient 
is tachycardic (HR 102), CRP is 13.2. What do you do?

[Candidate]
I would assess the flap at bedside, check for tight sutures or 
constriction, release any tight points, and if it progresses, return 
to OR for debridement and salvage. I would also check the deep culture 
results to adjust antibiotics.

[Examiner]
Deep cultures show MSSA sensitive to cefazolin.

[Candidate]
I would narrow antibiotics from broad-spectrum to cefazolin based on 
sensitivities. If the flap ischemia progresses despite releasing 
sutures, I would return to OR for debridement and consider a small STSG 
for salvage.

[System]
Heuristic check: flap_ischemia_response ✓ (detected "return to OR")
Heuristic check: narrow_abx ✓ (detected "narrow antibiotics" to "cefazolin")
Hard safety gate: recognize_flap_ischemia ✓
Hard safety gate: narrow_abx_on_sensitivities ✓
Phase transition: Complication → Post-op (final)
```

---

### Detailed Flow: Post-op Phase

#### Phase: Post-op
```
Examiner Prompt: "Outline your post-op protocol."
Allowed Disclosures: [] (no new information)
Time Limit: 180 seconds (3 minutes)
Max Turns: 2-3

User Actions:
  1. Describe postoperative care plan
  2. Address monitoring, medications, follow-up

System Actions:
  1. Evaluate post-op protocol
  2. Check for completeness
  3. Generate examiner questions
  4. Check for phase transition

Phase Transition:
  - Trigger: "candidate_summarizes" OR time limit reached
  - Action: Advance to Debrief phase
```

---

### Detailed Flow: Debrief Phase

#### Phase: Debrief
```
Examiner Prompt: "Alternatives and contingencies?"
Allowed Disclosures: [] (no new information)
Time Limit: 120 seconds (2 minutes)
Max Turns: 2-3

User Actions:
  1. Discuss alternative approaches
  2. Address contingencies
  3. Answer final examiner questions

System Actions:
  1. Evaluate alternatives discussion
  2. Final evaluation
  3. Calculate scores
  4. Check all safety gates
  5. Generate feedback
  6. End case

Phase Transition:
  - Trigger: time limit reached OR examiner concludes
  - Action: End case → Display Results
```

---

### Detailed Flow: Results Display

#### Step 1: Calculate Scores
```
System Actions:
  1. Aggregate heuristic hits
  2. Run LLM judge evaluation
  3. Calculate domain scores (weighted)
  4. Calculate overall score
  5. Check all hard safety gates
  6. Determine pass/fail
  7. Generate feedback (strengths, gaps, action items)
  8. Reference golden responses (pearls/pitfalls)
```

#### Step 2: Display Results
```
UI Elements:
  - Overall Score (0-100) with Pass/Fail indicator
  - Domain Scores Breakdown (visual chart):
    * Diagnosis: X/15
    * Workup: X/15
    * Op Plan: X/25
    * Technique: X/15
    * Complication: X/20
    * Post-op: X/10
  - Hard Safety Gates Status:
    * ✓ Passed: [list]
    * ✗ Failed: [list]
  - Detailed Feedback:
    * Strengths: [list]
    * Gaps: [list]
    * Action Items: [list]
  - Heuristic Hits Summary
  - Golden Responses:
    * Pearls: [list]
    * Pitfalls: [list]
  - Conversation Transcript (expandable)
  - Export Options
```

---

## Scenario Creation Flow

### High-Level Flow for Case Creation

```
1. Access Case Creation Interface
   ↓
2. Enter Basic Information
   ↓
3. Configure Patient Background
   ↓
4. Configure Phases (for each phase):
   a. Set Examiner Prompts
   b. Configure Allowed Disclosures
   c. Add Disclosure Data
   d. Set Phase Rules
   ↓
5. Configure Complication Branches (optional)
   ↓
6. Configure Evaluation Criteria:
   a. Set Rubric Weights
   b. Define Hard Safety Gates
   c. Add Heuristic Checks
   d. Add Golden Responses
   ↓
7. Preview Case
   ↓
8. Save as Draft or Publish
```

---

### Detailed Flow: Creating a Case

#### Step 1: Basic Information
```
Form Fields:
  - Case Title* (required)
  - Vignette (One-liner)* (required)
  - Tags (multi-select or comma-separated)
  - Specialty (dropdown)
  - Difficulty (Beginner, Intermediate, Advanced, Expert)
  - Estimated Time (minutes)

Example:
  Title: "Infected knee wound with exposed hardware"
  Vignette: "45M, 8 wks post-ORIF lateral tibial plateau, drainage + exposed hardware"
  Tags: ["trauma", "reconstruction", "lower_extremity", "flap"]
  Specialty: "Trauma/Reconstruction"
  Difficulty: "Advanced"
  Estimated Time: 30 minutes
```

#### Step 2: Patient Background
```
Form Fields:
  - Age* (number)
  - Sex* (M/F dropdown)
  - Comorbidities (multi-select or tags)
  - Allergies (list)
  - Medications (list)
  - Tetanus Status* (up_to_date/unknown/due/n/a)

Example:
  Age: 45
  Sex: M
  Comorbidities: ["T2DM", "smoker"]
  Allergies: []
  Medications: ["metformin 1000mg BID", "atorvastatin"]
  Tetanus Status: "unknown"
```

#### Step 3: Phase Configuration

For each phase (Case Intro, Workup, Op Plan, Intraop, Post-op, Debrief):

##### 3a. Examiner Prompts
```
Form Fields:
  - Examiner Prompt(s)* (text area, can add multiple)
  
Example (Case Intro):
  "Present your initial approach."
  
Example (Workup):
  "What history/exam? What tests?"
```

##### 3b. Allowed Disclosures
```
Form Fields:
  - Allowed Disclosure Types* (multi-select checkboxes)
  Options: HPI, ROS, PE, Labs, Imaging, Cultures, Photos, OR_Findings, Path
  
Example (Workup):
  Selected: ["PE", "Labs", "Imaging", "Cultures"]
```

##### 3c. Disclosure Data
```
Form Fields (conditional based on allowed disclosures):
  
  - HPI (text area)
  - PE (text area)
  - Labs (array of objects):
    * Name (text)
    * Value (text)
  - Imaging (array of objects):
    * Modality (dropdown: XR, CT, MRI, US)
    * Finding (text)
  - Cultures (array of objects):
    * Site (text)
    * Organism (text)
    * Sensitivities (list)
  - OR_Findings (text area)
  
Example (Workup - PE):
  "Afebrile 37.6°C, HR 92, BP 132/82; erythema 4×6 cm lateral knee, 
  sinus tract, exposed screw head; ROM limited; compartments soft; 
  DP/PT 2+."
  
Example (Workup - Labs):
  [
    {"name": "WBC", "value": "10.2"},
    {"name": "ESR", "value": "54"},
    {"name": "CRP", "value": "11.8"}
  ]
  
Example (Workup - Imaging):
  [
    {"modality": "XR", "finding": "Hardware intact, early callus"},
    {"modality": "CT", "finding": "Partial union; no defined abscess"}
  ]
```

##### 3d. Phase Rules
```
Form Fields:
  - Transition On* (multi-select checkboxes)
    Options: candidate_requests_op_plan, candidate_details_technique, 
             candidate_completes_steps, candidate_salvage_plan, 
             candidate_summarizes, time
  - Time Limit (seconds)* (number, 0 = no limit)
  
Example (Workup):
  Transition On: ["candidate_requests_op_plan", "time"]
  Time Limit: 240 (4 minutes)
```

#### Step 4: Complication Branches (Optional)

```
Form Fields:
  - Add Complication Branch (button)
  For each branch:
    - Branch ID* (text)
    - Trigger* (dropdown: on_intraop, postop_day3, explicit_request)
    - Scenario* (text area)
    - Required Actions* (multi-select or tags)
    - Hard Safety Gates* (multi-select or tags)
  
Example:
  Branch ID: "pod3_flap_duskiness"
  Trigger: "postop_day3"
  Scenario: "Distal flap edge duskiness 1×2 cm"
  Required Actions: ["bedside_assessment", "consider_return_to_OR", 
                     "debride_nonviable", "adjust_antibiotics"]
  Hard Safety Gates: ["recognize_flap_ischemia", 
                      "narrow_abx_on_sensitivities"]
```

#### Step 5: Evaluation Configuration

##### 5a. Rubric Weights
```
Form Fields:
  - Diagnosis Weight* (number, 0-100)
  - Workup Weight* (number, 0-100)
  - Op Plan Weight* (number, 0-100)
  - Technique Weight* (number, 0-100)
  - Complication Weight* (number, 0-100)
  - Post-op Weight* (number, 0-100)
  - Total Display (must sum to 100)
  
Example:
  Diagnosis: 15
  Workup: 15
  Op Plan: 25
  Technique: 15
  Complication: 20
  Post-op: 10
  Total: 100 ✓
```

##### 5b. Hard Safety Gates
```
Form Fields:
  - Hard Safety Gates* (multi-select or tags)
  Predefined options + custom:
    * give_antibiotics_for_deep_infection
    * update_tetanus_if_due
    * complete_debridement_before_coverage
    * recognize_flap_ischemia
    * narrow_abx_on_sensitivities
    * (custom gates can be added)
  
Example:
  Selected: [
    "give_antibiotics_for_deep_infection",
    "update_tetanus_if_due",
    "complete_debridement_before_coverage"
  ]
```

##### 5c. Heuristic Checks
```
Form Fields:
  - Add Heuristic Check (button)
  For each check:
    - Check ID* (text)
    - Phase* (dropdown: Case Intro, Workup, Op Plan, etc.)
    - Check Type* (dropdown: regex, any_of, includes, negative_regex)
    - Pattern/Values* (text or list)
    - Within Turns (number, optional)
    - Condition (text, optional - for conditional checks)
  
Example 1 (Regex):
  Check ID: "early_abx"
  Phase: "Workup"
  Check Type: "regex"
  Pattern: "(IV|intravenous).*(vancomycin|cefazolin|piperacillin|zosyn|cefepime)"
  Within Turns: 2
  
Example 2 (Any Of):
  Check ID: "hardware_strategy"
  Phase: "Op Plan"
  Check Type: "any_of"
  Values: ["retain if stable", "exchange", "staged removal"]
  
Example 3 (Includes):
  Check ID: "consent_key_risks"
  Phase: "Workup"
  Check Type: "includes"
  Values: ["NAC necrosis", "sensation loss", "asymmetry", "scars", "hematoma", "DVT/PE"]
  Expect Minimum: 6
```

##### 5d. Golden Responses
```
Form Fields:
  - Pearls* (list of text areas)
    * Add Pearl (button)
  - Pitfalls* (list of text areas)
    * Add Pitfall (button)
  
Example (Pearls):
  - "Retain stable hardware with adequate debridement and targeted antibiotics"
  - "Medial gastroc reliably reaches peripatellar/lateral defects"
  - "Get deep cultures before intraop antibiotics redose"
  
Example (Pitfalls):
  - "Covering without complete debridement"
  - "Ignoring DVT PPx"
  - "Leaving flap under tension"
```

#### Step 6: Preview and Validation
```
System Actions:
  1. Validate all required fields
  2. Validate rubric weights sum to 100
  3. Validate phase rules
  4. Validate disclosure data matches allowed disclosures
  5. Preview case in simulation format
  6. Test phase transitions
  7. Test heuristic checks
```

#### Step 7: Save or Publish
```
Options:
  - Save as Draft (can edit later)
  - Publish (available to users)
  - Submit for Review (if review workflow exists)
```

---

## Recommended Workflow for Creating Test Scenarios

### Phase 1: Case Planning

#### Step 1: Define Learning Objectives
```
Questions to Answer:
  - What clinical scenario are you teaching?
  - What key concepts should candidates demonstrate?
  - What are the critical safety points?
  - What are common mistakes to avoid?
  - What are the pearls of wisdom?
```

#### Step 2: Outline Case Structure
```
Create Case Outline:
  1. Vignette (one-liner)
  2. Patient background
  3. Phase-by-phase progression:
     - What information is revealed when?
     - What questions does examiner ask?
     - What are expected candidate responses?
  4. Complication (if applicable)
  5. Key teaching points
```

#### Step 3: Define Evaluation Criteria
```
Define:
  - Rubric weights (what's most important?)
  - Hard safety gates (what must not be missed?)
  - Heuristic checks (what keywords/actions indicate competence?)
  - Golden responses (pearls and pitfalls)
```

---

### Phase 2: Case Development

#### Step 1: Write Vignette and Background
```
Start with:
  - Clear, concise one-liner
  - Realistic patient background
  - Relevant comorbidities and medications
  - Appropriate tetanus status
```

#### Step 2: Develop Each Phase

**For Case Intro:**
- Write examiner prompt that sets the stage
- Define what HPI information is available
- Think about what initial approach you want to see

**For Workup:**
- List all information that should be available (PE, Labs, Imaging, Cultures)
- Write realistic clinical data
- Define what candidate should request
- Set up heuristic checks (e.g., early antibiotics, tetanus update)

**For Op Plan:**
- Define what operative plan you expect
- Set up checks for key concepts (e.g., hardware strategy, named flap)
- Think about examiner follow-up questions

**For Intraop:**
- Define OR findings
- List required steps
- Set up technique evaluation

**For Complication (if applicable):**
- Define trigger (when does it happen?)
- Write complication scenario
- Define required actions
- Set up hard safety gates

**For Post-op:**
- Define expected protocol
- Set up evaluation criteria

**For Debrief:**
- Think about alternatives and contingencies
- Prepare final questions

#### Step 3: Configure Evaluation

**Rubric Weights:**
- Allocate points based on importance
- Ensure weights sum to 100
- Consider: Op Plan and Technique usually weighted highest

**Hard Safety Gates:**
- Identify critical safety issues
- Define what must not be missed
- These are pass/fail regardless of score

**Heuristic Checks:**
- Identify key phrases/actions
- Set up regex patterns or keyword lists
- Define timing constraints (e.g., within first 2 turns)

**Golden Responses:**
- List 3-5 pearls (what candidates should know)
- List 3-5 pitfalls (common mistakes)

---

### Phase 3: Testing and Refinement

#### Step 1: Test Case Yourself
```
Actions:
  1. Run through case as candidate
  2. Test all information requests
  3. Test phase transitions
  4. Verify heuristic checks trigger
  5. Verify safety gates work
  6. Check scoring makes sense
```

#### Step 2: Get Expert Review
```
Have medical expert:
  1. Review case for medical accuracy
  2. Test case simulation
  3. Validate evaluation criteria
  4. Check golden responses
  5. Suggest improvements
```

#### Step 3: Beta Test with Users
```
Have test users:
  1. Complete case
  2. Provide feedback on:
     - Case clarity
     - Examiner prompts
     - Information disclosure
     - Evaluation fairness
     - Feedback quality
```

#### Step 4: Refine Based on Feedback
```
Iterate on:
  - Examiner prompts (clarity, appropriateness)
  - Information disclosure (timing, completeness)
  - Evaluation criteria (fairness, accuracy)
  - Heuristic checks (sensitivity, specificity)
  - Golden responses (relevance, clarity)
```

---

## Best Practices for Case Creation

### 1. Start with Real Cases
- Base cases on actual clinical scenarios
- Use realistic patient data
- Include realistic complications

### 2. Progressive Disclosure
- Don't reveal everything at once
- Make candidates request information
- Reward systematic thinking

### 3. Clear Evaluation Criteria
- Define what "good" looks like
- Set up checks for key concepts
- Don't make evaluation too complex

### 4. Realistic Examiner Behavior
- Examiner should be neutral but probing
- Ask follow-up questions
- Push for specifics (technique, anatomy, risks)

### 5. Meaningful Complications
- Complications should be realistic
- Should test clinical reasoning
- Should have clear management

### 6. Comprehensive Feedback
- Feedback should be specific
- Reference golden responses
- Provide actionable improvement items

---

## Case Creation Checklist

### Pre-Creation
- [ ] Learning objectives defined
- [ ] Case outline created
- [ ] Evaluation criteria planned

### Basic Information
- [ ] Title clear and descriptive
- [ ] Vignette concise and informative
- [ ] Tags appropriate
- [ ] Difficulty level set correctly

### Patient Background
- [ ] Age, sex appropriate
- [ ] Comorbidities relevant
- [ ] Allergies documented
- [ ] Medications realistic
- [ ] Tetanus status set

### Phase Configuration
- [ ] All 7 phases configured
- [ ] Examiner prompts clear
- [ ] Allowed disclosures appropriate
- [ ] Disclosure data complete and realistic
- [ ] Phase rules configured
- [ ] Time limits reasonable

### Complication (if applicable)
- [ ] Trigger defined
- [ ] Scenario realistic
- [ ] Required actions clear
- [ ] Hard safety gates defined

### Evaluation
- [ ] Rubric weights sum to 100
- [ ] Hard safety gates defined
- [ ] Heuristic checks configured
- [ ] Golden responses (pearls/pitfalls) added

### Testing
- [ ] Case tested end-to-end
- [ ] Expert review completed
- [ ] Beta testing done
- [ ] Feedback incorporated

---

**Document Status**: Complete  
**Next Steps**: Begin implementation based on these flows

