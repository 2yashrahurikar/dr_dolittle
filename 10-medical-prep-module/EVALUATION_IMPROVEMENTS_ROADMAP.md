# Evaluation System Improvements Roadmap

**Current Status**: Basic evaluation working ✅  
**Focus**: Enhance evaluation system with advanced features

---

## 📊 Current Evaluation System

### ✅ What's Working

1. **Heuristic Evaluation** ✅
   - Keyword/regex pattern matching
   - Fast safety checks
   - Rule-based evaluation

2. **LLM Evaluation** ✅
   - Comprehensive scoring across domains
   - Detailed feedback generation
   - Multi-criteria assessment

3. **Safety Gates** ✅
   - Hard safety violation checks
   - Critical error detection
   - Pass/fail determination

4. **Score Calculation** ✅
   - Domain-weighted scoring
   - Overall score calculation
   - Rubric-based evaluation

5. **Feedback Generation** ✅
   - Strengths and gaps identification
   - Action items
   - Pearls and pitfalls

6. **Score Report** ✅
   - Structured score report
   - Database persistence
   - API endpoint for retrieval

---

## 🚀 Priority Improvements

### **P0: Critical (Do First)**

#### 1. **Auto-Evaluation Trigger** ⚠️ **MISSING**

**Problem**: Evaluation is manual - user must call `/evaluate` endpoint

**Solution**: Auto-trigger evaluation when session completes

**Implementation**:
```python
# In SessionService.complete_session()
async def complete_session(session_id: str, user: User):
    # Mark session as completed
    session.status = SessionStatus.COMPLETED
    
    # Auto-trigger evaluation (async, don't wait)
    asyncio.create_task(auto_evaluate_session(session_id, user))
    
    return session
```

**Benefits**:
- ✅ Seamless user experience
- ✅ No manual step required
- ✅ Immediate feedback

---

#### 2. **Evaluation Status Tracking** ⚠️ **MISSING**

**Problem**: No way to know if evaluation is in progress or complete

**Solution**: Add evaluation status to session

**Implementation**:
```python
# Add to Session model
evaluation_status: EvaluationStatus  # PENDING, EVALUATING, COMPLETED, FAILED
score_report_id: Optional[str]
evaluation_started_at: Optional[datetime]
evaluation_completed_at: Optional[datetime]
```

**API Endpoint**:
```python
GET /sessions/{session_id}/evaluation/status
# Returns: { "status": "evaluating", "progress": 0.5 }
```

**Benefits**:
- ✅ Users can see evaluation progress
- ✅ Frontend can poll for completion
- ✅ Better UX with loading states

---

### **P1: High Value (Do Soon)**

#### 3. **Per-Turn Scoring** ⚠️ **MISSING**

**Problem**: Only overall score, no per-turn analysis

**Solution**: Score each turn individually

**Implementation**:
```python
# Add to TurnLog
turn_score: Optional[float]
turn_feedback: Optional[str]
dimension_scores: Dict[str, float]  # Clinical, Reasoning, Safety, Communication
```

**Benefits**:
- ✅ See which turns were strong/weak
- ✅ Identify specific improvement areas
- ✅ Better learning feedback

---

#### 4. **4-Dimension Evaluation Model** ⚠️ **MISSING**

**Problem**: Single overall score doesn't show strengths/weaknesses

**Solution**: Score across 4 dimensions

**Dimensions**:
1. **Clinical Correctness** (Did they get it right?)
2. **Reasoning & Justification** (Can they explain why?)
3. **Safety & Decision-making** (Are they safe?)
4. **Clarity & Communication** (Can they communicate clearly?)

**Implementation**:
```python
# Add to ScoreReport
dimension_scores: Dict[str, float] = {
    "clinical_correctness": 85.0,
    "reasoning": 78.0,
    "safety": 92.0,
    "communication": 80.0
}
```

**Benefits**:
- ✅ More nuanced evaluation
- ✅ Targeted improvement areas
- ✅ Better feedback

---

#### 5. **Comparative Scoring & Percentile Ranking** ⚠️ **MISSING**

**Problem**: No way to compare performance with others

**Solution**: Add percentile ranking and cohort comparison

**Implementation**:
```python
# Add to ScoreReport
percentile_rank: Optional[float]  # 0-100
cohort_size: Optional[int]
cohort_mean: Optional[float]
cohort_std_dev: Optional[float]
```

**Benefits**:
- ✅ Users see how they compare
- ✅ Motivation through ranking
- ✅ Fair comparison across cases

---

### **P2: Advanced (Do Later)**

#### 6. **Cohort Normalization** ⚠️ **MISSING**

**Problem**: Scores from different cases aren't comparable (easy vs hard cases)

**Solution**: Normalize scores within case cohorts

**Implementation**:
```python
# Calculate normalized score
z_score = (raw_score - cohort_mean) / cohort_std_dev
normalized_score = 50 + 10 * z_score
percentile = normal_cdf(z_score) * 100
```

**Benefits**:
- ✅ Fair comparison across cases
- ✅ Accounts for case difficulty
- ✅ Better ranking system

---

#### 7. **Difficulty Scaling** ⚠️ **MISSING**

**Problem**: Hard cases penalize users unfairly

**Solution**: Scale scores based on case difficulty

**Implementation**:
```python
# Adjust score based on difficulty
difficulty_multiplier = {
    "Beginner": 0.9,      # Slightly penalize easy cases
    "Intermediate": 1.0,  # No adjustment
    "Advanced": 1.1,      # Boost hard case scores
    "Expert": 1.2         # More boost for expert cases
}
adjusted_score = raw_score * difficulty_multiplier[difficulty]
```

**Benefits**:
- ✅ Rewards performance on hard cases
- ✅ Fairer scoring
- ✅ Encourages challenging cases

---

#### 8. **Explicit Clarification System** ⚠️ **MISSING**

**Problem**: Examiner penalizes ambiguous answers without asking for clarification

**Solution**: Examiner asks clarifying questions before penalizing

**Implementation**:
```python
# In ExaminerAgent
async def check_ambiguity(self, candidate_message: str) -> Optional[str]:
    """Check if answer is ambiguous, return clarifying question"""
    if is_ambiguous(candidate_message):
        return "Could you clarify what you mean by X?"
    return None
```

**Benefits**:
- ✅ Fairer evaluation
- ✅ Better learning experience
- ✅ More realistic oral boards

---

#### 9. **Adaptive Question Selection** ⚠️ **MISSING**

**Problem**: Examiner asks same questions regardless of performance

**Solution**: Adjust questions based on candidate performance

**Implementation**:
```python
# In ExaminerAgent
async def select_question(self, performance_history: List[float]) -> str:
    """Select question based on performance"""
    if recent_performance < 70:
        # Ask easier questions
        return select_easier_question()
    elif recent_performance > 90:
        # Ask harder questions
        return select_harder_question()
    else:
        return select_standard_question()
```

**Benefits**:
- ✅ Better assessment
- ✅ Appropriate challenge level
- ✅ More engaging experience

---

#### 10. **Audit Capabilities** ⚠️ **MISSING**

**Problem**: No way to audit evaluation quality

**Solution**: Add audit logging and quality checks

**Implementation**:
```python
# Add to ScoreReport
audit_log: List[Dict] = [
    {
        "timestamp": datetime,
        "action": "heuristic_check",
        "result": "passed",
        "details": {...}
    },
    ...
]
quality_flags: List[str] = []  # "low_confidence", "outlier_score", etc.
```

**Benefits**:
- ✅ Quality assurance
- ✅ Debugging capability
- ✅ Continuous improvement

---

## 📋 Implementation Plan

### Phase 1: Auto-Evaluation & Status (P0) - **1-2 days**

**Tasks**:
1. Add evaluation status to Session model
2. Implement auto-evaluation trigger
3. Add status polling endpoint
4. Update frontend to show status

**Files to Modify**:
- `server/app/models/medical_prep/session.py`
- `server/app/services/medical_prep/session_service.py`
- `server/app/api/routes/medical_prep/sessions.py`
- `client/` (frontend polling)

---

### Phase 2: Per-Turn Scoring (P1) - **2-3 days**

**Tasks**:
1. Add turn scoring to TurnLog model
2. Create per-turn evaluator agent
3. Integrate into dialogue workflow
4. Display per-turn scores in UI

**Files to Create**:
- `server/app/agents/evaluation/per_turn_evaluator_agent.py`

**Files to Modify**:
- `server/app/models/medical_prep/turn_log.py`
- `server/app/workflows/dialogue_workflow.py`

---

### Phase 3: 4-Dimension Evaluation (P1) - **2-3 days**

**Tasks**:
1. Update LLM evaluation to score 4 dimensions
2. Add dimension scores to ScoreReport
3. Update feedback to include dimension insights
4. Display dimension breakdown in UI

**Files to Modify**:
- `server/app/services/medical_prep/llm_evaluation_service.py`
- `server/app/models/medical_prep/score_report.py`
- `server/app/agents/evaluation/feedback_generator_agent.py`

---

### Phase 4: Comparative Scoring (P1) - **2-3 days**

**Tasks**:
1. Calculate percentile ranks
2. Add cohort statistics
3. Create comparison API endpoint
4. Display rankings in UI

**Files to Create**:
- `server/app/services/medical_prep/ranking_service.py`

**Files to Modify**:
- `server/app/models/medical_prep/score_report.py`
- `server/app/api/routes/medical_prep/evaluation.py`

---

### Phase 5: Advanced Features (P2) - **1-2 weeks**

**Tasks**:
1. Implement cohort normalization
2. Add difficulty scaling
3. Create clarification system
4. Add adaptive question selection
5. Implement audit logging

---

## 🎯 Quick Wins (Start Here)

### 1. Auto-Evaluation Trigger (30 minutes)

**Quick Implementation**:
```python
# In session_service.py
async def complete_session(self, session_id: str, user: User):
    # ... existing code ...
    
    # Auto-trigger evaluation
    import asyncio
    asyncio.create_task(self._auto_evaluate(session_id, user))
    
    return session

async def _auto_evaluate(self, session_id: str, user: User):
    """Auto-evaluate session in background"""
    try:
        session = await self.get_session(session_id, user)
        case = await CaseService.get_case(session.case_id, user)
        
        evaluation_service = EvaluationServiceAdapter()
        await evaluation_service.evaluate_session(case, session, user)
    except Exception as e:
        logger.error(f"Auto-evaluation failed: {e}")
```

---

### 2. Evaluation Status (1 hour)

**Quick Implementation**:
```python
# Add to Session model
evaluation_status: str = "pending"  # pending, evaluating, completed, failed

# In evaluation workflow
async def evaluate_session(...):
    # Update status
    session.evaluation_status = "evaluating"
    await update_session(session)
    
    try:
        # Run evaluation
        score_report = await run_evaluation(...)
        session.evaluation_status = "completed"
        session.score_report_id = score_report.id
    except:
        session.evaluation_status = "failed"
    finally:
        await update_session(session)
```

---

### 3. Status Polling Endpoint (30 minutes)

**Quick Implementation**:
```python
@router.get("/sessions/{session_id}/evaluation/status")
async def get_evaluation_status(session_id: str):
    session = await SessionService.get_session(session_id, user)
    return {
        "status": session.evaluation_status,
        "score_report_id": session.score_report_id
    }
```

---

## 📊 Evaluation Metrics Dashboard (Future)

**What to Track**:
- Average scores by case
- Score distribution
- Evaluation time
- Error rates
- User feedback on evaluations

**Implementation**: Create analytics dashboard

---

## 🎯 Recommended Order

1. **Start with P0** (Auto-evaluation + Status) - **Immediate impact**
2. **Then P1** (Per-turn, 4-dimension, Comparative) - **High value**
3. **Finally P2** (Advanced features) - **Nice to have**

---

## Summary

**Current**: Basic evaluation working ✅  
**Next Steps**: 
1. Auto-evaluation trigger (P0)
2. Status tracking (P0)
3. Per-turn scoring (P1)
4. 4-dimension evaluation (P1)
5. Comparative scoring (P1)

**Timeline**: 
- P0: 1-2 days
- P1: 1 week
- P2: 2-3 weeks

---

**Ready to implement!** Which feature should we start with? 🚀

