# Approach Comparison & Recommendations

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Analysis & Recommendations  
**Comparing**: Our Phase-Based Approach vs. Question Bank Approach

---

## Table of Contents

1. [Approach Comparison](#approach-comparison)
2. [Key Differences](#key-differences)
3. [Valuable Strategies to Adopt](#valuable-strategies-to-adopt)
4. [What to Keep from Our Approach](#what-to-keep-from-our-approach)
5. [Hybrid Recommendations](#hybrid-recommendations)
6. [Implementation Impact](#implementation-impact)

---

## Approach Comparison

### Our Current Approach (Phase-Based Dialogue)

**Model**: Oral boards simulation with phase-based progression

**Key Characteristics**:
- 7 phases (Case Intro → Workup → Op Plan → Intraop → Complication → Post-op → Debrief)
- 18 turns maximum
- Dynamic dialogue (examiner responds contextually)
- Information disclosure based on phase rules
- 6 domain evaluation (Diagnosis, Workup, Op Plan, Technique, Complication, Post-op)
- Session-level scoring
- Hard safety gates

**Strengths**:
- ✅ Mimics real oral boards format
- ✅ Natural conversation flow
- ✅ Phase-specific evaluation
- ✅ Dynamic information disclosure
- ✅ Realistic examiner-candidate interaction

**Weaknesses**:
- ⚠️ No explicit clarification system
- ⚠️ No adaptive difficulty
- ⚠️ No cohort normalization for ranking
- ⚠️ No per-turn/per-response scoring
- ⚠️ Limited transparency in scoring rationale

---

### Different Approach (Question Bank Model)

**Model**: Question bank with adaptive selection

**Key Characteristics**:
- 50 questions per case, sample 20
- 4 evaluation dimensions (CC, RJ, SD, CL)
- Explicit clarification system (up to 2 per question)
- Adaptive question selection based on performance
- Cohort normalization (z-scores, percentiles)
- Per-question scoring with difficulty scaling
- Question-by-question breakdown

**Strengths**:
- ✅ Explicit clarification system (fairness)
- ✅ Adaptive difficulty (personalized)
- ✅ Statistical normalization (fair ranking)
- ✅ Per-question transparency
- ✅ Difficulty scaling
- ✅ Audit capabilities

**Weaknesses**:
- ⚠️ Less realistic (question bank vs. natural dialogue)
- ⚠️ Fixed questions (less dynamic)
- ⚠️ Doesn't match oral boards format as closely

---

## Key Differences

| Aspect | Our Approach | Different Approach | Impact |
|--------|--------------|-------------------|--------|
| **Model** | Phase-based dialogue | Question bank | Fundamental difference |
| **Evaluation** | 6 domains (session-level) | 4 dimensions (per-question) | Different granularity |
| **Clarification** | Natural probing | Explicit clarification rounds | Fairness vs. realism |
| **Adaptive** | Fixed phase progression | Adaptive question selection | Personalization |
| **Ranking** | Weighted scores | Cohort normalization (z-scores) | Fairness |
| **Scoring** | Session-level | Per-question with difficulty scaling | Transparency |
| **Transparency** | Domain-level feedback | Question-by-question breakdown | Learning value |

---

## Valuable Strategies to Adopt

### 1. **Explicit Clarification System** ⭐⭐⭐⭐⭐ **HIGHEST VALUE**

**From Different Approach**:
- Up to 2 clarification rounds per response
- System asks before penalizing
- Clarification logging
- Scoring adjustments based on clarification success

**Why It's Valuable**:
- ✅ **Fairness**: Protects candidates from unfair penalties due to wording
- ✅ **Language Issues**: Handles non-native speakers better
- ✅ **Transparency**: Clear when clarification was needed
- ✅ **Audit Trail**: Logs show clarification frequency

**How to Adopt**:
- Add clarification detection to Examiner Agent
- Track clarification rounds per turn
- Adjust scoring based on clarification success
- Log all clarifications

**Implementation**:
```python
class ClarificationAgent:
    """Handle clarification requests"""
    
    async def should_clarify(
        self,
        candidate_response: str,
        rubric_key_points: List[str],
        confidence_threshold: float = 0.70
    ) -> bool:
        """Determine if clarification is needed"""
        # Check understanding confidence
        # Check for ambiguities
        # Check for contradictions
        pass
    
    async def generate_clarification(
        self,
        candidate_response: str,
        ambiguity_type: str
    ) -> str:
        """Generate clarification question"""
        pass
```

**Impact**: ⚠️ **MEDIUM** - Requires changes to dialogue flow and scoring

---

### 2. **Cohort Normalization for Ranking** ⭐⭐⭐⭐⭐ **HIGHEST VALUE**

**From Different Approach**:
- Z-scores: `Z = (RawScore - μ) / σ`
- Percentile ranking: `Percentile = NormalCDF(Z) * 100`
- Final score: `FinalScore = 50 + 10 * Z` (mean=50, SD=10)
- Per-case cohorts (fairness)

**Why It's Valuable**:
- ✅ **Fairness**: Normalizes across different case difficulties
- ✅ **Comparable Rankings**: Users can compare across cases
- ✅ **Statistical Rigor**: Proper normalization
- ✅ **Transparency**: Clear percentile ranking

**How to Adopt**:
- Calculate cohort statistics (mean, std dev) per case
- Compute z-scores for each user
- Convert to percentiles
- Use for ranking display

**Implementation**:
```python
class RankingService:
    """Calculate normalized rankings"""
    
    async def calculate_cohort_stats(
        self,
        case_id: str,
        time_window: Optional[datetime] = None
    ) -> Dict[str, float]:
        """Calculate cohort mean and std dev"""
        scores = await get_all_scores_for_case(case_id, time_window)
        mean = statistics.mean(scores)
        std_dev = statistics.stdev(scores)
        return {"mean": mean, "std_dev": std_dev}
    
    async def normalize_score(
        self,
        raw_score: float,
        cohort_stats: Dict[str, float]
    ) -> Dict[str, float]:
        """Normalize score using z-score"""
        z_score = (raw_score - cohort_stats["mean"]) / cohort_stats["std_dev"]
        percentile = normal_cdf(z_score) * 100
        final_score = 50 + 10 * z_score
        return {
            "z_score": z_score,
            "percentile": percentile,
            "final_score": final_score
        }
```

**Impact**: ⚠️ **LOW** - Can be added without changing existing scoring

---

### 3. **Per-Turn/Per-Response Scoring** ⭐⭐⭐⭐ **HIGH VALUE**

**From Different Approach**:
- Score each response (QScore)
- 4 dimensions per response (CC, RJ, SD, CL)
- Difficulty scaling: `NormQ = QScore * (5 / difficulty_level)`
- Question-by-question breakdown in reports

**Why It's Valuable**:
- ✅ **Transparency**: Candidates see score per response
- ✅ **Learning**: Understand what was good/bad in each response
- ✅ **Difficulty Scaling**: Rewards harder questions
- ✅ **Granular Feedback**: More actionable feedback

**How to Adopt**:
- Score each turn/response (not just at end)
- Use 4 dimensions (can map to our domains)
- Apply difficulty scaling
- Show per-turn scores in results

**Implementation**:
```python
class TurnScoringAgent:
    """Score individual turns"""
    
    async def score_turn(
        self,
        turn: TurnLog,
        phase: str,
        case: Case
    ) -> Dict[str, float]:
        """Score a single turn"""
        # Evaluate 4 dimensions
        cc_score = await evaluate_clinical_correctness(turn)
        rj_score = await evaluate_reasoning_justification(turn)
        sd_score = await evaluate_safety_decision_making(turn)
        cl_score = await evaluate_clarity_communication(turn)
        
        # Weighted composite
        q_score = 0.40 * cc_score + 0.25 * rj_score + 0.20 * sd_score + 0.15 * cl_score
        
        # Difficulty scaling
        difficulty = case.difficulty.value
        norm_q = q_score * (5 / difficulty_level_map[difficulty])
        
        return {
            "cc": cc_score,
            "rj": rj_score,
            "sd": sd_score,
            "cl": cl_score,
            "q_score": q_score,
            "norm_q": norm_q
        }
```

**Impact**: ⚠️ **MEDIUM** - Requires changes to evaluation system

---

### 4. **Adaptive Difficulty/Question Selection** ⭐⭐⭐ **MEDIUM VALUE**

**From Different Approach**:
- Adaptive question selection based on performance
- If performance > threshold → harder question
- If performance < threshold → easier question
- Prioritize domain coverage

**Why It's Valuable**:
- ✅ **Personalization**: Adapts to candidate level
- ✅ **Better Assessment**: Probes deeper if doing well
- ✅ **Recovery Opportunity**: Easier questions if struggling

**How to Adopt** (in our context):
- Adaptive phase progression (not question selection)
- If candidate doing well → probe deeper in current phase
- If candidate struggling → provide more guidance
- Adjust examiner probing based on performance

**Implementation**:
```python
class AdaptiveProbingAgent:
    """Adapt examiner probing based on performance"""
    
    async def determine_probing_strategy(
        self,
        recent_performance: float,
        current_phase: str
    ) -> str:
        """Determine how to probe"""
        if recent_performance > 0.85:
            return "deep_probe"  # Ask harder questions
        elif recent_performance < 0.60:
            return "guidance"  # Provide more guidance
        else:
            return "standard"  # Standard probing
```

**Impact**: ⚠️ **LOW** - Can be added to Examiner Agent

---

### 5. **Difficulty Scaling** ⭐⭐⭐⭐ **HIGH VALUE**

**From Different Approach**:
- `NormQ = QScore * (5 / difficulty_level)`
- Rewards harder questions more
- Difficulty levels: 1-5

**Why It's Valuable**:
- ✅ **Fairness**: Harder cases worth more
- ✅ **Incentivizes Challenge**: Encourages taking harder cases
- ✅ **Better Ranking**: Accounts for case difficulty

**How to Adopt**:
- Apply difficulty scaling to domain scores
- Use case difficulty in scoring calculation
- Show difficulty-adjusted scores

**Implementation**:
```python
class ScoringService:
    """Enhanced with difficulty scaling"""
    
    def calculate_overall_score(
        self,
        by_domain: Dict[str, float],
        rubric: Rubric,
        case_difficulty: str
    ) -> float:
        """Calculate score with difficulty scaling"""
        
        # Map difficulty to numeric
        difficulty_map = {
            "Beginner": 1,
            "Intermediate": 2,
            "Advanced": 3,
            "Expert": 4
        }
        difficulty_level = difficulty_map.get(case_difficulty, 2)
        
        # Calculate weighted score
        weighted_sum = 0.0
        total_weight = 0.0
        
        for domain, score in by_domain.items():
            weight = rubric.weights.get(domain, 0.0)
            # Apply difficulty scaling
            scaled_score = score * (5 / difficulty_level)
            weighted_sum += scaled_score * weight
            total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0
```

**Impact**: ⚠️ **LOW** - Easy to add to existing scoring

---

### 6. **Question-by-Question Breakdown** ⭐⭐⭐ **MEDIUM VALUE**

**From Different Approach**:
- Show score for each question/response
- Show CC, RJ, SD, CL for each
- Show whether clarification was used

**Why It's Valuable**:
- ✅ **Transparency**: Candidates see what was good/bad
- ✅ **Learning**: Understand specific gaps
- ✅ **Actionable**: Know which responses need improvement

**How to Adopt** (in our context):
- Show per-turn scores in results
- Show dimension scores per turn
- Show clarification usage per turn

**Implementation**:
```python
# In results display
{
    "overall_score": 86.35,
    "by_domain": {...},
    "per_turn_scores": [
        {
            "turn": 1,
            "phase": "Workup",
            "cc": 90,
            "rj": 85,
            "sd": 80,
            "cl": 88,
            "q_score": 86.5,
            "clarifications_used": 0
        },
        ...
    ]
}
```

**Impact**: ⚠️ **LOW** - Display change only

---

### 7. **Audit Capabilities** ⭐⭐⭐⭐ **HIGH VALUE**

**From Different Approach**:
- Weekly automated audits
- Score distribution fairness
- Clarification frequency per question
- Item discrimination (questions that don't separate performers)
- Demographic parity checks

**Why It's Valuable**:
- ✅ **Quality Assurance**: Ensures system fairness
- ✅ **Content Improvement**: Identifies problematic cases/questions
- ✅ **Transparency**: Demonstrates system reliability

**How to Adopt**:
- Create AuditService
- Run weekly audits
- Flag issues for admin review
- Generate audit reports

**Implementation**:
```python
class AuditService:
    """Automated audit capabilities"""
    
    async def run_weekly_audit(self):
        """Run weekly audit checks"""
        # Check score distribution
        await self.check_score_distribution()
        
        # Check clarification frequency
        await self.check_clarification_frequency()
        
        # Check item discrimination
        await self.check_item_discrimination()
        
        # Check demographic parity
        await self.check_demographic_parity()
    
    async def check_clarification_frequency(self):
        """Flag questions/cases with high clarification rates"""
        # High frequency → review question/case
        pass
    
    async def check_item_discrimination(self):
        """Check if questions separate high/low performers"""
        # Low variance → poor discriminator → review
        pass
```

**Impact**: ⚠️ **LOW** - New service, doesn't affect existing functionality

---

### 8. **Admin Override & Re-evaluation** ⭐⭐⭐ **MEDIUM VALUE**

**From Different Approach**:
- Admins can flag questions/cases as faulty
- System re-evaluates affected sessions
- Automatic re-ranking

**Why It's Valuable**:
- ✅ **Quality Control**: Fix issues post-hoc
- ✅ **Fairness**: Correct unfair evaluations
- ✅ **Transparency**: Shows system can be corrected

**How to Adopt**:
- Add flagging capability for cases/phases
- Re-run evaluation for affected sessions
- Update rankings automatically

**Impact**: ⚠️ **LOW** - New feature, doesn't affect existing

---

### 9. **4-Dimension Evaluation Model** ⭐⭐⭐ **MEDIUM VALUE**

**From Different Approach**:
- CC (Clinical Correctness): 40%
- RJ (Reasoning & Justification): 25%
- SD (Safety & Decision-making): 20%
- CL (Clarity & Communication): 15%

**Why It's Valuable**:
- ✅ **Granular**: More specific than our 6 domains
- ✅ **Universal**: Applies to any response
- ✅ **Balanced**: Weights clinical correctness highest

**How to Adopt**:
- Use 4 dimensions for per-turn scoring
- Map our 6 domains to 4 dimensions for overall scoring
- Or use both (4 dimensions per turn, 6 domains overall)

**Mapping**:
```
Our Domains → 4 Dimensions:
- Diagnosis, Workup, Op Plan, Technique → CC (Clinical Correctness)
- All domains → RJ (Reasoning & Justification)
- All domains → SD (Safety & Decision-making)
- All domains → CL (Clarity & Communication)
```

**Impact**: ⚠️ **MEDIUM** - Requires evaluation changes

---

### 10. **Reproducible Randomization** ⭐⭐ **LOW VALUE**

**From Different Approach**:
- Reproducible seed for question selection
- Ensures auditability

**Why It's Valuable**:
- ✅ **Auditability**: Can reproduce sessions
- ✅ **Testing**: Consistent test scenarios

**How to Adopt**:
- Use seed for any randomization (if we add random case selection)
- Store seed with session

**Impact**: ⚠️ **LOW** - Only relevant if we add randomization

---

## What to Keep from Our Approach

### ✅ **Keep These (Core to Our Model)**

1. **Phase-Based Progression** - Core to oral boards format
2. **Dynamic Dialogue** - More realistic than question bank
3. **Information Disclosure System** - Unique to our approach
4. **6 Domain Evaluation** - Matches clinical phases
5. **Hard Safety Gates** - Critical for safety
6. **Turn Limits** - Realistic constraint
7. **Phase-Specific Evaluation** - Enables timing-based checks

---

## Hybrid Recommendations

### Recommendation 1: Add Clarification System ⭐⭐⭐⭐⭐

**What**: Add explicit clarification rounds to our dialogue

**How**:
- Examiner Agent detects when clarification needed
- Asks up to 2 clarification questions
- Adjusts scoring based on clarification success
- Logs all clarifications

**Impact**: 
- ✅ Improves fairness
- ✅ Better for non-native speakers
- ✅ More transparent

**Effort**: Medium (2-3 days)

---

### Recommendation 2: Add Cohort Normalization ⭐⭐⭐⭐⭐

**What**: Add statistical normalization for ranking

**How**:
- Calculate z-scores per case cohort
- Convert to percentiles
- Use for ranking display
- Keep raw scores for pass/fail

**Impact**:
- ✅ Fairer rankings
- ✅ Better comparison across cases
- ✅ More transparent

**Effort**: Low (1-2 days)

---

### Recommendation 3: Add Per-Turn Scoring ⭐⭐⭐⭐

**What**: Score each turn using 4 dimensions

**How**:
- Score each turn (CC, RJ, SD, CL)
- Show per-turn scores in results
- Use for overall evaluation
- Apply difficulty scaling

**Impact**:
- ✅ More transparent
- ✅ Better learning
- ✅ More granular feedback

**Effort**: Medium (3-4 days)

---

### Recommendation 4: Add Difficulty Scaling ⭐⭐⭐⭐

**What**: Scale scores by case difficulty

**How**:
- Apply difficulty multiplier to scores
- Use in ranking calculation
- Show difficulty-adjusted scores

**Impact**:
- ✅ Fairer rankings
- ✅ Rewards harder cases

**Effort**: Low (1 day)

---

### Recommendation 5: Add Audit System ⭐⭐⭐

**What**: Automated audit capabilities

**How**:
- Create AuditService
- Weekly automated checks
- Flag issues for review
- Generate reports

**Impact**:
- ✅ Quality assurance
- ✅ System improvement

**Effort**: Medium (2-3 days)

---

### Recommendation 6: Add Adaptive Probing ⭐⭐⭐

**What**: Adapt examiner probing based on performance

**How**:
- Track recent performance
- Adjust examiner questions
- Probe deeper if doing well
- Provide guidance if struggling

**Impact**:
- ✅ Better assessment
- ✅ Personalized experience

**Effort**: Low (1-2 days)

---

## Implementation Impact

### High-Value, Low-Impact (Do First)

1. **Cohort Normalization** - High value, low effort, no breaking changes
2. **Difficulty Scaling** - High value, low effort, no breaking changes
3. **Audit System** - High value, low effort, new feature

**Timeline**: 1 week

---

### High-Value, Medium-Impact (Do Second)

4. **Clarification System** - High value, medium effort, affects dialogue flow
5. **Per-Turn Scoring** - High value, medium effort, affects evaluation

**Timeline**: 1-2 weeks

---

### Medium-Value, Low-Impact (Do Third)

6. **Adaptive Probing** - Medium value, low effort, enhances examiner
7. **Question-by-Question Breakdown** - Medium value, low effort, display only

**Timeline**: 1 week

---

## Recommended Integration Strategy

### Phase 1: Quick Wins (Week 1)

**Add without breaking changes**:
1. Cohort normalization for ranking
2. Difficulty scaling in scoring
3. Audit system (new feature)

**Result**: Better ranking and quality assurance

---

### Phase 2: Enhancement (Week 2-3)

**Add with careful integration**:
4. Clarification system
5. Per-turn scoring (4 dimensions)

**Result**: Fairer evaluation and better transparency

---

### Phase 3: Polish (Week 4)

**Add enhancements**:
6. Adaptive probing
7. Per-turn breakdown in results

**Result**: Better user experience

---

## What NOT to Adopt

### ❌ **Question Bank Model**
- **Reason**: Our phase-based model is more realistic and matches oral boards format
- **Keep**: Our dynamic dialogue approach

### ❌ **Fixed Question Selection**
- **Reason**: Our examiner asks probing questions naturally
- **Keep**: Our contextual examiner responses

### ❌ **20 Questions Per Session**
- **Reason**: Our 18-turn limit is more realistic
- **Keep**: Our turn-based approach

---

## Summary: Best Strategies to Adopt

### **Must Adopt** (High Value, Manageable Impact)

1. ✅ **Cohort Normalization** - Fair ranking
2. ✅ **Difficulty Scaling** - Fair scoring
3. ✅ **Clarification System** - Fairness and transparency
4. ✅ **Per-Turn Scoring** - Transparency and learning

### **Should Adopt** (High Value, Some Impact)

5. ✅ **Audit System** - Quality assurance
6. ✅ **Adaptive Probing** - Better assessment

### **Nice to Have** (Medium Value)

7. ✅ **Question-by-Question Breakdown** - Better UX
8. ✅ **Admin Override** - Quality control

---

## Decision Framework

### Questions to Answer

1. **Clarification System**: 
   - Do we want explicit clarification rounds?
   - Or keep natural probing?
   - **Recommendation**: Add explicit clarification for fairness

2. **Per-Turn Scoring**:
   - Score each turn or only at end?
   - **Recommendation**: Score each turn for transparency

3. **4 Dimensions vs 6 Domains**:
   - Use 4 dimensions for per-turn, 6 domains for overall?
   - **Recommendation**: Both (4 per turn, 6 overall)

4. **Cohort Normalization**:
   - Use for ranking or also for pass/fail?
   - **Recommendation**: Use for ranking only, keep raw scores for pass/fail

---

## Next Steps

1. **Review Recommendations**: Decide which to adopt
2. **Prioritize**: Based on value and effort
3. **Update Migration Plan**: Incorporate chosen strategies
4. **Implement**: Start with quick wins (cohort normalization, difficulty scaling)

---

**Status**: ✅ **Analysis Complete - Ready for Decision**

**Recommendation**: Adopt clarification system, cohort normalization, difficulty scaling, and per-turn scoring

