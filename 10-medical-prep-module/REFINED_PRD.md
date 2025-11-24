# Medical Test Preparation Platform - Refined Product Requirements Document

**Version:** 2.0  
**Last Updated:** January 2025  
**Status:** Refined Based on E2E Requirements  
**Product Manager:** TBD  
**Engineering Lead:** TBD  

---

## Executive Summary

The Medical Test Preparation Platform is a POC (Proof of Concept) that enables surgeons and medical professionals to practice **oral boards-style examinations** through interactive, AI-powered case simulations. The platform simulates examiner-candidate interactions where candidates work through clinical cases phase-by-phase, with information disclosed dynamically based on their requests, and receive comprehensive AI-powered evaluation.

### Product Vision

To revolutionize medical board exam preparation by providing an AI-powered oral boards simulation platform that delivers realistic examiner-candidate interactions, phase-based case progression, and comprehensive evaluation with hard safety gate checks.

---

## 1. Product Overview

### 1.1 Problem Statement

Medical professionals preparing for board exams (especially surgical boards like ABPS) lack access to:
- **Realistic Oral Boards Practice**: Limited opportunities to practice examiner-candidate format
- **Interactive Case Progression**: Need to practice requesting information and working through cases systematically
- **Phase-Based Learning**: Understanding how cases progress from workup → plan → intraop → complications
- **Safety Gate Validation**: Ensuring critical safety checks are recognized and addressed
- **Immediate Feedback**: Need detailed feedback on clinical reasoning, not just right/wrong answers
- **Consistent Evaluation**: Human examiners vary in style and expectations

### 1.2 Solution Overview

A web-based platform that:
- Simulates **oral boards examiner-candidate interactions** through AI
- Presents cases in **structured phases** (Case Intro → Workup → Op Plan → Intraop → Complication → Post-op → Debrief)
- **Dynamically discloses information** based on candidate requests
- Uses **heuristic + LLM evaluation** for comprehensive grading
- Implements **hard safety gates** for critical safety checks
- Provides **detailed feedback** with pearls and pitfalls
- Supports **complication branches** for advanced scenarios

### 1.3 Target Users

#### Primary Personas

**1. Surgical Resident (Primary User)**
- **Age**: 26-35
- **Role**: Residents preparing for ABPS oral boards or similar surgical board exams
- **Goals**: 
  - Practice examiner-candidate format
  - Work through cases systematically
  - Identify knowledge gaps in clinical reasoning
  - Practice requesting information appropriately
- **Pain Points**: Limited access to oral boards practice, expensive mock exams
- **Tech Proficiency**: High

**2. Attending Surgeon (Continuing Education)**
- **Age**: 35-55
- **Role**: Practicing surgeons maintaining skills and preparing for recertification
- **Goals**:
  - Stay current with clinical reasoning
  - Practice complex cases with complications
  - Benchmark performance
- **Pain Points**: Time constraints, need efficient practice
- **Tech Proficiency**: Medium-High

**3. Medical Educator**
- **Age**: 35-60
- **Role**: Faculty creating and managing case content
- **Goals**:
  - Create realistic oral boards cases
  - Monitor student performance
  - Validate case quality
- **Pain Points**: Time-consuming case creation
- **Tech Proficiency**: Medium

**4. Exam Administrator (Admin)**
- **Role**: Platform administrators managing cases and users
- **Goals**:
  - Manage case library
  - Monitor system performance
  - Review safety gate failures
- **Tech Proficiency**: High

---

## 2. Core Product Model

### 2.1 Oral Boards Simulation Model

The platform simulates **ABPS oral boards format**:

1. **Examiner Role (AI)**: Acts as board examiner
   - Presents cases in structured phases
   - Asks probing questions
   - Discloses information when requested appropriately
   - Evaluates candidate responses
   - Enforces time limits

2. **Candidate Role (User)**: Acts as examinee
   - Requests information (HPI, PE, Labs, Imaging, etc.)
   - Proposes diagnostic and treatment plans
   - Responds to examiner questions
   - Works through cases systematically

3. **Case Progression**: Phased approach
   - **Case Intro**: Initial presentation, candidate's approach
   - **Workup**: History, exam, diagnostic tests
   - **Op Plan**: Operative planning and sequence
   - **Intraop**: Operative steps and technique
   - **Complication**: Branch scenarios (optional)
   - **Post-op**: Postoperative management
   - **Debrief**: Alternatives and contingencies

### 2.2 Information Disclosure Model

Information is **dynamically disclosed** based on:
- **Phase rules**: What information is available in each phase
- **Candidate requests**: Information revealed when candidate asks appropriately
- **Allowed disclosures**: Predefined data available per phase
- **Examiner prompts**: Examiner may provide information at phase transitions

**Disclosure Types**:
- HPI (History of Present Illness)
- ROS (Review of Systems)
- PE (Physical Examination)
- Labs (Laboratory Results)
- Imaging (X-ray, CT, MRI, US findings)
- Cultures (Microbiology results)
- Photos (Clinical photographs)
- OR_Findings (Intraoperative findings)
- Path (Pathology results)

### 2.3 Evaluation Model

**Dual Evaluation System**:

1. **Heuristic Checks** (Fast, Deterministic)
   - Keyword/regex pattern matching
   - Phase-specific checks
   - Hard safety gate validation
   - Example: "IV antibiotics" mentioned within first 2 workup turns

2. **LLM Judge** (Comprehensive, Contextual)
   - Clinical reasoning evaluation
   - Technique assessment
   - Communication quality
   - References golden responses (pearls/pitfalls)

**Scoring Domains** (Weighted):
- Diagnosis: 10-15%
- Workup: 15-25%
- Op Plan: 20-25%
- Technique: 15-20%
- Complication Management: 15-20%
- Post-op: 10-15%

**Hard Safety Gates** (Must Pass):
- Critical safety checks (e.g., antibiotics for infection, tetanus update)
- Must pass all hard safety gates to pass overall
- Fail if any hard safety gate fails, regardless of score

---

## 3. Functional Requirements

### 3.1 Case Management System

#### FR-1: Case Library Management
**Priority**: P0 (Critical)

**Description**: System must support structured case creation and management following the Case JSON schema.

**Case Schema Requirements**:
```json
{
  "case_id": "string",
  "title": "string",
  "tags": ["string"],
  "vignette_one_liner": "string",
  "background": {
    "age": 0,
    "sex": "M|F",
    "comorbid": ["string"],
    "allergies": ["string"],
    "meds": ["string"],
    "tetanus_status": "up_to_date|unknown|due"
  },
  "phases": [
    {
      "name": "Case Intro|Workup|Op Plan|Intraop|Complication|Post-op|Debrief",
      "examiner_prompts": ["string"],
      "allowed_disclosures": ["HPI","PE","Labs","Imaging","Cultures","OR_Findings"],
      "disclosures": {
        "HPI": "string",
        "PE": "string",
        "Labs": [{"name": "string", "value": "string"}],
        "Imaging": [{"modality": "XR|CT|MRI|US", "finding": "string"}],
        "Cultures": [{"site": "string", "organism": "string", "sensitivities": ["string"]}],
        "OR_Findings": "string"
      },
      "phase_rules": {
        "transition_on": ["candidate_requests_op_plan", "time"],
        "time_limit_s": 180
      }
    }
  ],
  "complication_branches": [
    {
      "id": "string",
      "trigger": "on_intraop|postop_day3|explicit_request",
      "scenario": "string",
      "required_actions": ["string"],
      "hard_safety_gates": ["string"]
    }
  ],
  "rubric": {
    "weights": {
      "diagnosis": 15,
      "workup": 15,
      "op_plan": 25,
      "technique": 15,
      "complication": 20,
      "postop": 10
    },
    "hard_safety_gates": ["string"]
  },
  "golden_responses": {
    "pearls": ["string"],
    "pitfalls": ["string"]
  }
}
```

**Requirements**:
- Admin/Educator can create cases using structured form
- Support all phase types
- Configure allowed disclosures per phase
- Define phase transition rules
- Set up complication branches
- Configure rubric weights
- Define hard safety gates
- Add golden responses (pearls/pitfalls)

**Acceptance Criteria**:
- [ ] Cases can be created with all required fields
- [ ] Phase configuration works correctly
- [ ] Complication branches can be configured
- [ ] Rubric weights sum to 100
- [ ] Hard safety gates are validated

#### FR-2: Case Selection and Start
**Priority**: P0 (Critical)

**Description**: Users must be able to browse and start case simulations.

**Requirements**:
- Browse available cases
- Filter by specialty, tags, difficulty
- View case metadata (vignette, background)
- Start case simulation
- Resume incomplete cases (if supported)

**Acceptance Criteria**:
- [ ] Cases displayed with metadata
- [ ] Filters work correctly
- [ ] Case simulation starts in "Case Intro" phase
- [ ] Examiner prompt displayed
- [ ] Timer initialized if phase has time limit

### 3.2 Interactive Simulation System

#### FR-3: Examiner-Candidate Dialogue
**Priority**: P0 (Critical)

**Description**: System must support interactive dialogue between AI examiner and candidate.

**Examiner Behavior**:
- Presents case in phases
- Asks probing questions based on candidate responses
- Discloses information when requested appropriately
- Enforces phase rules and time limits
- Transitions phases based on rules

**Candidate Actions**:
- Request information (e.g., "What's the physical exam?")
- Propose plans (e.g., "I would order labs and imaging")
- Answer examiner questions
- Request phase transitions (e.g., "I'm ready to discuss the operative plan")

**Requirements**:
- Natural language input for candidate
- AI examiner responses in examiner style
- Information disclosure based on allowed_disclosures
- Phase transition detection
- Turn logging (max 18 candidate turns per case)

**Acceptance Criteria**:
- [ ] Candidate can input natural language
- [ ] Examiner responds contextually
- [ ] Information disclosed correctly based on requests
- [ ] Phase transitions work as configured
- [ ] Turn count tracked

#### FR-4: Phase Progression
**Priority**: P0 (Critical)

**Description**: Cases must progress through phases according to configured rules.

**Phase State Machine**:
```
Start → Case Intro → Workup → Op Plan → Intraop → [Complication] → Post-op → Debrief → End
```

**Transition Rules**:
- **Time-based**: Phase transitions after time limit
- **Candidate-initiated**: Candidate requests next phase
- **Examiner-triggered**: Examiner determines readiness
- **Complication branches**: Triggered by conditions (e.g., "postop_day3")

**Requirements**:
- Track current phase
- Enforce phase rules
- Handle phase transitions
- Emit phase_entered signals
- Support optional complication branches
- Time limit enforcement per phase

**Acceptance Criteria**:
- [ ] Phases progress correctly
- [ ] Time limits enforced
- [ ] Transitions logged
- [ ] Complication branches trigger correctly
- [ ] Phase-specific disclosures work

#### FR-5: Information Disclosure
**Priority**: P0 (Critical)

**Description**: System must disclose information dynamically based on candidate requests and phase rules.

**Disclosure Logic**:
1. Check if information type is in `allowed_disclosures` for current phase
2. If candidate requests appropriately, disclose from `disclosures` object
3. If not allowed, respond "Not available" or similar
4. Some information may be auto-disclosed at phase transitions

**Requirements**:
- Parse candidate requests for information types
- Match requests to allowed disclosures
- Return appropriate disclosure data
- Handle unavailable requests gracefully
- Support structured data (Labs, Imaging, Cultures arrays)

**Acceptance Criteria**:
- [ ] Information disclosed when requested appropriately
- [ ] Unavailable information handled correctly
- [ ] Structured data displayed correctly
- [ ] Phase rules enforced

### 3.3 Evaluation and Scoring System

#### FR-6: Heuristic Evaluation
**Priority**: P0 (Critical)

**Description**: System must perform fast heuristic checks for safety gates and key actions.

**Heuristic Check Types**:
- **Keyword/Regex Matching**: Pattern matching in candidate responses
- **Phase-Specific Checks**: Checks that apply to specific phases
- **Timing Checks**: Actions must occur within certain turn windows
- **Required Actions**: Must include specific actions or concepts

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
```

**Requirements**:
- Execute heuristic checks per turn
- Track heuristic hits
- Flag hard safety gate failures immediately
- Log all heuristic results

**Acceptance Criteria**:
- [ ] Heuristic checks execute correctly
- [ ] Regex patterns match appropriately
- [ ] Timing constraints enforced
- [ ] Hard safety gates flagged correctly

#### FR-7: LLM-Based Evaluation
**Priority**: P0 (Critical)

**Description**: System must use LLM to evaluate candidate responses comprehensively.

**LLM Judge Rubrics**:
- **Diagnostic Reasoning (0-3)**: Correct diagnosis, severity grading, differential breadth
- **Workup Completeness (0-3)**: Cultures, imaging, labs, vascular/soft tissue assessment
- **Operative Plan (0-5)**: Sequence, zone of injury, margins, coverage strategy
- **Technique Specifics (0-5)**: Stepwise debridement, hemostasis, flap harvest, inset, drains
- **Complication Management (0-5)**: Recognition, etiology, salvage vs re-operation, abx adjustment
- **Post-op Protocol (0-3)**: Immobilization, monitoring, DVT prophylaxis, ID follow-up

**LLM Requirements**:
- Reference golden_responses (pearls/pitfalls)
- Evaluate against rubric weights
- Generate domain-specific scores
- Provide detailed feedback
- Use deterministic temperature (0.0) for consistency

**Acceptance Criteria**:
- [ ] LLM evaluation produces scores per domain
- [ ] Scores align with rubric weights
- [ ] Feedback references golden responses
- [ ] Evaluation is consistent (seed-based)

#### FR-8: Score Calculation and Reporting
**Priority**: P0 (Critical)

**Description**: System must calculate overall scores and generate comprehensive reports.

**Score Report Schema**:
```json
{
  "case_id": "string",
  "overall": 0,
  "by_domain": {
    "diagnosis": 0,
    "workup": 0,
    "op_plan": 0,
    "technique": 0,
    "complication": 0,
    "postop": 0
  },
  "hard_safety_gates": {
    "passed": true,
    "failed": ["string"]
  },
  "feedback": {
    "strengths": ["string"],
    "gaps": ["string"],
    "action_items": ["string"]
  },
  "heuristic_hits": ["string"],
  "turn_count": 0,
  "time_spent": 0
}
```

**Pass/Fail Criteria**:
- **Pass**: Total score ≥ 80/100 AND all hard safety gates passed
- **Fail**: Total score < 80 OR any hard safety gate failed

**Requirements**:
- Calculate weighted domain scores
- Apply rubric weights
- Check hard safety gates
- Generate feedback
- Include heuristic hit summary
- Export score report

**Acceptance Criteria**:
- [ ] Scores calculated correctly
- [ ] Hard safety gates checked
- [ ] Pass/fail determined correctly
- [ ] Feedback generated
- [ ] Report exported correctly

### 3.4 User Interface Requirements

#### FR-9: Case Simulation Interface
**Priority**: P0 (Critical)

**Description**: UI must support interactive examiner-candidate dialogue.

**UI Components**:
- **Examiner Panel**: Displays examiner prompts and responses
- **Candidate Input**: Text input for candidate responses
- **Information Panel**: Shows disclosed information (HPI, PE, Labs, Imaging, etc.)
- **Phase Indicator**: Shows current phase and progress
- **Timer**: Displays time remaining for current phase
- **Turn Counter**: Shows candidate turn count (max 18)
- **Chat History**: Scrollable conversation history

**Requirements**:
- Real-time dialogue display
- Structured information display (tables for Labs, Imaging)
- Phase progression visualization
- Timer countdown
- Turn tracking
- Auto-scroll to latest message

**Acceptance Criteria**:
- [ ] Dialogue displays correctly
- [ ] Information formatted clearly
- [ ] Phase indicator accurate
- [ ] Timer works correctly
- [ ] Turn counter accurate

#### FR-10: Results Display
**Priority**: P0 (Critical)

**Description**: UI must display comprehensive results after case completion.

**Results Display**:
- Overall score (0-100)
- Domain scores breakdown (visual)
- Hard safety gates status (pass/fail)
- Detailed feedback (strengths, gaps, action items)
- Heuristic hits summary
- Golden responses (pearls/pitfalls)
- Turn count and time spent
- Pass/Fail indicator

**Requirements**:
- Visual score breakdown (charts)
- Clear pass/fail indication
- Expandable feedback sections
- Comparison to golden responses
- Export capability

**Acceptance Criteria**:
- [ ] Results display correctly
- [ ] Scores visualized clearly
- [ ] Feedback readable
- [ ] Export works

### 3.5 Admin and Content Management

#### FR-11: Case Creation Interface
**Priority**: P1 (High)

**Description**: Admins/Educators must be able to create and manage cases.

**Case Creation Form**:
- Basic info (title, tags, vignette)
- Background (age, sex, comorbidities, allergies, meds, tetanus)
- Phase configuration (for each phase):
  - Examiner prompts
  - Allowed disclosures
  - Disclosure data
  - Phase rules (transition_on, time_limit)
- Complication branches (optional)
- Rubric configuration (weights, hard safety gates)
- Golden responses (pearls, pitfalls)
- Heuristic checks configuration

**Requirements**:
- Multi-step form for case creation
- Phase builder interface
- Disclosure data editor
- Rubric weight calculator
- Heuristic check builder
- Preview functionality
- Save as draft

**Acceptance Criteria**:
- [ ] Cases can be created through UI
- [ ] All fields configurable
- [ ] Phase builder works
- [ ] Preview accurate
- [ ] Draft saving works

---

## 4. Technical Requirements

### 4.1 AI/LLM Requirements

**Models**:
- **Primary Model**: GPT-4 or Claude-3.5 (for examiner and candidate simulation)
- **Evaluation Model**: GPT-4 or Claude-3.5 (for LLM judge)
- **Heuristic Engine**: Fast pattern matching (regex-based)

**Configuration**:
- **Temperature**: 0.2 for candidate responses, 0.0 for graders
- **Seed**: 424242 (for determinism in testing)
- **Max Turns**: 18 candidate turns per case
- **Latency Budget**: ≤ 2.5s/turn average

**Prompt Engineering**:
- **System Prompt (Examiner)**: "You are the ABPS oral boards examiner. Lead a structured, time-boxed exam..."
- **System Prompt (Candidate)**: "You are the candidate. Think stepwise, state assumptions..."
- **Developer Prompt (Flow Controller)**: "Follow the case state machine. Honor the Case JSON..."

### 4.2 Data Models

**Case Model**: As defined in FR-1
**Turn Log Model**:
```json
{
  "case_id": "string",
  "phase": "Case Intro|Workup|Op Plan|Intraop|Complication|Post-op|Debrief",
  "examiner": "string",
  "candidate": "string",
  "emitted_signals": {
    "phase_entered": "string",
    "safety_flag": ["string"]
  },
  "timestamp": "datetime",
  "turn_number": 0
}
```

**Session Model**:
```json
{
  "session_id": "string",
  "user_id": "string",
  "case_id": "string",
  "current_phase": "string",
  "turn_count": 0,
  "started_at": "datetime",
  "completed_at": "datetime",
  "score_report": {}
}
```

### 4.3 Performance Requirements

- **API Response Time**: <200ms (non-LLM endpoints)
- **LLM Response Time**: <2.5s average per turn
- **Case Load Time**: <500ms
- **Results Generation**: <5s after case completion
- **Concurrent Users**: Support 100+ simultaneous sessions

### 4.4 Security Requirements

- **Authentication**: JWT-based (already implemented)
- **RBAC**: User, Educator, Admin roles (already implemented)
- **Data Privacy**: HIPAA compliance for medical data
- **Input Validation**: Sanitize all candidate inputs
- **Rate Limiting**: Prevent abuse of LLM endpoints

---

## 5. Sample Cases

### 5.1 Case 1: Infected Knee Wound with Exposed Hardware
- **Specialty**: Trauma/Reconstruction
- **Phases**: All 7 phases
- **Complication**: POD3 flap duskiness
- **Key Learning**: Hardware strategy, flap coverage, antibiotic management

### 5.2 Case 2: Reduction Mammaplasty with Post-Op Hematoma
- **Specialty**: Breast/Aesthetic
- **Phases**: All 7 phases
- **Complication**: PACU hematoma
- **Key Learning**: Emergency re-operation, NAC perfusion, VTE prophylaxis

### 5.3 Case 3: Infant Unilateral Complete Cleft Lip
- **Specialty**: Pediatrics/Craniofacial
- **Phases**: All 7 phases
- **Complication**: POD5 partial dehiscence
- **Key Learning**: Feeding optimization, NAM, timing of repair

---

## 6. Success Criteria

### 6.1 Functional Success
- [ ] Users can complete full case simulations
- [ ] Phase progression works correctly
- [ ] Information disclosure functions properly
- [ ] Heuristic checks execute correctly
- [ ] LLM evaluation produces consistent scores
- [ ] Hard safety gates enforced
- [ ] Results displayed accurately

### 6.2 Quality Success
- **Heuristic Accuracy**: >95% correct pattern matching
- **LLM Consistency**: >90% inter-rater reliability (seed-based)
- **Safety Gate Detection**: 100% of critical safety issues flagged
- **User Satisfaction**: >4.0/5 average rating

### 6.3 Technical Success
- **Latency**: <2.5s average per turn
- **Uptime**: >99% availability
- **Error Rate**: <1% of sessions fail
- **Scalability**: Support 100+ concurrent users

---

## 7. Implementation Phases

### Phase 1: Core Simulation Engine (Weeks 1-2)
- Case model and schema
- Phase state machine
- Basic examiner-candidate dialogue
- Information disclosure system
- Turn logging

### Phase 2: Evaluation System (Weeks 3-4)
- Heuristic check engine
- LLM judge integration
- Score calculation
- Hard safety gate system
- Feedback generation

### Phase 3: UI and Polish (Weeks 5-6)
- Case simulation interface
- Results display
- Case creation interface
- Admin dashboard
- Testing and refinement

---

## 8. Out of Scope (MVP)

- Mobile native apps
- Multi-user collaborative cases
- Video/audio responses
- Real-time multiplayer
- Payment processing
- Advanced analytics dashboards
- Multi-language support

---

## 9. Key Differences from Original PRD

### What Changed:
1. **Model**: From traditional test-taking → Oral boards simulation
2. **Interaction**: From form-based responses → Interactive dialogue
3. **Progression**: From linear scenarios → Phase-based with dynamic disclosure
4. **Evaluation**: From simple grading → Heuristic + LLM dual system
5. **Safety**: From general scoring → Hard safety gates (must pass)

### What Stayed:
- User authentication and RBAC
- Case management (structure different)
- Results and feedback display
- Admin/Educator roles
- Progress tracking (concept similar)

---

## 10. Next Steps

1. **Review and Approve**: Stakeholder review of refined PRD
2. **Technical Design**: Architecture for phase state machine and dialogue system
3. **Case Schema**: Finalize Case JSON schema
4. **Prompt Engineering**: Develop examiner and candidate prompts
5. **Heuristic Engine**: Design pattern matching system
6. **UI/UX Design**: Design dialogue interface
7. **Implementation**: Begin Phase 1 development

---

**Document Status**: Ready for Review  
**Next Review**: After stakeholder feedback  
**Approval Required From**: Product Lead, Engineering Lead, Medical Advisor

