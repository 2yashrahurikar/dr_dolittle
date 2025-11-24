# Requirements Analysis: Unknowns, Differences, and Alignment

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Analysis Complete  

---

## Table of Contents

1. [Unknowns and Questions](#unknowns-and-questions)
2. [Requirements Comparison](#requirements-comparison)
3. [Impact on Existing Implementation](#impact-on-existing-implementation)
4. [PRD Alignment Analysis](#prd-alignment-analysis)
5. [Recommendations](#recommendations)

---

## Unknowns and Questions

### 🔴 Critical Questions (Must Clarify)

#### 1. Product Model Clarity
**Question**: Which model are we actually building?
- **Option A**: Traditional test-taking (form-based responses, multiple scenarios per test)
- **Option B**: Oral boards simulation (examiner-candidate dialogue, phase-based, single case)
- **Option C**: Hybrid (support both models)

**Impact**: This fundamentally changes the architecture and user experience.

**Recommendation**: Clarify with stakeholders. Based on e2e-prd.md, it seems Option B (Oral Boards) is the target.

---

#### 2. Case vs Test Structure
**Question**: What is the relationship between "Cases" and "Tests"?
- In e2e-prd.md: Cases are standalone (one case = one simulation)
- In original PRD: Tests contain multiple scenarios
- In simmed-prd.md: Cases are presented randomly

**Clarification Needed**:
- Are "Cases" and "Tests" the same thing?
- Can one test contain multiple cases?
- Or is it: One Case = One Complete Simulation?

**Recommendation**: Based on e2e-prd.md, it appears:
- **Case** = One complete oral boards simulation (with all phases)
- **Test** = Not used in oral boards model (or used differently)

---

#### 3. Specialty Scope
**Question**: What specialties are we targeting?
- e2e-prd.md: Surgical cases (ABPS oral boards - knee wound, breast reduction, cleft lip)
- simmed-prd.md: Dermatology
- Original PRD: Multiple specialties (Emergency Medicine, Surgery, Pediatrics, etc.)

**Clarification Needed**:
- Is this surgical boards only?
- Or multi-specialty?
- Or dermatology-specific POC?

**Recommendation**: Clarify primary specialty for POC. Can expand later.

---

#### 4. Turn Limit Enforcement
**Question**: How strictly should we enforce the 18-turn limit?
- e2e-prd.md: Max 18 candidate turns (excludes examiner prompts)
- What happens when limit reached?
- Can candidate continue with warning?
- Or hard stop?

**Clarification Needed**:
- Hard stop at 18 turns?
- Warning at 15 turns?
- Grace period for completion?

**Recommendation**: Hard stop at 18 turns, with warning at 15.

---

#### 5. Information Disclosure Parsing
**Question**: How should we parse candidate requests for information?
- e2e-prd.md: Candidate requests "What's the physical exam?" → System discloses PE
- How do we detect information requests?
- Natural language parsing?
- Keyword matching?
- LLM-based intent detection?

**Clarification Needed**:
- Parsing method (regex, NLP, LLM)
- Accuracy requirements
- Fallback behavior (if request unclear)

**Recommendation**: Start with keyword matching + LLM intent detection.

---

#### 6. Phase Transition Detection
**Question**: How do we detect phase transitions?
- e2e-prd.md: "candidate_requests_op_plan" triggers transition
- How do we detect these signals?
- Natural language understanding?
- Explicit buttons?
- Keyword detection?

**Clarification Needed**:
- Detection method
- Explicit vs implicit transitions
- What if candidate doesn't explicitly request transition?

**Recommendation**: Hybrid approach - explicit buttons + NLP detection.

---

#### 7. Heuristic Check Configuration
**Question**: How should educators configure heuristic checks?
- e2e-prd.md: Regex patterns, keyword lists, timing constraints
- Is this too technical for educators?
- Should we provide templates?
- Or make it simpler?

**Clarification Needed**:
- Educator technical proficiency
- Configuration complexity
- Template library needed?

**Recommendation**: Provide templates + simple UI for common checks.

---

#### 8. LLM Model Selection
**Question**: Which LLM models should we use?
- e2e-prd.md: "gpt-X (primary), lite-eval (fast heuristic), clin-eval (LLM judge)"
- Specific models? (GPT-4, Claude-3.5, etc.)
- Cost considerations?
- Fallback models?

**Clarification Needed**:
- Primary model for examiner
- Model for LLM judge
- Cost budget
- Fallback strategy

**Recommendation**: GPT-4 for examiner, GPT-4 for judge (can optimize later).

---

#### 9. Real-time vs Batch Evaluation
**Question**: When should evaluation happen?
- e2e-prd.md: Evaluation happens after case completion
- Should we evaluate during case (real-time feedback)?
- Or only at end?
- Or both?

**Clarification Needed**:
- Real-time feedback needed?
- Or end-of-case only?
- Performance impact?

**Recommendation**: End-of-case evaluation for POC, real-time can be added later.

---

#### 10. Session Persistence
**Question**: Can candidates pause/resume cases?
- e2e-prd.md: No mention of pause/resume
- Oral boards are typically time-boxed
- Should we allow pause?
- Or must complete in one session?

**Clarification Needed**:
- Pause/resume support?
- Time limits per phase?
- Session timeout?

**Recommendation**: No pause for POC (time-boxed like real oral boards). Can add later.

---

### 🟡 Important Questions (Should Clarify)

#### 11. Complication Branch Triggering
**Question**: How are complication branches triggered?
- e2e-prd.md: "postop_day3" trigger
- Is this automatic after Post-op phase?
- Or based on candidate actions?
- Or examiner decision?

**Clarification Needed**:
- Automatic vs conditional
- All cases have complications?
- Or optional?

**Recommendation**: Automatic after Post-op phase, but configurable per case.

---

#### 12. Scoring Display Timing
**Question**: When should scores be displayed?
- Immediately after case?
- Or after all cases in a session?
- Or on-demand?

**Clarification Needed**:
- Display timing
- Can candidate see scores during case?
- Or only at end?

**Recommendation**: Display immediately after case completion.

---

#### 13. Conversation History
**Question**: How much conversation history should be maintained?
- Full conversation for evaluation?
- Or only recent turns?
- Token limits?

**Clarification Needed**:
- History length
- Token management
- Context window limits

**Recommendation**: Maintain full conversation, use summarization if needed.

---

#### 14. Examiner Personality
**Question**: Should examiner have consistent personality?
- Neutral and skeptical (per e2e-prd.md)
- Or can it vary?
- Should it be configurable?

**Clarification Needed**:
- Personality consistency
- Configurability
- Impact on evaluation

**Recommendation**: Consistent neutral/skeptical personality for POC.

---

#### 15. Golden Responses Usage
**Question**: How should golden responses be used?
- e2e-prd.md: LLM judge references pearls/pitfalls
- Should these be shown to candidates?
- Or only for evaluation?

**Clarification Needed**:
- Visibility to candidates
- When to show (before/after case)
- Educational value

**Recommendation**: Show in feedback after case completion.

---

### 🟢 Nice-to-Know Questions (Can Clarify Later)

#### 16. Multi-language Support
**Question**: English only, or multi-language?
- e2e-prd.md: No mention
- Original PRD: English only for MVP

**Recommendation**: English only for POC.

---

#### 17. Mobile Support
**Question**: Mobile web or desktop only?
- e2e-prd.md: No mention
- Original PRD: Responsive design

**Recommendation**: Responsive web (mobile-friendly).

---

#### 18. Offline Support
**Question**: Offline capability needed?
- e2e-prd.md: No mention
- Original PRD: Basic offline (cached scenarios)

**Recommendation**: Not needed for POC (real-time dialogue required).

---

## Requirements Comparison

### Original Requirements vs New Requirements

| Aspect | Original PRD | New Requirements (e2e-prd.md) | Impact |
|--------|-------------|-------------------------------|--------|
| **Model** | Traditional test-taking | Oral boards simulation | 🔴 **FUNDAMENTAL CHANGE** |
| **Structure** | Tests → Scenarios | Cases → Phases | 🔴 **FUNDAMENTAL CHANGE** |
| **Interaction** | Form-based responses | Dialogue-based conversation | 🔴 **FUNDAMENTAL CHANGE** |
| **Progression** | Linear (scenario 1 → 2 → 3) | Phase-based (Case Intro → Workup → Op Plan → Intraop → Complication → Post-op → Debrief) | 🔴 **FUNDAMENTAL CHANGE** |
| **Information** | All disclosed upfront | Dynamically disclosed on request | 🔴 **FUNDAMENTAL CHANGE** |
| **Evaluation** | Single LLM grading | Heuristic + LLM dual system | 🟡 **SIGNIFICANT CHANGE** |
| **Safety** | General scoring | Hard safety gates (must pass) | 🟡 **SIGNIFICANT CHANGE** |
| **Timing** | Test-level timer | Phase-level timers | 🟡 **SIGNIFICANT CHANGE** |
| **Turns** | Not limited | Max 18 candidate turns | 🟡 **NEW REQUIREMENT** |
| **Specialty** | Multi-specialty | Surgical (ABPS) focus | 🟢 **SCOPE CHANGE** |

---

### Key Differences

#### 1. **Interaction Model**

**Original**:
```
User → View Scenario → Fill Form → Submit → Get Results
```

**New**:
```
User → Start Case → Dialogue with Examiner → Request Info → 
Progress Through Phases → Handle Complications → Get Results
```

**Impact**: Complete UI/UX redesign needed.

---

#### 2. **Data Structure**

**Original**:
```typescript
Test {
  scenarios: Scenario[]
}

Scenario {
  patientInfo: {...}
  clinicalData: {...}
  question: string
  expectedAnswer: {...}
}
```

**New**:
```typescript
Case {
  phases: Phase[]
  complicationBranches: ComplicationBranch[]
  rubric: {...}
  goldenResponses: {...}
}

Phase {
  examinerPrompts: string[]
  allowedDisclosures: string[]
  disclosures: {...}
  phaseRules: {...}
}
```

**Impact**: Complete data model redesign needed.

---

#### 3. **Evaluation System**

**Original**:
- Single LLM evaluation
- Multi-dimensional scoring
- General feedback

**New**:
- Heuristic checks (fast, deterministic)
- LLM judge (comprehensive)
- Hard safety gates (pass/fail)
- Golden responses (pearls/pitfalls)

**Impact**: Dual evaluation system needed.

---

#### 4. **User Experience**

**Original**:
- Browse tests
- Select test
- View all scenarios
- Fill forms
- Submit all at once
- View results

**New**:
- Browse cases
- Select case
- Start dialogue
- Request information
- Progress through phases
- Handle complications
- View results

**Impact**: Complete UX redesign needed.

---

## Impact on Existing Implementation

### 🔴 **Major Changes Required**

#### 1. **Data Models** (Complete Redesign)

**Current Implementation**:
- `MedicalTest` model (tests with scenarios)
- `MedicalScenario` model (scenarios with patient info)

**Required Changes**:
- Replace with `Case` model (phases, complication branches)
- Replace with `Phase` model (examiner prompts, disclosures, rules)
- Add `TurnLog` model (conversation history)
- Add `Session` model (case session state)

**Files Affected**:
- `server/app/models/medical_prep/medical_test.py` → **REPLACE**
- `server/app/models/medical_prep/medical_scenario.py` → **REPLACE**
- `server/app/schemas/medical_prep/test_schemas.py` → **REPLACE**
- `server/app/schemas/medical_prep/scenario_schemas.py` → **REPLACE**

---

#### 2. **Services** (Complete Redesign)

**Current Implementation**:
- `TestService` (CRUD for tests)
- `ScenarioService` (CRUD for scenarios)

**Required Changes**:
- Replace with `CaseService` (case management)
- Add `PhaseService` (phase state management)
- Add `DialogueService` (examiner-candidate interaction)
- Add `DisclosureService` (information disclosure logic)
- Add `HeuristicEvaluationService` (heuristic checks)
- Add `LLMEvaluationService` (LLM judge)
- Add `SessionService` (session state management)

**Files Affected**:
- `server/app/services/medical_prep/test_service.py` → **REPLACE**
- `server/app/services/medical_prep/scenario_service.py` → **REPLACE**

---

#### 3. **API Routes** (Complete Redesign)

**Current Implementation**:
- `/api/v1/medical-prep/tests` (CRUD)
- `/api/v1/medical-prep/scenarios` (CRUD)

**Required Changes**:
- `/api/v1/medical-prep/cases` (case management)
- `/api/v1/medical-prep/cases/{id}/start` (start case session)
- `/api/v1/medical-prep/sessions/{id}/dialogue` (send message)
- `/api/v1/medical-prep/sessions/{id}/request-info` (request information)
- `/api/v1/medical-prep/sessions/{id}/transition` (phase transition)
- `/api/v1/medical-prep/sessions/{id}/evaluate` (evaluate case)
- `/api/v1/medical-prep/sessions/{id}/results` (get results)

**Files Affected**:
- `server/app/api/routes/medical_prep/tests.py` → **REPLACE**
- `server/app/api/routes/medical_prep/scenarios.py` → **REPLACE**

---

#### 4. **Frontend Pages** (Complete Redesign)

**Current Implementation**:
- `/medical-prep/tests` (browse tests)
- `/medical-prep/tests/[id]` (test details)
- `/medical-prep/tests/[id]/take` (form-based test taking)

**Required Changes**:
- `/medical-prep/cases` (browse cases)
- `/medical-prep/cases/[id]` (case details)
- `/medical-prep/cases/[id]/simulate` (dialogue-based simulation)
  - Chat interface (examiner-candidate)
  - Information panel (disclosed info)
  - Phase indicator
  - Timer
  - Turn counter

**Files Affected**:
- `client/app/medical-prep/tests/page.tsx` → **REPLACE**
- `client/app/medical-prep/tests/[id]/page.tsx` → **REPLACE**
- `client/app/medical-prep/tests/[id]/take/page.tsx` → **REPLACE**

---

#### 5. **Frontend Components** (Complete Redesign)

**Current Implementation**:
- `TestCard` (test display)
- `TestFilters` (filtering)
- Form-based response components

**Required Changes**:
- `CaseCard` (case display)
- `CaseFilters` (filtering)
- `DialogueInterface` (chat UI)
- `ExaminerPanel` (examiner messages)
- `CandidateInput` (candidate input)
- `InformationPanel` (disclosed information)
- `PhaseIndicator` (phase progress)
- `Timer` (phase timer)
- `TurnCounter` (turn tracking)
- `ResultsDisplay` (results with safety gates)

**Files Affected**:
- `client/components/medical-prep/TestCard.tsx` → **REPLACE**
- `client/components/medical-prep/TestFilters.tsx` → **REPLACE**
- All form-based components → **REPLACE**

---

#### 6. **State Management** (Complete Redesign)

**Current Implementation**:
- `testStore` (test list, current test, responses)

**Required Changes**:
- `caseStore` (case list, current case)
- `sessionStore` (session state, dialogue history, phase, turns)
- `disclosureStore` (disclosed information)

**Files Affected**:
- `client/store/testStore.ts` → **REPLACE**

---

#### 7. **Evaluation System** (New Implementation)

**Current Implementation**:
- None (not implemented yet)

**Required Changes**:
- Heuristic check engine
- LLM judge integration
- Hard safety gate system
- Score calculation
- Feedback generation

**New Files Needed**:
- `server/app/services/medical_prep/heuristic_evaluation_service.py`
- `server/app/services/medical_prep/llm_evaluation_service.py`
- `server/app/services/medical_prep/safety_gate_service.py`
- `server/app/utils/medical_prep/heuristic_checks.py`

---

### 🟡 **Moderate Changes Required**

#### 8. **Case Creation Interface**

**Current Implementation**:
- Test creation form (basic fields)

**Required Changes**:
- Case creation form (phases, disclosures, rules)
- Phase builder interface
- Disclosure data editor
- Heuristic check builder
- Rubric weight calculator
- Golden responses editor

**Files Affected**:
- `client/app/medical-prep/manage/edit/[id]/page.tsx` → **MAJOR UPDATE**

---

#### 9. **Results Display**

**Current Implementation**:
- Basic results display (placeholder)

**Required Changes**:
- Domain scores breakdown
- Hard safety gates status
- Heuristic hits summary
- Golden responses (pearls/pitfalls)
- Conversation transcript

**Files Affected**:
- `client/app/medical-prep/results/page.tsx` → **MAJOR UPDATE**

---

### 🟢 **Minimal Changes Required**

#### 10. **Authentication & RBAC**
- ✅ No changes needed (already implemented)

#### 11. **User Management**
- ✅ No changes needed (already implemented)

#### 12. **Dashboard Structure**
- 🟡 Minor updates (change "Tests" to "Cases")

---

## PRD Alignment Analysis

### simmed-prd.md vs e2e-prd.md Alignment

#### ✅ **What simmed-prd.md Covers Well**

1. **AI Conversation Layer** ✅
   - Mentions "AI simulates real-time dialogue"
   - Mentions "user can ask follow-up questions"
   - Aligns with e2e-prd.md dialogue requirement

2. **Dynamic Questioning** ✅
   - Mentions "AI (acting as senior doctor) asks probing questions"
   - Aligns with examiner behavior in e2e-prd.md

3. **Evaluation and Scoring** ✅
   - Mentions "AI grades doctor's responses"
   - Mentions "pre-defined grading rubrics"
   - Mentions "multi-criteria scoring"
   - Aligns with evaluation requirement

4. **Case Management** ✅
   - Mentions "Admin uploads detailed case scenarios"
   - Mentions "CRUD operations for managing test cases"
   - Aligns with case management requirement

---

#### ❌ **What simmed-prd.md is Missing**

1. **Phase-Based Progression** ❌
   - **Missing**: Case Intro → Workup → Op Plan → Intraop → Complication → Post-op → Debrief
   - **Impact**: Critical feature not mentioned
   - **e2e-prd.md**: Detailed phase structure with state machine

2. **Dynamic Information Disclosure** ❌
   - **Missing**: Information disclosed based on candidate requests
   - **Missing**: Allowed disclosures per phase
   - **Impact**: Core feature not mentioned
   - **e2e-prd.md**: Detailed disclosure model with HPI, PE, Labs, Imaging, etc.

3. **Heuristic Evaluation System** ❌
   - **Missing**: Fast heuristic checks (regex, keyword matching)
   - **Missing**: Hard safety gates
   - **Impact**: Dual evaluation system not mentioned
   - **e2e-prd.md**: Detailed heuristic check system

4. **Turn-Based Interaction** ❌
   - **Missing**: Max 18 candidate turns
   - **Missing**: Turn tracking
   - **Impact**: Interaction limits not specified
   - **e2e-prd.md**: Explicit turn limit (18 candidate turns)

5. **Complication Branches** ❌
   - **Missing**: Optional complication scenarios
   - **Missing**: Branch triggering logic
   - **Impact**: Advanced feature not mentioned
   - **e2e-prd.md**: Detailed complication branch system

6. **Phase Rules and Transitions** ❌
   - **Missing**: Phase transition rules
   - **Missing**: Time limits per phase
   - **Impact**: Phase progression not defined
   - **e2e-prd.md**: Detailed phase rules (transition_on, time_limit)

7. **Case JSON Schema** ❌
   - **Missing**: Detailed case structure
   - **Missing**: Phase configuration
   - **Missing**: Disclosure data structure
   - **Impact**: Data model not specified
   - **e2e-prd.md**: Complete Case JSON schema

8. **Hard Safety Gates** ❌
   - **Missing**: Critical safety checks that must pass
   - **Missing**: Pass/fail based on safety gates
   - **Impact**: Safety validation not mentioned
   - **e2e-prd.md**: Hard safety gates are critical (must pass)

9. **Golden Responses** ❌
   - **Missing**: Pearls and pitfalls
   - **Missing**: Reference responses for evaluation
   - **Impact**: Evaluation context missing
   - **e2e-prd.md**: Golden responses for LLM judge

10. **Examiner Personality** ❌
    - **Missing**: Examiner behavior specification
    - **Missing**: Neutral, skeptical examiner
    - **Impact**: Examiner behavior not defined
    - **e2e-prd.md**: Detailed examiner prompts and behavior

11. **Specialty Specificity** ⚠️
    - **simmed-prd.md**: Dermatology-specific
    - **e2e-prd.md**: Surgical (ABPS oral boards)
    - **Impact**: Specialty mismatch
    - **Clarification Needed**: Which specialty for POC?

---

### Alignment Score

| Category | simmed-prd.md Coverage | e2e-prd.md Requirement | Alignment |
|----------|----------------------|----------------------|-----------|
| AI Conversation | ✅ Good | ✅ Required | ✅ **Aligned** |
| Dynamic Questioning | ✅ Good | ✅ Required | ✅ **Aligned** |
| Evaluation System | ✅ Good | ✅ Required | ✅ **Aligned** |
| Phase Progression | ❌ Missing | ✅ Required | ❌ **Not Aligned** |
| Information Disclosure | ❌ Missing | ✅ Required | ❌ **Not Aligned** |
| Heuristic Checks | ❌ Missing | ✅ Required | ❌ **Not Aligned** |
| Hard Safety Gates | ❌ Missing | ✅ Required | ❌ **Not Aligned** |
| Turn Limits | ❌ Missing | ✅ Required | ❌ **Not Aligned** |
| Complication Branches | ❌ Missing | ✅ Required | ❌ **Not Aligned** |
| Case Schema | ❌ Missing | ✅ Required | ❌ **Not Aligned** |
| Golden Responses | ❌ Missing | ✅ Required | ❌ **Not Aligned** |
| Examiner Behavior | ❌ Missing | ✅ Required | ❌ **Not Aligned** |

**Overall Alignment**: **~30%** (3/12 categories aligned)

---

## Recommendations

### 1. **Immediate Actions**

#### A. Clarify Product Model
**Action**: Schedule stakeholder meeting to confirm:
- Oral boards simulation model (from e2e-prd.md)
- Or traditional test-taking (from original PRD)
- Or hybrid approach

**Decision Required**: Product model selection

---

#### B. Update simmed-prd.md
**Action**: Enhance simmed-prd.md to include:
- Phase-based progression
- Dynamic information disclosure
- Heuristic evaluation system
- Hard safety gates
- Turn limits
- Complication branches
- Case JSON schema
- Examiner behavior specification

**Priority**: High (before development starts)

---

#### C. Create Unified PRD
**Action**: Create single source of truth PRD that:
- Combines best of simmed-prd.md and e2e-prd.md
- Resolves conflicts
- Provides clear requirements
- Includes technical specifications

**Priority**: High (before development starts)

---

### 2. **Architecture Decisions**

#### A. Data Model Redesign
**Decision**: Replace Test/Scenario model with Case/Phase model

**Impact**: High (affects all layers)

**Timeline**: Must be done before Phase 1

---

#### B. Evaluation System Design
**Decision**: Implement dual evaluation (heuristic + LLM)

**Impact**: High (new system)

**Timeline**: Phase 2 (after core simulation)

---

#### C. Dialogue System Design
**Decision**: Real-time chat interface vs turn-based API

**Impact**: Medium (affects UX)

**Timeline**: Phase 1 (core feature)

---

### 3. **Implementation Strategy**

#### Option A: Complete Redesign (Recommended)
**Approach**: Start fresh with oral boards model
- **Pros**: Clean architecture, aligned with requirements
- **Cons**: Discard existing work
- **Timeline**: 4-6 weeks

#### Option B: Incremental Migration
**Approach**: Migrate existing code to new model
- **Pros**: Reuse some code
- **Cons**: Technical debt, complex migration
- **Timeline**: 6-8 weeks

#### Option C: Hybrid Approach
**Approach**: Support both models
- **Pros**: Flexible, supports multiple use cases
- **Cons**: Complex, more code to maintain
- **Timeline**: 8-10 weeks

**Recommendation**: **Option A** (Complete Redesign) for POC clarity.

---

### 4. **Priority Features for POC**

#### Must Have (P0)
1. ✅ Case browsing and selection
2. ✅ Dialogue interface (examiner-candidate)
3. ✅ Phase progression (at least 3 phases: Case Intro, Workup, Op Plan)
4. ✅ Information disclosure (HPI, PE, Labs)
5. ✅ Basic evaluation (heuristic + LLM)
6. ✅ Results display with safety gates

#### Should Have (P1)
1. ✅ All 7 phases
2. ✅ Complication branches
3. ✅ Turn limits
4. ✅ Phase timers
5. ✅ Detailed feedback

#### Nice to Have (P2)
1. ✅ Case creation UI
2. ✅ Heuristic check builder
3. ✅ Advanced analytics
4. ✅ Comparative scoring

---

## Summary

### Key Findings

1. **Requirements are Fundamentally Different**:
   - Original: Traditional test-taking
   - New: Oral boards simulation
   - **Impact**: Complete redesign needed

2. **simmed-prd.md is Incomplete**:
   - Missing critical features (phases, disclosure, heuristic checks)
   - **Alignment**: ~30% with e2e-prd.md
   - **Action**: Update simmed-prd.md or use e2e-prd.md as primary

3. **Existing Implementation Needs Major Changes**:
   - Data models: Replace
   - Services: Replace
   - API routes: Replace
   - Frontend: Replace
   - **Impact**: High effort required

4. **Critical Unknowns**:
   - Product model (oral boards vs traditional)
   - Specialty scope (surgical vs dermatology vs multi)
   - Turn limit enforcement
   - Information disclosure parsing
   - **Action**: Clarify with stakeholders

---

### Next Steps

1. **Immediate** (This Week):
   - [ ] Schedule stakeholder meeting
   - [ ] Clarify product model
   - [ ] Decide on specialty scope
   - [ ] Update simmed-prd.md or create unified PRD

2. **Short Term** (Next Week):
   - [ ] Finalize Case JSON schema
   - [ ] Design phase state machine
   - [ ] Design dialogue system
   - [ ] Design evaluation system

3. **Development** (Week 3+):
   - [ ] Implement Case/Phase models
   - [ ] Implement dialogue system
   - [ ] Implement phase progression
   - [ ] Implement evaluation system

---

**Document Status**: Complete  
**Next Action**: Stakeholder meeting to clarify unknowns

