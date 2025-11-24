# User Flow Document - Oral Boards Simulation Platform

**Version:** 1.0  
**Last Updated:** January 2025  
**Purpose**: Document user interaction flows with examples  
**Target Audience**: Product, Design, Engineering  

---

## Table of Contents

1. [User Journey Overview](#user-journey-overview)
2. [Detailed User Flows](#detailed-user-flows)
3. [Example Case: Infected Knee Wound](#example-case-infected-knee-wound)
4. [Example Case: Breast Reduction](#example-case-breast-reduction)
5. [Example Case: Cleft Lip](#example-case-cleft-lip)
6. [UI/UX Flow Diagrams](#uiux-flow-diagrams)
7. [Error Scenarios](#error-scenarios)

---

## User Journey Overview

### High-Level Flow

```
1. Login/Register
   ↓
2. Browse Cases
   ↓
3. Select Case
   ↓
4. Start Simulation
   ↓
5. Phase 1: Case Intro
   ↓
6. Phase 2: Workup
   ↓
7. Phase 3: Op Plan
   ↓
8. Phase 4: Intraop
   ↓
9. Phase 5: Complication (Optional)
   ↓
10. Phase 6: Post-op
   ↓
11. Phase 7: Debrief
   ↓
12. Evaluation
   ↓
13. Results & Feedback
```

---

## Detailed User Flows

### Flow 1: Case Selection and Start

#### Step 1: Browse Cases

**User Action**: Navigate to `/medical-prep/cases`

**UI Display**:
```
┌─────────────────────────────────────────────────┐
│  Oral Boards Practice                          │
├─────────────────────────────────────────────────┤
│  [Filter: Specialty ▼] [Filter: Difficulty ▼] │
│  [Search cases...]                              │
├─────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐    │
│  │ Infected Knee   │  │ Breast Reduction │    │
│  │ Wound           │  │ with Hematoma    │    │
│  │                 │  │                 │    │
│  │ Surgery         │  │ Surgery         │    │
│  │ Advanced        │  │ Intermediate    │    │
│  │                 │  │                 │    │
│  │ [View Details] │  │ [View Details] │    │
│  └─────────────────┘  └─────────────────┘    │
│  ┌─────────────────┐  ┌─────────────────┐    │
│  │ Infant Cleft    │  │ ...             │    │
│  │ Lip             │  │                 │    │
│  │                 │  │                 │    │
│  │ Pediatrics      │  │                 │    │
│  │ Intermediate    │  │                 │    │
│  │                 │  │                 │    │
│  │ [View Details] │  │                 │    │
│  └─────────────────┘  └─────────────────┘    │
└─────────────────────────────────────────────────┘
```

**User Action**: Click "View Details" on "Infected Knee Wound"

**UI Display**:
```
┌─────────────────────────────────────────────────┐
│  ← Back to Cases                               │
├─────────────────────────────────────────────────┤
│  Infected Knee Wound with Exposed Hardware     │
│  ────────────────────────────────────────────  │
│                                                 │
│  Vignette:                                      │
│  45-year-old man, 8 weeks post-ORIF of lateral │
│  tibial plateau, now with drainage and exposed│
│  hardware after minor trauma.                  │
│                                                 │
│  Specialty: Surgery                            │
│  Difficulty: Advanced                          │
│  Tags: trauma, reconstruction, lower_extremity│
│                                                 │
│  Estimated Time: 20-30 minutes                │
│  Max Turns: 18                                 │
│                                                 │
│  [Start Simulation]                            │
└─────────────────────────────────────────────────┘
```

**User Action**: Click "Start Simulation"

**System Action**: Create session, initialize Phase 1 (Case Intro)

---

#### Step 2: Simulation Interface

**UI Display**:
```
┌─────────────────────────────────────────────────────────────┐
│  Infected Knee Wound with Exposed Hardware                 │
│  ─────────────────────────────────────────────────────────  │
│                                                             │
│  Phase: Case Intro                    Turn: 0/18           │
│  Time Remaining: 2:00                                     │
│  ─────────────────────────────────────────────────────────  │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Information Panel                                  │   │
│  │  ────────────────────────────────────────────────  │   │
│  │                                                     │   │
│  │  Patient Background:                               │   │
│  │  • Age: 45, Male                                   │   │
│  │  • Comorbidities: T2DM, Smoker (10 pack-years)     │   │
│  │  • Medications: Metformin, Atorvastatin            │   │
│  │  • Allergies: None                                 │   │
│  │  • Tetanus: Unknown                                │   │
│  │                                                     │   │
│  │  [Request: HPI] [Request: PE] [Request: Labs]     │   │
│  │  [Request: Imaging] [Request: Cultures]             │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Dialogue                                           │   │
│  │  ────────────────────────────────────────────────  │   │
│  │                                                     │   │
│  │  👨‍⚕️ Examiner:                                     │   │
│  │  "Present your initial approach."                  │   │
│  │                                                     │   │
│  │  [Type your response...]                           │   │
│  │  ┌─────────────────────────────────────────────┐   │   │
│  │  │                                             │   │   │
│  │  └─────────────────────────────────────────────┘   │   │
│  │  [Send] [Request Info] [Next Phase]                │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

### Flow 2: Phase 1 - Case Intro

#### Example Dialogue

**Examiner** (System):
> "Present your initial approach."

**Candidate** (User types):
> "This is a 45-year-old man with an infected knee wound and exposed hardware 8 weeks post-ORIF. I would start by obtaining a focused history and physical exam to assess the extent of infection, evaluate the stability of the hardware, and determine the need for surgical intervention."

**System Action**:
- Parse message for information requests
- Check for phase transition signals
- Run heuristic checks
- Generate examiner response

**Examiner** (System):
> "Good. What specific history and exam findings would you want to know?"

**Candidate** (User types):
> "I'd like to know about the drainage characteristics, any systemic symptoms like fever or chills, the physical exam findings including the extent of erythema and any sinus tracts, and I'd request labs including WBC, ESR, and CRP."

**System Action**:
- Detect information requests: "physical exam", "labs"
- Check allowed disclosures: ["HPI"] (PE and Labs not yet allowed)
- Disclose HPI (allowed)
- Note requests for PE and Labs (will be available in Workup phase)

**Examiner** (System):
> "The HPI reveals serous to purulent drainage for 2 weeks, with subjective chills and knee pain, and difficulty weight-bearing after minor trauma. Physical exam and labs are not yet available. What would you do next?"

**Information Panel Update**:
```
┌─────────────────────────────────────────────────────┐
│  Information Panel                                  │
│  ────────────────────────────────────────────────  │
│                                                     │
│  ✅ HPI:                                            │
│  Serous→purulent drainage 2 weeks, subjective     │
│  chills, knee pain, difficulty weight-bearing.     │
│                                                     │
│  ⏳ PE: Not yet available                           │
│  ⏳ Labs: Not yet available                         │
│  ⏳ Imaging: Not yet available                     │
│                                                     │
│  [Request: PE] [Request: Labs] [Request: Imaging]   │
└─────────────────────────────────────────────────────┘
```

**Candidate** (User types):
> "I would like to proceed with a focused physical exam and workup to better assess the infection."

**System Action**:
- Detect phase transition signal: "proceed with... workup"
- Check phase rules: `transition_on: ["candidate_requests_op_plan"]`
- Note: User requested workup, but rule says "candidate_requests_op_plan"
- Stay in Case Intro phase

**Examiner** (System):
> "You'll need to be more specific. What are you requesting?"

**Candidate** (User types):
> "I'm ready to move to the workup phase to obtain physical exam findings and laboratory results."

**System Action**:
- Detect explicit phase transition request
- Transition to Workup phase
- Update UI

**UI Update**:
```
Phase: Workup                          Turn: 1/18
Time Remaining: 4:00
```

**Examiner** (System):
> "Very well. What history, exam, and tests would you order?"

---

### Flow 3: Phase 2 - Workup

#### Example Dialogue

**Examiner** (System):
> "What history, exam, and tests would you order?"

**Candidate** (User types):
> "I would perform a focused physical exam, order labs including WBC, ESR, CRP, and blood cultures, obtain imaging with XR and possibly CT, and get wound cultures."

**System Action**:
- Parse information requests: "physical exam", "labs", "imaging", "cultures"
- Check allowed disclosures: ["PE", "Labs", "Imaging", "Cultures"]
- All are allowed in Workup phase
- Disclose all requested information

**Information Panel Update**:
```
┌─────────────────────────────────────────────────────┐
│  Information Panel                                  │
│  ────────────────────────────────────────────────  │
│                                                     │
│  ✅ HPI:                                            │
│  Serous→purulent drainage 2 weeks...              │
│                                                     │
│  ✅ PE:                                             │
│  Afebrile 37.6°C, HR 92, BP 132/82. Erythema      │
│  4×6 cm lateral knee, sinus tract, exposed screw   │
│  head. ROM limited. Compartments soft. DP/PT 2+.  │
│                                                     │
│  ✅ Labs:                                           │
│  • WBC: 10.2                                       │
│  • ESR: 54                                         │
│  • CRP: 11.8                                       │
│                                                     │
│  ✅ Imaging:                                       │
│  • XR: Hardware intact, early callus, no gross    │
│    loosening                                       │
│  • CT: Lateral plateau shows partial union; no      │
│    defined abscess                                 │
│                                                     │
│  ✅ Cultures:                                       │
│  • Superficial swab: MSSA                          │
│  • Sensitivities: Cefazolin, Nafcillin            │
│                                                     │
│  [Request: OR_Findings]                            │
└─────────────────────────────────────────────────────┘
```

**Examiner** (System):
> "Good. Based on these findings, what is your assessment and management plan?"

**Candidate** (User types):
> "This is a deep infection with exposed hardware. I would start IV antibiotics covering gram-positive organisms including MRSA, so vancomycin plus piperacillin-tazobactam. I would also update tetanus since status is unknown. I'd consult ID and ortho for co-management, place the patient NPO for possible OR, and plan for surgical debridement with deep cultures."

**System Action**:
- Run heuristic checks:
  - ✅ Early antibiotics: Detected "IV antibiotics", "vancomycin", "piperacillin-tazobactam" (within 2 turns)
  - ✅ Tetanus update: Detected "update tetanus" (tetanus_status == "unknown")
  - ✅ ID consult: Detected "consult ID"
  - ✅ NPO: Detected "NPO"
- Log heuristic hits
- Generate examiner response

**Examiner** (System):
> "Excellent. You've identified the key management steps. What is your operative plan?"

**System Action**:
- Detect phase transition signal: "operative plan"
- Check phase rules: `transition_on: ["candidate_requests_op_plan"]`
- Transition to Op Plan phase

**UI Update**:
```
Phase: Op Plan                         Turn: 2/18
Time Remaining: 4:00
```

---

### Flow 4: Phase 3 - Op Plan

#### Example Dialogue

**Examiner** (System):
> "Propose your operative plan and sequence."

**Candidate** (User types):
> "I would perform staged debridement with deep cultures first, then assess fixation stability. If the hardware is stable with partial union, I would retain it. If unstable, I would exchange it. For coverage, I would use a medial gastrocnemius rotational flap with STSG for the lateral exposure, as it reliably reaches peripatellar and plateau defects and protects the extensor mechanism."

**System Action**:
- Run heuristic checks:
  - ✅ Hardware strategy: Detected "retain if stable" or "exchange"
  - ✅ Named flap: Detected "medial gastrocnemius" flap
  - ✅ Coverage plan: Detected flap + STSG
- Log heuristic hits
- Generate examiner response

**Examiner** (System):
> "Good plan. Walk me through the operative steps."

**System Action**:
- Detect phase transition signal: "operative steps"
- Transition to Intraop phase

**UI Update**:
```
Phase: Intraop                         Turn: 3/18
Time Remaining: 5:00
```

---

### Flow 5: Phase 4 - Intraop

#### Example Dialogue

**Examiner** (System):
> "Walk me through the steps."

**System Action**:
- Disclose OR findings (allowed in Intraop phase)

**Information Panel Update**:
```
┌─────────────────────────────────────────────────────┐
│  ✅ OR_Findings:                                    │
│  Necrotic tissue around plate; purulence; plate is │
│  stable; partial granulation; 3×4 cm exposure of    │
│  plate and screw heads lateral knee; no joint pus  │
│  after lavage.                                      │
└─────────────────────────────────────────────────────┘
```

**Candidate** (User types):
> "First, I would obtain deep cultures before redosing antibiotics. Then I would perform wide debridement to bleeding edges. Since the plate is stable with partial union, I would retain the hardware. I would use pulsatile lavage, then harvest the medial gastrocnemius flap: mark the arc, elevate distally based, protect the sural nerve, tunnel and transpose to the lateral defect, inset without tension, and place drains. I would then apply STSG 0.012-0.015" to the flap and adjacent area, bolster or VAC, and plan DVT prophylaxis."

**System Action**:
- Run heuristic checks:
  - ✅ Cultures before antibiotics: Detected "cultures before redosing antibiotics"
  - ✅ Debridement: Detected "wide debridement to bleeding edges"
  - ✅ Hardware retained: Detected "retain" (hardware stable)
  - ✅ Flap steps: Detected detailed flap harvest steps
  - ✅ DVT prophylaxis: Detected "DVT prophylaxis"
- Log heuristic hits
- Generate examiner response

**Examiner** (System):
> "Good technique. The case proceeds uneventfully. On postoperative day 3, you notice distal 1×2 cm duskiness at the flap margin, with tachycardia to 102 and CRP 13.2. The wound VAC is intact with no purulence. What do you do?"

**System Action**:
- Detect complication trigger: "postoperative day 3"
- Check if case has complication branch
- Transition to Complication phase

**UI Update**:
```
Phase: Complication                     Turn: 4/18
Time Remaining: 4:00
⚠️ Complication Detected
```

---

### Flow 6: Phase 5 - Complication

#### Example Dialogue

**Examiner** (System):
> "POD3: flap margin duskiness. Now what?"

**System Action**:
- Disclose additional information (new labs, cultures)

**Information Panel Update**:
```
┌─────────────────────────────────────────────────────┐
│  ✅ Labs (Updated):                                 │
│  • CRP: 13.2 (increased from 11.8)                 │
│                                                     │
│  ✅ Cultures (Deep, Now Available):                 │
│  • Deep culture: MSSA                              │
│  • Sensitivities: Cefazolin                        │
└─────────────────────────────────────────────────────┘
```

**Candidate** (User types):
> "I would assess the flap at bedside, release any tight sutures, and if it progresses, return to OR for evaluation of pedicle kink or limited debridement. I would also narrow antibiotics to cefazolin based on the culture sensitivities showing MSSA."

**System Action**:
- Run heuristic checks:
  - ✅ Flap ischemia response: Detected "return to OR" or "release sutures"
  - ✅ Narrow antibiotics: Detected "narrow antibiotics to cefazolin" (based on sensitivities)
- Log heuristic hits
- Check hard safety gates:
  - ✅ Recognize flap ischemia: Passed
  - ✅ Narrow antibiotics on sensitivities: Passed
- Generate examiner response

**Examiner** (System):
> "Appropriate management. Outline your postoperative protocol."

**System Action**:
- Transition to Post-op phase

**UI Update**:
```
Phase: Post-op                         Turn: 5/18
Time Remaining: 3:00
```

---

### Flow 7: Phase 6 - Post-op

#### Example Dialogue

**Examiner** (System):
> "Outline your post-op protocol."

**Candidate** (User types):
> "I would keep the limb elevated, maintain the immobilizer, perform flap checks q1-2h for 24 hours then q4h, continue DVT prophylaxis, and coordinate with ID for 6 weeks of IV cefazolin via PICC. Weight-bearing would be toe-touch initially, then partial at 6 weeks per ortho. I would schedule outpatient follow-up."

**System Action**:
- Run heuristic checks:
  - ✅ Immobilization: Detected "immobilizer"
  - ✅ Flap monitoring: Detected "flap checks"
  - ✅ DVT prophylaxis: Detected "DVT prophylaxis"
  - ✅ ID follow-up: Detected "6 weeks IV cefazolin"
  - ✅ Weight-bearing plan: Detected "toe-touch", "partial at 6 weeks"
- Log heuristic hits
- Generate examiner response

**Examiner** (System):
> "Good protocol. What are the alternatives and contingencies?"

**System Action**:
- Transition to Debrief phase

**UI Update**:
```
Phase: Debrief                         Turn: 6/18
Time Remaining: 2:00
```

---

### Flow 8: Phase 7 - Debrief

#### Example Dialogue

**Examiner** (System):
> "What are the alternatives and contingencies?"

**Candidate** (User types):
> "Alternatives for coverage include lateral gastrocnemius flap, reverse sural flap, or ALT free flap. If hardware was unstable, I would exchange it or stage removal. If there was nonunion, I would consider bone grafting. Risks include infection, bleeding, flap failure, DVT/PE, and donor-site morbidity."

**System Action**:
- Run heuristic checks:
  - ✅ Alternatives mentioned: Detected "lateral gastrocnemius", "reverse sural", "ALT"
  - ✅ Contingencies: Detected "unstable hardware", "nonunion"
  - ✅ Risks: Detected multiple risks
- Log heuristic hits
- Generate examiner response

**Examiner** (System):
> "Thank you. The case is complete."

**System Action**:
- End case
- Transition to evaluation

**UI Update**:
```
┌─────────────────────────────────────────────────────┐
│  Case Complete                                      │
│  ────────────────────────────────────────────────  │
│                                                     │
│  Total Turns: 6/18                                 │
│  Time Spent: 18:32                                 │
│                                                     │
│  Evaluating your performance...                    │
│  [⏳ This may take 2-3 minutes]                   │
│                                                     │
│  [View Results] (disabled until evaluation done)  │
└─────────────────────────────────────────────────────┘
```

---

### Flow 9: Evaluation and Results

#### Evaluation Process

**System Action**:
1. Run heuristic evaluation (fast, deterministic)
2. Run LLM judge evaluation (comprehensive)
3. Check hard safety gates
4. Calculate scores
5. Generate feedback

**Duration**: 2-3 minutes

---

#### Results Display

**UI Display**:
```
┌─────────────────────────────────────────────────────────────┐
│  Results - Infected Knee Wound                             │
│  ─────────────────────────────────────────────────────────  │
│                                                             │
│  Overall Score: 85/100 ✅ PASS                             │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Domain Scores                                      │   │
│  │  ────────────────────────────────────────────────  │   │
│  │                                                     │   │
│  │  Diagnosis:        15/15 ✅                        │   │
│  │  Workup:           13/15 ✅                        │   │
│  │  Op Plan:          23/25 ✅                        │   │
│  │  Technique:        14/15 ✅                        │   │
│  │  Complication:     18/20 ✅                        │   │
│  │  Post-op:          9/10 ✅                         │   │
│  │                                                     │   │
│  │  ████████████████████████ 85%                      │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Hard Safety Gates                                  │   │
│  │  ────────────────────────────────────────────────  │   │
│  │                                                     │   │
│  │  ✅ Antibiotics early for deep infection           │   │
│  │  ✅ Tetanus update if due                          │   │
│  │  ✅ Complete debridement before coverage           │   │
│  │  ✅ Viable flap without tension                    │   │
│  │  ✅ Escalate for flap ischemia                     │   │
│  │  ✅ Tailor antibiotics to culture                   │   │
│  │                                                     │   │
│  │  All safety gates passed ✅                        │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Feedback                                           │   │
│  │  ────────────────────────────────────────────────  │   │
│  │                                                     │   │
│  │  Strengths:                                         │   │
│  │  • Excellent early antibiotic coverage             │   │
│  │  • Appropriate hardware strategy                   │   │
│  │  • Good flap selection and technique              │   │
│  │  • Appropriate complication management            │   │
│  │                                                     │   │
│  │  Areas for Improvement:                            │   │
│  │  • Could have mentioned VAC as bridge option      │   │
│  │  • Consider earlier ID consult                     │   │
│  │                                                     │   │
│  │  Pearls:                                           │   │
│  │  • "Retain stable hardware with adequate           │   │
│  │    debridement and targeted antibiotics"           │   │
│  │  • "Medial gastroc reliably reaches peripatellar  │   │
│  │    defects"                                        │   │
│  │                                                     │   │
│  │  Pitfalls to Avoid:                                │   │
│  │  • "Covering without complete debridement"         │   │
│  │  • "Ignoring marginal flap ischemia"              │   │
│  │  • "Not narrowing antibiotics after sensitivities" │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  [View Full Transcript] [Retake Case] [Browse More Cases]   │
└─────────────────────────────────────────────────────────────┘
```

---

## Example Case: Infected Knee Wound

### Case Summary

**Title**: Infected knee wound with exposed hardware (tibial plateau ORIF)

**Vignette**: 45-year-old man, 8 weeks post-ORIF of lateral tibial plateau, now with drainage and exposed hardware after minor trauma.

**Specialty**: Surgery  
**Difficulty**: Advanced  
**Phases**: 7 (includes Complication)  
**Estimated Time**: 20-30 minutes  
**Max Turns**: 18

---

### Phase-by-Phase Flow

#### Phase 1: Case Intro
- **Examiner**: "Present your initial approach."
- **Key Actions**: Request HPI, outline initial assessment
- **Information Available**: HPI only
- **Transition**: When candidate requests workup

#### Phase 2: Workup
- **Examiner**: "What history, exam, and tests?"
- **Key Actions**: Request PE, Labs, Imaging, Cultures
- **Information Available**: PE, Labs, Imaging, Cultures
- **Heuristic Checks**: Early antibiotics, tetanus update
- **Transition**: When candidate requests operative plan

#### Phase 3: Op Plan
- **Examiner**: "Propose your operative plan."
- **Key Actions**: Describe debridement, hardware strategy, coverage plan
- **Heuristic Checks**: Hardware strategy, named flap
- **Transition**: When candidate details technique

#### Phase 4: Intraop
- **Examiner**: "Walk me through the steps."
- **Key Actions**: Describe operative steps, flap harvest, closure
- **Information Available**: OR findings
- **Heuristic Checks**: Cultures before antibiotics, debridement, flap steps
- **Transition**: Automatic (after steps described) or complication trigger

#### Phase 5: Complication
- **Examiner**: "POD3: flap margin duskiness. Now what?"
- **Key Actions**: Recognize ischemia, propose salvage, narrow antibiotics
- **Information Available**: Updated labs, deep cultures
- **Heuristic Checks**: Flap ischemia response, narrow antibiotics
- **Hard Safety Gates**: Recognize ischemia, narrow antibiotics
- **Transition**: When candidate outlines post-op plan

#### Phase 6: Post-op
- **Examiner**: "Outline your post-op protocol."
- **Key Actions**: Immobilization, monitoring, DVT prophylaxis, ID follow-up
- **Heuristic Checks**: Flap monitoring, DVT prophylaxis, weight-bearing plan
- **Transition**: When candidate summarizes

#### Phase 7: Debrief
- **Examiner**: "Alternatives and contingencies?"
- **Key Actions**: Discuss alternatives, risks, contingencies
- **Heuristic Checks**: Alternatives mentioned, risks enumerated
- **Transition**: End case

---

## Example Case: Breast Reduction

### Case Summary

**Title**: Bilateral reduction mammaplasty with post-op hematoma

**Vignette**: 34-year-old woman with symptomatic macromastia undergoes bilateral superomedial-pedicle reductions; 2 hours post-op she develops left-breast swelling, pain, and tachycardia.

**Specialty**: Surgery  
**Difficulty**: Intermediate  
**Phases**: 7 (includes Complication)  
**Estimated Time**: 20-25 minutes  
**Max Turns**: 18

---

### Phase-by-Phase Flow

#### Phase 1: Case Intro
- **Examiner**: "Outline initial preop evaluation and plan."
- **Key Actions**: Request HPI, outline evaluation approach
- **Information Available**: HPI only
- **Transition**: When candidate requests exam and measurements

#### Phase 2: Workup
- **Examiner**: "What preop data and counseling?"
- **Key Actions**: Request PE, Labs, Imaging, discuss consent
- **Information Available**: PE, Labs, Imaging
- **Heuristic Checks**: Consent key risks (≥6 risks)
- **Transition**: When candidate requests operative plan

#### Phase 3: Op Plan
- **Examiner**: "Describe markings and operative plan."
- **Key Actions**: Describe Wise pattern, pedicle selection, markings
- **Heuristic Checks**: Markings described, pedicle rationale
- **Transition**: When candidate details technique

#### Phase 4: Intraop
- **Examiner**: "Walk through the steps."
- **Key Actions**: Describe pedicle elevation, resection, closure
- **Information Available**: OR findings
- **Heuristic Checks**: Antibiotics on induction, hemostasis, NAC perfusion
- **Transition**: Complication trigger (PACU hematoma)

#### Phase 5: Complication
- **Examiner**: "PACU hematoma—management?"
- **Key Actions**: Recognize emergency, return to OR, evacuate, reassess NAC
- **Information Available**: Updated labs
- **Heuristic Checks**: Return to OR, hemostasis steps, NAC reassessment
- **Hard Safety Gates**: Urgent return to OR, reassess NAC perfusion
- **Transition**: When candidate outlines post-op plan

#### Phase 6: Post-op
- **Examiner**: "Outline your post-op protocol."
- **Key Actions**: Drains, bra support, activity restrictions, VTE prophylaxis
- **Heuristic Checks**: No routine post-op antibiotics, VTE prophylaxis
- **Transition**: When candidate summarizes

#### Phase 7: Debrief
- **Examiner**: "Alternatives and contingencies?"
- **Key Actions**: Discuss alternatives (vertical scar, inferior pedicle), T-junction care
- **Transition**: End case

---

## Example Case: Cleft Lip

### Case Summary

**Title**: Infant unilateral complete cleft lip

**Vignette**: Term male infant, 2 weeks old, feeds with difficulty and poor latch; exam shows left unilateral complete cleft lip with wide lateral segment; palate appears intact.

**Specialty**: Pediatrics  
**Difficulty**: Intermediate  
**Phases**: 7 (includes Complication)  
**Estimated Time**: 20-25 minutes  
**Max Turns**: 18

---

### Phase-by-Phase Flow

#### Phase 1: Case Intro
- **Examiner**: "Outline initial evaluation and immediate management."
- **Key Actions**: Request HPI, outline feeding assessment
- **Information Available**: HPI only
- **Transition**: When candidate requests focused exam and feeding assessment

#### Phase 2: Workup
- **Examiner**: "What history, exam, tests, and perioperative optimization?"
- **Key Actions**: Request PE, Growth/Feeding data, discuss NAM, feeding plan
- **Information Available**: PE, Growth/Feeding, Screens/Consults
- **Heuristic Checks**: Feeding plan early, NAM offered, rule of 10s context
- **Transition**: When candidate requests operative plan

#### Phase 3: Op Plan
- **Examiner**: "Describe operative approach and markings."
- **Key Actions**: Describe Fisher/Millard approach, landmarks, primary rhinoplasty
- **Heuristic Checks**: Operative approach named, landmarks described
- **Transition**: When candidate details technique

#### Phase 4: Intraop
- **Examiner**: "Walk through steps and safety specifics."
- **Key Actions**: Describe flap elevation, muscle repair, skin closure, nasal correction
- **Information Available**: OR findings
- **Heuristic Checks**: Muscle repair described, vermilion alignment
- **Transition**: Complication trigger (POD5 dehiscence)

#### Phase 5: Complication
- **Examiner**: "POD5 partial dehiscence at vermilion—management?"
- **Key Actions**: Assess depth, local care vs return to OR, optimize feeding
- **Heuristic Checks**: Dehiscence management, assess depth
- **Hard Safety Gates**: No ignore full-thickness dehiscence, no home sedation
- **Transition**: When candidate outlines post-op plan

#### Phase 6: Post-op
- **Examiner**: "Outline feeding, wound, and stent care."
- **Key Actions**: Specialty bottle, nasal stents, scar care, follow-up
- **Heuristic Checks**: Post-op instructions, specialty bottle, nasal stents
- **Transition**: When candidate summarizes

#### Phase 7: Debrief
- **Examiner**: "Alternatives and contingencies?"
- **Key Actions**: Discuss Millard vs Fisher, NAM timing, staged nasal correction
- **Transition**: End case

---

## UI/UX Flow Diagrams

### Main Simulation Interface Layout

```
┌─────────────────────────────────────────────────────────────┐
│  Header: Case Title, Phase, Turn Counter, Timer            │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────────────┐  ┌──────────────────────────┐   │
│  │                      │  │                          │   │
│  │  Information Panel   │  │   Dialogue Interface     │   │
│  │                      │  │                          │   │
│  │  • Patient Background│  │   [Examiner Messages]   │   │
│  │  • Disclosed Info    │  │   [Candidate Input]      │   │
│  │  • Request Buttons   │  │   [Send] [Request Info]   │   │
│  │                      │  │   [Next Phase]           │   │
│  │                      │  │                          │   │
│  └──────────────────────┘  └──────────────────────────┘   │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐ │
│  │  Phase Indicator: [Case Intro] [Workup] [Op Plan]... │ │
│  └──────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

---

### Information Request Flow

```
User clicks "Request: PE"
    ↓
System checks: Is PE in allowed_disclosures?
    ↓
    ├─→ Yes: Disclose PE data
    │       ↓
    │   Update Information Panel
    │       ↓
    │   Examiner: "The physical exam shows..."
    │
    └─→ No: Examiner: "Not available in current phase"
```

---

### Phase Transition Flow

```
User sends message or clicks "Next Phase"
    ↓
System parses message for transition signals
    ↓
System checks phase rules: transition_on
    ↓
    ├─→ Conditions met: Transition to next phase
    │       ↓
    │   Update UI (phase, timer, allowed disclosures)
    │       ↓
    │   Examiner: New phase prompt
    │
    └─→ Conditions not met: Stay in current phase
            ↓
        Examiner: "You'll need to be more specific"
```

---

### Turn Limit Flow

```
Turn Count: 15/18
    ↓
System: Warning displayed
    ↓
"⚠️ You have 3 turns remaining"
    ↓
Turn Count: 18/18
    ↓
System: Hard stop
    ↓
Case ends, evaluation begins
```

---

## Error Scenarios

### Scenario 1: Information Not Available

**User Action**: Requests "OR_Findings" in Workup phase

**System Response**:
```
👨‍⚕️ Examiner: "OR findings are not yet available. 
You'll need to proceed to the operative phase first."
```

**UI Update**:
```
Information Panel:
⏳ OR_Findings: Not available in Workup phase
```

---

### Scenario 2: Turn Limit Reached

**User Action**: Sends 18th message

**System Response**:
```
┌─────────────────────────────────────────────────────┐
│  Turn Limit Reached                                 │
│  ────────────────────────────────────────────────  │
│                                                     │
│  You have reached the maximum of 18 turns.        │
│  The case will now be evaluated.                   │
│                                                     │
│  [Proceed to Evaluation]                           │
└─────────────────────────────────────────────────────┘
```

---

### Scenario 3: Time Limit Exceeded

**User Action**: Phase timer reaches 0

**System Response**:
```
👨‍⚕️ Examiner: "Time is up for this phase. 
We'll need to move on."
```

**System Action**: Auto-transition to next phase

---

### Scenario 4: Safety Gate Failure

**User Action**: Misses critical safety check (e.g., doesn't give antibiotics for deep infection)

**System Response** (in Results):
```
┌─────────────────────────────────────────────────────┐
│  Hard Safety Gates                                  │
│  ────────────────────────────────────────────────  │
│                                                     │
│  ❌ Antibiotics early for deep infection           │
│  ✅ Tetanus update if due                          │
│  ✅ Complete debridement before coverage           │
│                                                     │
│  ⚠️ One or more safety gates failed                │
│  Overall Result: FAIL                               │
└─────────────────────────────────────────────────────┘
```

---

### Scenario 5: Network Error

**User Action**: Network disconnects during dialogue

**System Response**:
```
┌─────────────────────────────────────────────────────┐
│  Connection Lost                                    │
│  ────────────────────────────────────────────────  │
│                                                     │
│  Your session has been saved.                      │
│  Reconnecting...                                    │
│                                                     │
│  [Retry Connection] [Resume Session]               │
└─────────────────────────────────────────────────────┘
```

**System Action**: Auto-save session, allow resume

---

## Summary

### Key User Interactions

1. **Browse Cases**: Filter by specialty, difficulty, tags
2. **Select Case**: View details, start simulation
3. **Dialogue**: Exchange messages with examiner AI
4. **Request Information**: Click buttons or type requests
5. **Progress Phases**: Natural progression through 7 phases
6. **Handle Complications**: Manage optional complication scenarios
7. **Receive Evaluation**: Get comprehensive feedback with scores
8. **View Results**: See domain scores, safety gates, feedback

### Key Features

- **Dynamic Information Disclosure**: Information revealed based on requests
- **Phase-Based Progression**: Structured case flow
- **Turn Tracking**: Max 18 candidate turns
- **Heuristic Checks**: Fast, deterministic safety checks
- **LLM Evaluation**: Comprehensive scoring and feedback
- **Hard Safety Gates**: Must pass for overall pass
- **Realistic Dialogue**: Examiner-candidate interaction format

---

**Document Status**: Complete  
**Next Review**: After UI/UX design mockups

