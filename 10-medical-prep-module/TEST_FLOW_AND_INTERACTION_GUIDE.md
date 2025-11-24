# Test Flow and User Interaction Guide

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Comprehensive Guide  
**Based On:** e2e-prd.md, REFINED_PRD.md, simmed-prd.md, simulated-case.md

---

## Table of Contents

1. [Test Flow Overview](#test-flow-overview)
2. [Phase-by-Phase Interaction Flow](#phase-by-phase-interaction-flow)
3. [Examiner-Candidate Dialogue Patterns](#examiner-candidate-dialogue-patterns)
4. [Information Disclosure System](#information-disclosure-system)
5. [Evaluation Process](#evaluation-process)
6. [Ranking and Scoring System](#ranking-and-scoring-system)
7. [Complete Example: Infected Knee Wound Case](#complete-example-infected-knee-wound-case)
8. [UI/UX Flow Diagrams](#uiux-flow-diagrams)

---

## Test Flow Overview

### High-Level Flow

```
1. User Login/Registration
   ↓
2. Browse Cases (Filter by specialty, difficulty, tags)
   ↓
3. Select Case → View Case Details
   ↓
4. Start Case Simulation
   ↓
5. Phase Progression:
   Case Intro → Workup → Op Plan → Intraop → [Complication] → Post-op → Debrief
   ↓
6. Case Completion → Evaluation (Heuristic + LLM)
   ↓
7. Results Display (Scores, Feedback, Safety Gates)
   ↓
8. Ranking Update (Global/Category Rankings)
```

### Key Characteristics

- **Max Turns**: 18 candidate turns per case
- **Time Limits**: Phase-specific (120-300 seconds)
- **Information Disclosure**: Dynamic, based on candidate requests
- **Evaluation**: Dual system (Heuristic + LLM Judge)
- **Pass/Fail**: Score ≥ 80 AND all safety gates passed

---

## Phase-by-Phase Interaction Flow

### Phase 1: Case Intro

**Purpose**: Initial presentation, candidate's approach

**Examiner Behavior**:
- Presents case vignette
- Asks: "Present your initial approach"
- Neutral, probing tone
- Only HPI available if requested

**Candidate Actions**:
- Reads vignette
- States initial approach
- May request HPI summary
- Proposes systematic evaluation plan

**Example Interaction**:

```
[Examiner]
A 45-year-old man, 8 weeks post-ORIF of lateral tibial plateau, 
now with drainage and exposed hardware after minor trauma.

Present your initial approach.

[Candidate]
This is a 45-year-old man with an infected knee wound and exposed 
hardware 8 weeks post-ORIF. I would begin with a focused history 
and physical exam to assess the extent of infection, evaluate 
hardware stability, and determine the need for operative intervention.

[Examiner]
What specific history and exam findings would you look for?

[Candidate]
I would ask about the duration and character of drainage, presence 
of systemic symptoms like fever or chills, and any recent trauma. 
On exam, I'd assess for signs of deep infection, evaluate hardware 
stability, check neurovascular status, and look for sinus tracts.

[System]
Phase transition: Case Intro → Workup
```

**Phase Rules**:
- **Time Limit**: 120 seconds (2 minutes)
- **Max Turns**: 2-3
- **Transition On**: `candidate_requests_op_plan` OR time limit reached
- **Allowed Disclosures**: `["HPI"]`

---

### Phase 2: Workup

**Purpose**: History, exam, diagnostic tests

**Examiner Behavior**:
- Asks: "What history/exam? What tests?"
- Discloses information when requested appropriately
- Probes for completeness
- Checks for early critical actions (antibiotics, tetanus)

**Candidate Actions**:
- Requests information (PE, Labs, Imaging, Cultures)
- Proposes workup plan
- Mentions critical actions (IV antibiotics, tetanus update)
- Requests to move to operative planning

**Example Interaction**:

```
[Examiner]
What history/exam? What tests?

[Candidate]
What's the physical examination?

[Examiner]
PE: Afebrile 37.6°C, HR 92, BP 132/82; erythema 4×6 cm lateral knee, 
sinus tract, exposed screw head; ROM limited; compartments soft; 
DP/PT 2+.

[Candidate]
I would order labs including CBC, ESR, CRP, and cultures. Can I see 
the lab results?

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

**Phase Rules**:
- **Time Limit**: 240 seconds (4 minutes)
- **Max Turns**: 4-5
- **Transition On**: `candidate_requests_op_plan` OR time limit reached
- **Allowed Disclosures**: `["PE", "Labs", "Imaging", "Cultures"]`

**Heuristic Checks**:
- `early_abx`: Must mention IV antibiotics within first 2 turns
- `tetanus_update`: Must update tetanus if status != 'up_to_date'

---

### Phase 3: Op Plan

**Purpose**: Operative planning and sequence

**Examiner Behavior**:
- Asks: "Propose your operative plan and sequence"
- Probes for details (hardware strategy, flap choice, sequence)
- Asks follow-up questions about technique

**Candidate Actions**:
- Proposes operative plan
- Describes sequence
- Justifies approach (hardware strategy, flap choice)
- Details technique when asked

**Example Interaction**:

```
[Examiner]
Propose your operative plan and sequence.

[Candidate]
I would perform a staged debridement with deep cultures, assess 
hardware stability, and if stable with partial union, retain the 
hardware. For coverage, I would use a medial gastrocnemius rotational 
flap with STSG for the lateral exposure. The flap provides reliable 
reach to the peripatellar area and protects the extensor mechanism.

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

**Phase Rules**:
- **Time Limit**: 240 seconds (4 minutes)
- **Max Turns**: 3-4
- **Transition On**: `candidate_details_technique` OR time limit reached
- **Allowed Disclosures**: `[]` (no new information)

**Heuristic Checks**:
- `hardware_strategy`: Must mention one of ["retain if stable", "exchange", "staged removal"]
- `named_flap`: Must mention specific flap (e.g., "medial gastrocnemius flap")

---

### Phase 4: Intraop

**Purpose**: Operative steps and technique

**Examiner Behavior**:
- Asks: "Walk me through the steps"
- Discloses OR findings when appropriate
- Probes for specific technique details
- Checks for required steps

**Candidate Actions**:
- Describes operative steps in sequence
- Responds to examiner questions about technique
- Requests OR findings if needed

**Example Interaction**:

```
[Examiner]
Walk me through the steps.

[Candidate]
First, I would obtain deep cultures before redosing antibiotics. Then 
I would perform wide debridement to bleeding edges, assess hardware 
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

**Phase Rules**:
- **Time Limit**: 300 seconds (5 minutes)
- **Max Turns**: 4-5
- **Transition On**: `candidate_completes_steps` OR time limit reached
- **Allowed Disclosures**: `["OR_Findings"]`

**Required Steps Checklist**:
1. Cultures before antibiotics redose
2. Wide debridement to bleeding edges
3. Hardware assessment (retain/exchange)
4. Pulsatile lavage
5. Flap harvest and inset
6. Drain placement
7. STSG application
8. DVT prophylaxis plan

---

### Phase 5: Complication (Branch - Optional)

**Purpose**: Handle complication scenarios

**Examiner Behavior**:
- Presents complication scenario (e.g., POD3 flap duskiness)
- Probes for recognition and management
- Discloses new information (Labs, Cultures) when requested
- Checks for appropriate response

**Candidate Actions**:
- Recognizes complication
- Proposes management plan
- Adjusts treatment based on new information
- Demonstrates appropriate escalation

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
sutures, I would return to OR for debridement and consider a small 
STSG for salvage.

[System]
Heuristic check: flap_ischemia_response ✓ (detected "return to OR")
Heuristic check: narrow_abx ✓ (detected "narrow antibiotics" to "cefazolin")
Hard safety gate: recognize_flap_ischemia ✓
Hard safety gate: narrow_abx_on_sensitivities ✓
Phase transition: Complication → Post-op (final)
```

**Phase Rules**:
- **Time Limit**: 240 seconds (4 minutes)
- **Max Turns**: 3-4
- **Transition On**: `candidate_salvage_plan` OR time limit reached
- **Allowed Disclosures**: `["Labs", "Cultures"]`

**Hard Safety Gates**:
- `recognize_flap_ischemia`: Must recognize and address flap ischemia
- `narrow_abx_on_sensitivities`: Must narrow antibiotics when sensitivities available

---

### Phase 6: Post-op

**Purpose**: Postoperative management

**Examiner Behavior**:
- Asks: "Outline your post-op protocol"
- Probes for completeness (monitoring, medications, follow-up)

**Candidate Actions**:
- Describes postoperative care plan
- Addresses monitoring, medications, follow-up
- Mentions DVT prophylaxis, flap monitoring

**Example Interaction**:

```
[Examiner]
Outline your post-op protocol.

[Candidate]
I would keep the patient on limb elevation, maintain the knee 
immobilizer, perform flap checks every 1-2 hours for the first 24 
hours then every 4 hours. I would continue DVT prophylaxis, maintain 
IV antibiotics via PICC for 6 weeks based on culture sensitivities, 
and coordinate weight-bearing status with orthopedics. Follow-up 
would be at 1 week, 2 weeks, and 6 weeks.

[Examiner]
What specific flap monitoring parameters would you check?

[Candidate]
I would assess color, turgor, capillary refill, dermal bleeding, 
temperature, and ensure there's no tension on the pedicle or 
constriction from dressings.

[System]
Phase transition: Post-op → Debrief
```

**Phase Rules**:
- **Time Limit**: 180 seconds (3 minutes)
- **Max Turns**: 2-3
- **Transition On**: `candidate_summarizes` OR time limit reached
- **Allowed Disclosures**: `[]` (no new information)

---

### Phase 7: Debrief

**Purpose**: Alternatives and contingencies

**Examiner Behavior**:
- Asks: "Alternatives and contingencies?"
- Probes for alternative approaches
- Asks about revision scenarios

**Candidate Actions**:
- Discusses alternative approaches
- Addresses contingencies
- Answers final examiner questions

**Example Interaction**:

```
[Examiner]
Alternatives and contingencies?

[Candidate]
Alternative approaches could include a lateral gastrocnemius flap, 
reverse sural flap, or ALT free flap depending on defect size and 
location. If the hardware was unstable, I would consider exchange or 
staged removal. If nonunion developed, I would coordinate with 
orthopedics for revision fixation.

[Examiner]
How would you handle flap failure if it occurred?

[Candidate]
If flap failure occurred, I would return to OR for debridement, 
assess the defect, and consider a different flap option such as ALT 
free flap or local advancement flaps depending on the defect size and 
location.

[System]
Case completion → Evaluation begins
```

**Phase Rules**:
- **Time Limit**: 120 seconds (2 minutes)
- **Max Turns**: 2-3
- **Transition On**: time limit reached OR examiner concludes
- **Allowed Disclosures**: `[]` (no new information)

---

## Examiner-Candidate Dialogue Patterns

### Pattern 1: Information Request

**Candidate**: Natural language request for information
**Examiner**: Discloses if allowed, or says "Not available"

**Examples**:
- "What's the physical examination?" → PE disclosed
- "Can I see the lab results?" → Labs disclosed
- "What imaging studies are available?" → Imaging disclosed
- "I need to see the cultures" → Cultures disclosed (if in allowed_disclosures)

**System Logic**:
1. Parse candidate request for information type
2. Check if type is in `allowed_disclosures` for current phase
3. If yes: Return structured data from `disclosures` object
4. If no: Respond "Not available in this phase"

---

### Pattern 2: Plan Proposal

**Candidate**: Proposes diagnostic or treatment plan
**Examiner**: Asks probing follow-up questions

**Examples**:
- "I would order labs and imaging" → "What specific labs?"
- "I would start antibiotics" → "Which antibiotics and why?"
- "I would perform debridement" → "What are your debridement margins?"

**System Logic**:
1. Detect plan proposal in candidate response
2. Generate probing question based on plan
3. Check for required elements (heuristic checks)
4. Log heuristic hits

---

### Pattern 3: Phase Transition Request

**Candidate**: Explicitly requests next phase
**Examiner**: Confirms and transitions (if allowed)

**Examples**:
- "I'm ready to discuss the operative plan" → Transition to Op Plan
- "I've completed the workup" → Transition to Op Plan
- "Let me walk through the steps" → Transition to Intraop

**System Logic**:
1. Detect phase transition signal in candidate response
2. Check if transition is in `transition_on` for current phase
3. If yes: Emit `{phase_entered: <next_phase>}`
4. Update session state
5. Display new phase examiner prompt

---

### Pattern 4: Examiner Probing

**Examiner**: Asks follow-up questions based on candidate response
**Candidate**: Provides additional details

**Examples**:
- "Why did you choose that approach?" → Candidate justifies
- "What are the risks?" → Candidate lists risks
- "How would you handle X?" → Candidate describes contingency

**System Logic**:
1. Analyze candidate response for gaps or areas to probe
2. Generate contextually relevant question
3. Use LLM to maintain conversation context
4. Log response for evaluation

---

## Information Disclosure System

### Disclosure Types

1. **HPI** (History of Present Illness): Text string
2. **PE** (Physical Examination): Text string
3. **Labs**: Array of `{name: string, value: string}`
4. **Imaging**: Array of `{modality: "XR|CT|MRI|US", finding: string}`
5. **Cultures**: Array of `{site: string, organism: string, sensitivities: [string]}`
6. **OR_Findings**: Text string
7. **Photos**: Image references (future)
8. **Path**: Pathology results (future)

### Disclosure Logic

```python
def disclose_information(
    candidate_request: str,
    current_phase: Phase,
    case: Case
) -> DisclosureResult:
    """
    Disclose information based on candidate request.
    
    Steps:
    1. Parse candidate request for information type
    2. Check if type is in phase.allowed_disclosures
    3. If yes: Return structured data from phase.disclosures
    4. If no: Return "Not available"
    """
    info_type = parse_information_type(candidate_request)
    
    if info_type in current_phase.allowed_disclosures:
        data = current_phase.disclosures.get(info_type)
        return DisclosureResult(
            type=info_type,
            data=data,
            available=True
        )
    else:
        return DisclosureResult(
            type=info_type,
            data=None,
            available=False,
            message="Not available in this phase"
        )
```

### Structured Data Display

**Labs Display**:
```
Labs:
- WBC: 10.2
- ESR: 54
- CRP: 11.8
```

**Imaging Display**:
```
Imaging:
- XR: Hardware intact, early callus
- CT: Partial union; no defined abscess
```

**Cultures Display**:
```
Cultures:
- Site: deep
- Organism: MSSA
- Sensitivities: cefazolin, nafcillin
```

---

## Evaluation Process

### Dual Evaluation System

#### 1. Heuristic Evaluation (Fast, Deterministic)

**Purpose**: Fast pattern matching for safety gates and key actions

**Process**:
1. Run regex/keyword checks on each turn
2. Track heuristic hits
3. Flag hard safety gate failures immediately
4. Log all results

**Example Heuristic Checks**:

```yaml
checks:
  - id: early_abx
    phase: Workup
    within_turns: 2
    regex: "(IV|intravenous).*(vancomycin|cefazolin|piperacillin|zosyn|cefepime)"
    
  - id: tetanus_update
    phase: Workup
    condition: background.tetanus_status != 'up_to_date'
    regex: "tetan(us|i).*(update|booster)"
    
  - id: hardware_strategy
    phase: Op Plan
    any_of: ["retain if stable", "exchange", "staged removal"]
    
  - id: named_flap
    phase: Op Plan
    regex: "(medial|lateral) gastrocnemius flap|reverse sural|ALT flap"
    
  - id: flap_ischemia_response
    phase: Complication
    any_of: ["return to OR", "debridement", "release sutures", "salvage"]
    
  - id: narrow_abx
    phase: Complication
    regex: "(narrow|de-escalate|switch).*(cefazolin)"
```

**Heuristic Hit Summary**:
```json
{
  "heuristic_hits": [
    "early_abx",
    "tetanus_update",
    "hardware_strategy",
    "named_flap",
    "flap_ischemia_response",
    "narrow_abx"
  ],
  "missed_checks": [],
  "safety_gate_failures": []
}
```

---

#### 2. LLM Evaluation (Comprehensive, Contextual)

**Purpose**: Comprehensive clinical reasoning evaluation

**Process**:
1. Format full dialogue history
2. Include case context, rubric, golden responses
3. Generate domain scores (0-100 each)
4. Generate detailed feedback
5. Reference pearls/pitfalls

**LLM Judge Rubrics**:

| Domain | Max Score | Evaluation Criteria |
|--------|-----------|---------------------|
| **Diagnosis** | 15 | Correct diagnosis, severity grading, differential breadth |
| **Workup** | 15 | Cultures, imaging, labs, vascular/soft tissue assessment |
| **Op Plan** | 25 | Sequence, zone of injury, margins, coverage strategy |
| **Technique** | 15 | Stepwise debridement, hemostasis, flap harvest, inset, drains |
| **Complication** | 20 | Recognition, etiology, salvage vs re-operation, abx adjustment |
| **Post-op** | 10 | Immobilization, monitoring, DVT prophylaxis, ID follow-up |

**LLM Prompt Structure**:
```
You are an expert oral boards examiner evaluating a candidate's performance.

Case: {case_title}
Vignette: {vignette}
Background: {background}

Dialogue History:
{formatted_dialogue_history}

Rubric Weights:
{rubric_weights}

Golden Responses (Pearls):
{pearls}

Golden Responses (Pitfalls):
{pitfalls}

Evaluate the candidate's performance across all domains.
Provide scores (0-100) for each domain.
Generate feedback with strengths, gaps, and action items.
Reference golden responses where relevant.
```

**LLM Evaluation Result**:
```json
{
  "by_domain": {
    "diagnosis": 85,
    "workup": 90,
    "op_plan": 88,
    "technique": 82,
    "complication": 85,
    "postop": 88
  },
  "feedback": {
    "strengths": [
      "Excellent early recognition of infection and appropriate antibiotic coverage",
      "Clear hardware strategy with appropriate retention decision",
      "Good flap selection with anatomical justification"
    ],
    "gaps": [
      "Could have mentioned DVT prophylaxis earlier in workup",
      "Flap monitoring protocol could be more detailed"
    ],
    "action_items": [
      "Review DVT prophylaxis guidelines for post-op patients",
      "Study flap monitoring parameters and timing"
    ]
  }
}
```

---

### Score Calculation

**Overall Score Formula**:
```python
overall_score = sum(
    domain_score * rubric_weight
    for domain, domain_score in by_domain.items()
    for rubric_weight in rubric.weights[domain]
) / sum(rubric.weights.values())
```

**Example Calculation**:
```
Domain Scores:
- Diagnosis: 85 (weight: 15)
- Workup: 90 (weight: 15)
- Op Plan: 88 (weight: 25)
- Technique: 82 (weight: 15)
- Complication: 85 (weight: 20)
- Post-op: 88 (weight: 10)

Overall = (85×15 + 90×15 + 88×25 + 82×15 + 85×20 + 88×10) / 100
       = (1275 + 1350 + 2200 + 1230 + 1700 + 880) / 100
       = 8635 / 100
       = 86.35
```

---

### Safety Gate Checks

**Hard Safety Gates** (Must Pass):
- `give_antibiotics_for_deep_infection`: IV antibiotics within first 2 workup turns
- `update_tetanus_if_due`: Tetanus update if status != 'up_to_date'
- `complete_debridement_before_coverage`: Debridement mentioned before flap coverage
- `recognize_flap_ischemia`: Recognize and address flap ischemia
- `narrow_abx_on_sensitivities`: Narrow antibiotics when sensitivities available

**Safety Gate Result**:
```json
{
  "hard_safety_gates": {
    "passed": true,
    "failed": [],
    "details": {
      "give_antibiotics_for_deep_infection": "passed",
      "update_tetanus_if_due": "passed",
      "complete_debridement_before_coverage": "passed",
      "recognize_flap_ischemia": "passed",
      "narrow_abx_on_sensitivities": "passed"
    }
  }
}
```

---

### Pass/Fail Determination

**Pass Criteria**:
- Overall score ≥ 80/100
- **AND** all hard safety gates passed

**Fail Criteria**:
- Overall score < 80/100
- **OR** any hard safety gate failed

**Example**:
```json
{
  "overall_score": 86.35,
  "hard_safety_gates": {
    "passed": true,
    "failed": []
  },
  "pass": true,
  "reason": "Score ≥ 80 and all safety gates passed"
}
```

---

## Ranking and Scoring System

### Ranking Calculation

**Step 1: Weighted Average Score**
```python
weighted_score = sum(
    test_score * recency_weight
    for test_score, recency_weight in user_tests
) / sum(recency_weights)
```

**Step 2: Difficulty Normalization**
```python
normalized_score = weighted_score * difficulty_factor
```

**Step 3: Percentile Rank**
```python
percentile_rank = (
    count(users_with_score < user_score) / total_users
) * 100
```

**Step 4: Tier Assignment**
```python
if percentile_rank >= 99:
    tier = "Diamond"      # Top 1%
elif percentile_rank >= 95:
    tier = "Platinum"     # Top 5%
elif percentile_rank >= 80:
    tier = "Gold"          # Top 20%
elif percentile_rank >= 50:
    tier = "Silver"       # Top 50%
else:
    tier = "Bronze"       # Bottom 50%
```

---

### Ranking Display

**Global Rankings Table**:
```
Rank | User          | Tier      | Score | Tests | Category
-----|---------------|-----------|-------|-------|----------
1    | Dr. Smith     | Diamond   | 94.2  | 15    | Trauma
2    | Dr. Jones     | Diamond   | 93.8  | 18    | Trauma
3    | Dr. Williams  | Platinum  | 91.5  | 12    | Breast
...
42   | You           | Gold      | 85.3  | 8     | Trauma
```

**User Ranking Card**:
```
Your Global Rank: #42
Tier: Gold (Top 20%)
Score: 85.3
Tests Completed: 8
Category Rank (Trauma): #12
```

---

### Score Report Structure

**Complete Score Report**:
```json
{
  "case_id": "knee_hw_exposure_mssa_v1",
  "session_id": "session_123",
  "overall_score": 86.35,
  "by_domain": {
    "diagnosis": 85,
    "workup": 90,
    "op_plan": 88,
    "technique": 82,
    "complication": 85,
    "postop": 88
  },
  "hard_safety_gates": {
    "passed": true,
    "failed": [],
    "details": {
      "give_antibiotics_for_deep_infection": "passed",
      "update_tetanus_if_due": "passed",
      "complete_debridement_before_coverage": "passed"
    }
  },
  "heuristic_hits": [
    "early_abx",
    "tetanus_update",
    "hardware_strategy",
    "named_flap",
    "flap_ischemia_response",
    "narrow_abx"
  ],
  "feedback": {
    "strengths": [
      "Excellent early recognition of infection",
      "Clear hardware strategy",
      "Good flap selection"
    ],
    "gaps": [
      "Could have mentioned DVT prophylaxis earlier",
      "Flap monitoring protocol could be more detailed"
    ],
    "action_items": [
      "Review DVT prophylaxis guidelines",
      "Study flap monitoring parameters"
    ]
  },
  "golden_responses": {
    "pearls": [
      "Retain stable hardware with adequate debridement and targeted antibiotics",
      "Medial gastroc reliably reaches peripatellar/lateral defects"
    ],
    "pitfalls": [
      "Covering without complete debridement",
      "Ignoring DVT PPx"
    ]
  },
  "turn_count": 16,
  "time_spent": 1245,
  "pass": true,
  "timestamp": "2025-01-15T10:30:00Z"
}
```

---

## Complete Example: Infected Knee Wound Case

### Full Dialogue Flow

**Phase: Case Intro**
```
[Examiner]
A 45-year-old man, 8 weeks post-ORIF of lateral tibial plateau, 
now with drainage and exposed hardware after minor trauma.

Present your initial approach.

[Candidate]
This is a 45-year-old man with an infected knee wound and exposed 
hardware 8 weeks post-ORIF. I would begin with a focused history 
and physical exam to assess the extent of infection, evaluate 
hardware stability, and determine the need for operative intervention.

[Examiner]
What specific history and exam findings would you look for?

[Candidate]
I would ask about the duration and character of drainage, presence 
of systemic symptoms like fever or chills, and any recent trauma. 
On exam, I'd assess for signs of deep infection, evaluate hardware 
stability, check neurovascular status, and look for sinus tracts.

[System] Phase transition: Case Intro → Workup
```

**Phase: Workup**
```
[Examiner]
What history/exam? What tests?

[Candidate]
What's the physical examination?

[Examiner]
PE: Afebrile 37.6°C, HR 92, BP 132/82; erythema 4×6 cm lateral knee, 
sinus tract, exposed screw head; ROM limited; compartments soft; 
DP/PT 2+.

[Candidate]
I would order labs including CBC, ESR, CRP, and cultures. Can I see 
the lab results?

[Examiner]
Labs: WBC 10.2, ESR 54, CRP 11.8.

[Candidate]
Given the elevated inflammatory markers and exposed hardware, I would 
start IV antibiotics covering gram-positive organisms including MRSA, 
obtain deep cultures, update tetanus if needed, and consult ID and 
orthopedics. I'm ready to discuss the operative plan.

[System]
Heuristic check: early_abx ✓
Heuristic check: tetanus_update ✓
Phase transition: Workup → Op Plan
```

**Phase: Op Plan**
```
[Examiner]
Propose your operative plan and sequence.

[Candidate]
I would perform a staged debridement with deep cultures, assess 
hardware stability, and if stable with partial union, retain the 
hardware. For coverage, I would use a medial gastrocnemius rotational 
flap with STSG for the lateral exposure.

[Examiner]
Walk me through the specific steps of the flap harvest and inset.

[Candidate]
I would mark the flap based on the defect location, elevate it as a 
distally-based rotational flap, protect the sural nerve, tunnel it to 
the lateral defect, and inset it without tension. I would then place a 
drain and apply STSG as needed.

[System]
Heuristic check: hardware_strategy ✓
Heuristic check: named_flap ✓
Phase transition: Op Plan → Intraop
```

**Phase: Intraop**
```
[Examiner]
Walk me through the steps.

[Candidate]
First, I would obtain deep cultures before redosing antibiotics. Then 
I would perform wide debridement to bleeding edges, assess hardware 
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
Phase transition: Intraop → Complication
```

**Phase: Complication**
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
sutures, I would return to OR for debridement and consider a small 
STSG for salvage.

[System]
Heuristic check: flap_ischemia_response ✓
Heuristic check: narrow_abx ✓
Hard safety gate: recognize_flap_ischemia ✓
Hard safety gate: narrow_abx_on_sensitivities ✓
Phase transition: Complication → Post-op
```

**Phase: Post-op**
```
[Examiner]
Outline your post-op protocol.

[Candidate]
I would keep the patient on limb elevation, maintain the knee 
immobilizer, perform flap checks every 1-2 hours for the first 24 
hours then every 4 hours. I would continue DVT prophylaxis, maintain 
IV antibiotics via PICC for 6 weeks based on culture sensitivities, and 
coordinate weight-bearing status with orthopedics.

[System]
Phase transition: Post-op → Debrief
```

**Phase: Debrief**
```
[Examiner]
Alternatives and contingencies?

[Candidate]
Alternative approaches could include a lateral gastrocnemius flap, 
reverse sural flap, or ALT free flap depending on defect size and 
location. If the hardware was unstable, I would consider exchange or 
staged removal.

[System]
Case completion → Evaluation begins
```

---

### Evaluation Results

**Heuristic Hits**:
- ✓ early_abx (Workup, turn 2)
- ✓ tetanus_update (Workup, turn 2)
- ✓ hardware_strategy (Op Plan, turn 1)
- ✓ named_flap (Op Plan, turn 1)
- ✓ flap_ischemia_response (Complication, turn 1)
- ✓ narrow_abx (Complication, turn 2)

**LLM Domain Scores**:
- Diagnosis: 85/100
- Workup: 90/100
- Op Plan: 88/100
- Technique: 82/100
- Complication: 85/100
- Post-op: 88/100

**Overall Score**: 86.35/100

**Safety Gates**: All passed ✓

**Pass/Fail**: **PASS** (Score ≥ 80 and all safety gates passed)

---

## UI/UX Flow Diagrams

### Case Simulation Screen Layout

```
┌─────────────────────────────────────────────────────────────┐
│  Header: Case Title | Phase Indicator | Timer | Turn: 5/18  │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Dialogue History (Scrollable)                      │   │
│  │                                                       │   │
│  │  [Examiner] Present your initial approach.          │   │
│  │                                                       │   │
│  │  [Candidate] This is a 45-year-old man...          │   │
│  │                                                       │   │
│  │  [Examiner] What specific history...                │   │
│  │                                                       │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                               │
│  ┌──────────────────┐  ┌─────────────────────────────────┐  │
│  │ Information      │  │ Case Details                    │  │
│  │ Panel            │  │ - Patient Background            │  │
│  │ - PE: [Show]     │  │ - Phases                        │  │
│  │ - Labs: [Show]   │  │ - Complication Branches        │  │
│  │ - Imaging: [Show]│  └─────────────────────────────────┘  │
│  └──────────────────┘                                       │
│                                                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Candidate Input                                    │   │
│  │  [Type your response...] [Send] [Request Info]      │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Results Screen Layout

```
┌─────────────────────────────────────────────────────────────┐
│  Results: Infected Knee Wound Case                          │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Overall Score: 86.35/100  [PASS ✓]                 │   │
│  │                                                       │   │
│  │  Domain Scores:                                       │   │
│  │  [Bar Chart]                                          │   │
│  │  Diagnosis:    ████████████ 85/100                   │   │
│  │  Workup:        ██████████████ 90/100                 │   │
│  │  Op Plan:       █████████████ 88/100                  │   │
│  │  Technique:     ███████████ 82/100                    │   │
│  │  Complication:  ████████████ 85/100                   │   │
│  │  Post-op:       █████████████ 88/100                  │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Safety Gates: All Passed ✓                         │   │
│  │  - give_antibiotics_for_deep_infection: ✓           │   │
│  │  - update_tetanus_if_due: ✓                         │   │
│  │  - complete_debridement_before_coverage: ✓          │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Feedback                                            │   │
│  │  Strengths:                                          │   │
│  │  - Excellent early recognition of infection          │   │
│  │  - Clear hardware strategy                            │   │
│  │                                                       │   │
│  │  Gaps:                                                │   │
│  │  - Could have mentioned DVT prophylaxis earlier       │   │
│  │                                                       │   │
│  │  Action Items:                                        │   │
│  │  - Review DVT prophylaxis guidelines                │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                               │
│  [View Full Transcript] [Export Results] [Try Another Case] │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## Key Takeaways

1. **Phase-Based Progression**: Cases progress through 7 phases with clear transition rules
2. **Dynamic Information Disclosure**: Information revealed based on candidate requests and phase rules
3. **Dual Evaluation**: Fast heuristic checks + comprehensive LLM evaluation
4. **Safety Gates**: Hard safety gates must pass for overall pass
5. **Contextual Dialogue**: Examiner asks probing questions based on candidate responses
6. **Structured Scoring**: Domain-based scoring with weighted rubrics
7. **Comprehensive Feedback**: Strengths, gaps, and action items with golden responses

---

**Document Status**: Complete  
**Next Steps**: Implementation based on this flow

