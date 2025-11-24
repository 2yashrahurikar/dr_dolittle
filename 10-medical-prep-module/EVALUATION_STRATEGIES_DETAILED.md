# Evaluation Strategies: Detailed Explanation

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Detailed Documentation (For Future Implementation)  
**Source**: different-approach.md

---

## Table of Contents

1. [Cohort Normalization](#cohort-normalization)
2. [Difficulty Scaling](#difficulty-scaling)
3. [4-Dimension Evaluation Model](#4-dimension-evaluation-model)
4. [Explicit Clarification System](#explicit-clarification-system)
5. [Per-Turn Scoring](#per-turn-scoring)
6. [Adaptive Question Selection](#adaptive-question-selection)
7. [Audit Capabilities](#audit-capabilities)

---

## Cohort Normalization

### What It Is

**Cohort Normalization** is a statistical method that adjusts scores to account for differences in difficulty between cases and ensures fair ranking across different test scenarios.

### Why It's Needed

**Problem**: 
- Case A (Easy): Average score = 90/100
- Case B (Hard): Average score = 70/100
- User who scores 85 on Case A vs User who scores 75 on Case B
- Who performed better? Raw scores suggest Case A user, but Case B was harder!

**Solution**: Normalize scores within each case cohort so they're comparable.

---

### How It Works (Step-by-Step)

#### Step 1: Collect Cohort Data

```python
# For a specific case, collect all user scores
case_id = "knee_hw_exposure_mssa_v1"
all_scores = [
    85.0,  # User 1
    90.0,  # User 2
    75.0,  # User 3
    88.0,  # User 4
    82.0,  # User 5
    ...
]

# Calculate cohort statistics
mean = 84.0  # Average score for this case
std_dev = 5.2  # Standard deviation
```

#### Step 2: Calculate Z-Score

**Z-Score Formula**:
```
Z = (User's Raw Score - Cohort Mean) / Cohort Standard Deviation
```

**Example**:
```python
user_raw_score = 88.0
cohort_mean = 84.0
cohort_std_dev = 5.2

z_score = (88.0 - 84.0) / 5.2
        = 4.0 / 5.2
        = 0.77
```

**Interpretation**:
- Z = 0 → User scored exactly at the mean
- Z > 0 → User scored above average
- Z < 0 → User scored below average
- Z = 1 → User scored 1 standard deviation above mean (top ~16%)
- Z = 2 → User scored 2 standard deviations above mean (top ~2%)

#### Step 3: Convert to Percentile

**Percentile Formula**:
```
Percentile = NormalCDF(Z) × 100
```

**NormalCDF** = Cumulative Distribution Function of Normal Distribution

**Example**:
```python
z_score = 0.77
percentile = normal_cdf(0.77) * 100
           = 0.7794 * 100
           = 77.94
```

**Interpretation**: User scored better than 77.94% of other users who took this case.

#### Step 4: Convert to User-Friendly Score

**Final Score Formula**:
```
FinalScore = 50 + 10 × Z
```

**Why This Formula?**:
- Mean = 50 (when Z = 0)
- Standard Deviation = 10 (intuitive scale)
- Range: Typically 20-80 (most users)
- Easy to understand (like SAT scores)

**Example**:
```python
z_score = 0.77
final_score = 50 + 10 * 0.77
            = 50 + 7.7
            = 57.7
```

**Interpretation**: User's normalized score is 57.7/100 (above average).

---

### Real-World Example

**Scenario**: Two users take different cases

**User A**:
- Case: "Easy Case" (average difficulty)
- Raw Score: 85/100
- Cohort Mean: 80
- Cohort Std Dev: 8
- Z-Score: (85 - 80) / 8 = 0.625
- Percentile: 73.4%
- Final Score: 50 + 10 × 0.625 = 56.25

**User B**:
- Case: "Hard Case" (difficult)
- Raw Score: 75/100
- Cohort Mean: 65
- Cohort Std Dev: 10
- Z-Score: (75 - 65) / 10 = 1.0
- Percentile: 84.1%
- Final Score: 50 + 10 × 1.0 = 60.0

**Comparison**:
- Raw scores: User A (85) > User B (75) ❌ Misleading
- Normalized: User B (60.0) > User A (56.25) ✅ Correct (User B did better relative to their case difficulty)

---

### Implementation Details

#### Cohort Definition

**Option 1: Per-Case Cohort** (Recommended)
```python
# All users who took the same case
cohort = all_users_who_took_case(case_id)
```

**Option 2: Time-Window Cohort**
```python
# All users who took the case in the last 30 days
cohort = all_users_who_took_case(case_id, time_window=30_days)
```

**Option 3: Rolling Cohort**
```python
# Last N users who took the case
cohort = last_n_users_who_took_case(case_id, n=100)
```

#### Handling Small Cohorts

**Problem**: If only 3 users took a case, statistics are unreliable.

**Solution**: Use historical data
```python
if cohort_size < 10:
    # Use historical rolling statistics
    historical_scores = get_historical_scores(case_id, last_n=100)
    mean = statistics.mean(historical_scores)
    std_dev = statistics.stdev(historical_scores)
    flag_low_confidence = True
```

#### Outlier Handling

**Problem**: One user scoring 20/100 when everyone else scores 80+ skews statistics.

**Solution**: Exclude outliers
```python
# Exclude scores > 3 standard deviations from mean
outliers = [score for score in scores if abs(score - mean) > 3 * std_dev]
clean_scores = [score for score in scores if score not in outliers]
```

---

### Benefits

1. **Fairness**: Users taking harder cases aren't penalized
2. **Comparability**: Can compare users across different cases
3. **Transparency**: Clear percentile ranking
4. **Statistical Rigor**: Proper normalization

### Limitations

1. **Requires Sufficient Data**: Need enough users per case for reliable statistics
2. **Case Difficulty Must Vary**: If all cases are same difficulty, normalization doesn't help
3. **Time Sensitivity**: Cohort statistics change over time

---

## Difficulty Scaling

### What It Is

**Difficulty Scaling** adjusts scores to reward correct answers on harder cases more than on easier cases.

### Why It's Needed

**Problem**:
- Getting 80/100 on an "Expert" case should be worth more than 80/100 on a "Beginner" case
- Current system treats all scores equally regardless of case difficulty

**Solution**: Multiply scores by a difficulty factor.

---

### How It Works

#### Difficulty Levels

```python
difficulty_map = {
    "Beginner": 1,
    "Intermediate": 2,
    "Advanced": 3,
    "Expert": 4
}
```

#### Scaling Formula

**From different-approach.md**:
```
NormQ = QScore × (5 / difficulty_level)
```

**Example**:
```python
# User scores 80/100 on different cases

# Beginner case (difficulty = 1)
scaled_score = 80 × (5 / 1) = 80 × 5 = 400

# Intermediate case (difficulty = 2)
scaled_score = 80 × (5 / 2) = 80 × 2.5 = 200

# Advanced case (difficulty = 3)
scaled_score = 80 × (5 / 3) = 80 × 1.67 = 133.6

# Expert case (difficulty = 4)
scaled_score = 80 × (5 / 4) = 80 × 1.25 = 100
```

**Wait, this doesn't make sense!** The formula from different-approach.md seems backwards (harder cases get lower multipliers).

**Better Formula** (corrected):
```
NormQ = QScore × (difficulty_level / base_difficulty)
```

**Or**:
```
NormQ = QScore × (1 + (difficulty_level - 1) × bonus_factor)
```

**Example with corrected formula**:
```python
# Base difficulty = 2 (Intermediate)
# Bonus factor = 0.1 (10% per difficulty level)

# Beginner (difficulty = 1)
scaled = 80 × (1 + (1 - 1) × 0.1) = 80 × 1.0 = 80

# Intermediate (difficulty = 2)
scaled = 80 × (1 + (2 - 1) × 0.1) = 80 × 1.1 = 88

# Advanced (difficulty = 3)
scaled = 80 × (1 + (3 - 1) × 0.1) = 80 × 1.2 = 96

# Expert (difficulty = 4)
scaled = 80 × (1 + (4 - 1) × 0.1) = 80 × 1.3 = 104
```

**This makes more sense**: Harder cases get bonus points.

---

### Alternative: Multiplicative Scaling

**Formula**:
```
ScaledScore = RawScore × DifficultyMultiplier

DifficultyMultiplier:
- Beginner: 0.9 (slight penalty)
- Intermediate: 1.0 (baseline)
- Advanced: 1.1 (10% bonus)
- Expert: 1.2 (20% bonus)
```

**Example**:
```python
# User scores 80/100

# Beginner
scaled = 80 × 0.9 = 72

# Intermediate
scaled = 80 × 1.0 = 80

# Advanced
scaled = 80 × 1.1 = 88

# Expert
scaled = 80 × 1.2 = 96
```

---

### When to Apply

**Option 1: Apply to Overall Score**
```python
overall_score = calculate_weighted_score(domain_scores, rubric)
scaled_score = overall_score × difficulty_multiplier
```

**Option 2: Apply to Each Domain**
```python
scaled_domains = {}
for domain, score in domain_scores.items():
    scaled_domains[domain] = score × difficulty_multiplier
overall_score = calculate_weighted_score(scaled_domains, rubric)
```

**Option 3: Apply in Ranking Only**
```python
# Keep raw score for pass/fail
raw_score = calculate_weighted_score(domain_scores, rubric)

# Use scaled score for ranking
scaled_score = raw_score × difficulty_multiplier
ranking_score = scaled_score  # Use for ranking
```

**Recommendation**: Option 3 (apply in ranking only, keep raw for pass/fail)

---

### Benefits

1. **Rewards Challenge**: Encourages users to take harder cases
2. **Fair Ranking**: Harder cases contribute more to ranking
3. **Motivation**: Incentivizes skill development

### Limitations

1. **Difficulty Must Be Accurate**: If difficulty is mislabeled, scaling is unfair
2. **Can Inflate Scores**: Need to cap at 100 or handle overflow
3. **Subjective**: Difficulty levels are somewhat subjective

---

## 4-Dimension Evaluation Model

### What It Is

Instead of evaluating by clinical domains (Diagnosis, Workup, etc.), evaluate each response on 4 universal dimensions:

1. **CC (Clinical Correctness)**: 40% weight
2. **RJ (Reasoning & Justification)**: 25% weight
3. **SD (Safety & Decision-making)**: 20% weight
4. **CL (Clarity & Communication)**: 15% weight

### Why It's Different

**Our Current Model**:
- 6 domains (Diagnosis, Workup, Op Plan, Technique, Complication, Post-op)
- Domain-specific evaluation
- Phase-based (each phase maps to a domain)

**4-Dimension Model**:
- 4 universal dimensions
- Applies to ANY response
- Not phase-specific

---

### Dimension Details

#### 1. Clinical Correctness (CC) - 40%

**What It Measures**:
- Correctness of medical facts
- Recognized treatment options
- Correct procedures
- Medical accuracy

**How It's Scored**:
```python
def score_clinical_correctness(response, rubric_key_points):
    """
    Score based on rubric key points present.
    
    Returns: 0-100
    """
    matches = 0
    total_points = len(rubric_key_points)
    
    for point in rubric_key_points:
        if point_detected_in_response(point, response):
            matches += 1
    
    # Penalize contradictions
    contradictions = detect_contradictions(response, rubric)
    penalty = contradictions * 10
    
    score = (matches / total_points) * 100 - penalty
    return max(0, min(100, score))
```

**Example**:
```python
rubric_key_points = [
    "IV antibiotics",
    "cover gram-positive",
    "MRSA coverage",
    "deep cultures",
    "tetanus update"
]

response = "I would start IV vancomycin to cover MRSA, obtain deep cultures, and update tetanus"

# Matches: 4 out of 5
# Contradictions: 0
# Score: (4/5) × 100 = 80
```

---

#### 2. Reasoning & Justification (RJ) - 25%

**What It Measures**:
- Explains WHY a step is chosen
- Shows causal logic
- Stepwise planning
- Rationale for decisions

**How It's Scored**:
```python
def score_reasoning_justification(response):
    """
    Score based on presence of rationale.
    
    Returns: 0-100
    """
    score = 0
    
    # Check for causal language
    if has_causal_language(response):  # "because", "due to", "since"
        score += 30
    
    # Check for logical chains
    if has_logical_chain(response):  # "First... then... finally"
        score += 30
    
    # Check for prioritization
    if has_prioritization(response):  # "most important", "first priority"
        score += 20
    
    # Check for alternatives considered
    if mentions_alternatives(response):
        score += 20
    
    return min(100, score)
```

**Example**:
```python
response = "I would start IV antibiotics because the patient has exposed hardware with signs of infection. First, I would cover gram-positive organisms including MRSA since this is a common pathogen in hardware infections. Then I would obtain deep cultures before redosing antibiotics."

# Causal language: ✓ ("because", "since")
# Logical chain: ✓ ("First... then")
# Prioritization: ✓ ("First")
# Score: 30 + 30 + 20 = 80
```

---

#### 3. Safety & Decision-making (SD) - 20%

**What It Measures**:
- Patient safety awareness
- Contraindications mentioned
- Red flags recognized
- Immediate priorities
- Risk mitigation

**How It's Scored**:
```python
def score_safety_decision_making(response, case_context):
    """
    Score based on safety awareness.
    
    Returns: 0-100
    """
    score = 0
    
    # Check for safety keywords
    safety_keywords = [
        "airway", "breathing", "circulation",
        "hemorrhage control", "infection prevention",
        "allergy", "contraindication", "risk"
    ]
    
    matches = count_keyword_matches(response, safety_keywords)
    score += min(40, matches * 10)  # Up to 40 points
    
    # Check for prioritization of safety
    if safety_prioritized(response):
        score += 30
    
    # Check for risk mitigation
    if mentions_risk_mitigation(response):
        score += 30
    
    return min(100, score)
```

**Example**:
```python
response = "First, I would ensure the patient's airway and breathing are stable. Then I would control any active hemorrhage. I would check for allergies before starting antibiotics, especially given the patient's history."

# Safety keywords: "airway", "breathing", "hemorrhage", "allergies"
# Safety prioritized: ✓ ("First")
# Risk mitigation: ✓ (check allergies)
# Score: 40 + 30 + 30 = 100
```

---

#### 4. Clarity & Communication (CL) - 15%

**What It Measures**:
- How clearly the response is expressed
- Sentence structure
- Completeness
- Whether meaning was clarified

**How It's Scored**:
```python
def score_clarity_communication(response, clarification_used):
    """
    Score based on clarity and communication quality.
    
    Returns: 0-100
    """
    score = 100
    
    # Check sentence structure
    if has_poor_structure(response):
        score -= 20
    
    # Check completeness
    if is_incomplete(response):
        score -= 20
    
    # Penalty for needing clarification
    if clarification_used:
        score -= 10  # Small penalty
    
    # Check for clarity
    if is_unclear(response):
        score -= 30
    
    return max(0, score)
```

**Example**:
```python
response = "I would start IV antibiotics covering gram-positive organisms, obtain deep cultures, and update tetanus if needed."

# Good structure: ✓
# Complete: ✓
# Clear: ✓
# No clarification needed: ✓
# Score: 100
```

---

### Combining Dimensions

**QScore Formula**:
```
QScore = 0.40 × CC + 0.25 × RJ + 0.20 × SD + 0.15 × CL
```

**Example**:
```python
cc_score = 80  # Clinical Correctness
rj_score = 85  # Reasoning & Justification
sd_score = 90  # Safety & Decision-making
cl_score = 95  # Clarity & Communication

q_score = 0.40 × 80 + 0.25 × 85 + 0.20 × 90 + 0.15 × 95
        = 32 + 21.25 + 18 + 14.25
        = 85.5
```

---

### How to Use in Our System

**Option 1: Per-Turn Scoring**
- Score each turn using 4 dimensions
- Aggregate turns to get domain scores
- Use 6 domains for overall evaluation

**Option 2: Dual Scoring**
- Score each turn: 4 dimensions (for transparency)
- Score overall: 6 domains (for clinical evaluation)
- Show both in results

**Option 3: Map to Domains**
- Use 4 dimensions to evaluate
- Map results to 6 domains for display
- Example: CC + RJ → Op Plan domain

**Recommendation**: Option 2 (dual scoring - show both)

---

## Explicit Clarification System

### What It Is

A structured system where the examiner explicitly asks for clarification when a candidate's response is ambiguous, before penalizing them.

### Why It's Needed

**Problem**: 
- Candidate says "I would use a flap" (which flap? local? free?)
- System penalizes for not being specific
- But candidate might have meant the correct flap, just didn't specify

**Solution**: Ask for clarification first, then score based on clarified response.

---

### How It Works

#### Step 1: Detect Need for Clarification

**Triggers**:
1. **Understanding Confidence < 70%**: System not confident it understood the response
2. **Ambiguous Keywords**: Response contains ambiguous terms
3. **Contradictions**: Response contains contradictory statements
4. **Missing Critical Elements**: Safety-critical items missing but might be implied

**Detection Logic**:
```python
async def should_clarify(
    response: str,
    rubric_key_points: List[str],
    confidence_threshold: float = 0.70
) -> Tuple[bool, str]:
    """
    Determine if clarification is needed.
    
    Returns:
        (needs_clarification: bool, reason: str)
    """
    # Check understanding confidence
    confidence = calculate_understanding_confidence(response, rubric_key_points)
    if confidence < confidence_threshold:
        return (True, "low_confidence")
    
    # Check for ambiguities
    ambiguities = detect_ambiguities(response)
    if ambiguities:
        return (True, "ambiguous")
    
    # Check for contradictions
    if has_contradictions(response):
        return (True, "contradiction")
    
    # Check for missing critical elements
    if missing_critical_safety_elements(response, rubric):
        return (True, "missing_critical")
    
    return (False, None)
```

---

#### Step 2: Generate Clarification Question

**Clarification Design Principles**:
- **Targeted**: Ask about specific ambiguity
- **Short**: One clear question
- **Neutral**: Don't lead the candidate
- **Specific**: Ask for concrete details

**Examples**:
```python
# Ambiguous: "I would use a flap"
clarification = "Do you mean a local flap or a free flap for this defect?"

# Missing detail: "I would start antibiotics"
clarification = "Which antibiotics would you choose and why?"

# Contradiction: "I would retain the hardware" (but earlier said "remove")
clarification = "You mentioned removing the hardware earlier, but now say retaining. Can you clarify your final decision?"

# Missing safety: No mention of tetanus
clarification = "The patient's tetanus status is unknown. How would you handle this?"
```

**Generation Logic**:
```python
async def generate_clarification(
    response: str,
    ambiguity_type: str,
    rubric: Rubric
) -> str:
    """Generate clarification question"""
    
    if ambiguity_type == "ambiguous":
        # Identify ambiguous term
        ambiguous_term = identify_ambiguous_term(response)
        return f"Can you clarify what you mean by '{ambiguous_term}'?"
    
    elif ambiguity_type == "missing_critical":
        # Identify missing element
        missing = identify_missing_critical_element(response, rubric)
        return f"You haven't mentioned {missing}. How would you handle this?"
    
    elif ambiguity_type == "contradiction":
        # Identify contradiction
        contradiction = identify_contradiction(response)
        return f"You mentioned {contradiction}. Can you clarify your final approach?"
    
    else:
        return "Can you provide more detail about your approach?"
```

---

#### Step 3: Handle Clarification Response

**Clarification Rounds**:
- Maximum 2 clarification rounds per response
- If still ambiguous after 2 rounds, score with penalties

**Flow**:
```
Candidate Response
    ↓
System: Needs clarification?
    ├─→ No → Score normally
    └─→ Yes → Ask clarification question
            ↓
        Candidate Clarification Response
            ↓
        System: Still ambiguous?
            ├─→ No → Score based on clarified response
            └─→ Yes → Ask second clarification
                    ↓
                Candidate Second Clarification
                    ↓
                System: Score with penalties if still unclear
```

---

#### Step 4: Adjust Scoring Based on Clarification

**If Clarification Successful** (ambiguity resolved):
```python
# Score based on clarified response
cc_score = score_clinical_correctness(clarified_response, rubric)
rj_score = score_reasoning(clarified_response)

# Small penalty for needing clarification (clarity dimension only)
cl_score = 90  # Reduced from 100 because clarification was needed

# CC and RJ scored normally (no penalty)
```

**If Clarification Failed** (still ambiguous):
```python
# Apply penalties
cc_score = score_clinical_correctness(original_response, rubric) * 0.5  # 50% reduction
rj_score = score_reasoning(original_response) * 0.5  # 50% reduction

# Safety score reduced if missing critical items
if missing_safety_critical:
    sd_score = score_safety(original_response) * 0.7  # 30% reduction
```

---

### Clarification Logging

**What to Log**:
```python
clarification_log = {
    "turn_number": 5,
    "original_response": "I would use a flap",
    "clarification_question": "Do you mean a local flap or a free flap?",
    "clarification_response": "Medial gastrocnemius rotational flap",
    "clarification_round": 1,
    "successful": True,
    "timestamp": "2025-01-15T10:30:00Z"
}
```

**Use Cases**:
- Audit trail
- Fairness checks
- Question improvement (high clarification rate → review question)

---

### Benefits

1. **Fairness**: Candidates get chance to clarify before penalized
2. **Language Tolerance**: Non-native speakers benefit
3. **Transparency**: Clear when clarification was needed
4. **Quality Improvement**: High clarification rates flag problematic questions

### Limitations

1. **Adds Turns**: Clarifications count toward turn limit
2. **Can Be Gamed**: Users might intentionally be vague to get hints
3. **Complexity**: Adds complexity to dialogue flow

---

## Per-Turn Scoring

### What It Is

Score each individual turn/response instead of only scoring at the end of the case.

### Why It's Valuable

**Current Approach**: Score entire session at end
- Candidate doesn't know how they're doing during the case
- Hard to identify which specific responses were good/bad

**Per-Turn Scoring**: Score each response immediately
- Candidate can see progress
- Clear which responses were good/bad
- More actionable feedback

---

### How It Works

#### Score Each Turn

```python
# After each candidate response
turn_score = await score_turn(
    turn=turn_log,
    phase=current_phase,
    case=case
)

# Store with turn
turn_log.scores = {
    "cc": 85,
    "rj": 80,
    "sd": 90,
    "cl": 95,
    "q_score": 86.5
}
```

#### Aggregate to Session Score

**Option 1: Simple Average**
```python
session_score = mean([turn.q_score for turn in all_turns])
```

**Option 2: Weighted Average** (recent turns weighted more)
```python
weights = [1.0, 1.0, 1.1, 1.1, 1.2, ...]  # Later turns weighted more
session_score = weighted_mean(turn_scores, weights)
```

**Option 3: Phase-Weighted**
```python
# Weight by phase importance
phase_weights = {
    "Workup": 0.15,
    "Op Plan": 0.25,
    "Intraop": 0.20,
    ...
}
session_score = weighted_mean_by_phase(turn_scores, phase_weights)
```

---

### Display in Results

**Per-Turn Breakdown**:
```json
{
  "overall_score": 86.35,
  "per_turn_scores": [
    {
      "turn": 1,
      "phase": "Workup",
      "response": "I would start IV antibiotics...",
      "scores": {
        "cc": 90,
        "rj": 85,
        "sd": 80,
        "cl": 88,
        "q_score": 86.5
      },
      "clarifications_used": 0
    },
    {
      "turn": 2,
      "phase": "Workup",
      "response": "What's the physical exam?",
      "scores": {
        "cc": 100,  // Information request, not scored
        "rj": 100,
        "sd": 100,
        "cl": 100,
        "q_score": 100
      }
    },
    ...
  ]
}
```

---

## Adaptive Question Selection

### What It Is

Select the next question based on the candidate's recent performance, adapting difficulty to probe deeper or provide recovery opportunities.

### How It Works

#### Performance Tracking

```python
# Track recent performance
recent_scores = [turn.q_score for turn in last_5_turns]
average_recent = mean(recent_scores)
```

#### Selection Logic

```python
def select_next_question(
    recent_performance: float,
    available_questions: List[Question],
    current_domain: str
) -> Question:
    """
    Select next question based on performance.
    """
    if recent_performance > 0.85:  # High threshold
        # Select slightly harder question
        # Probe deeper in same domain
        return select_harder_question(available_questions, current_domain)
    
    elif recent_performance < 0.60:  # Low threshold
        # Select easier question
        # Provide recovery opportunity
        return select_easier_question(available_questions, current_domain)
    
    else:  # Medium performance
        # Select same difficulty
        # Sample breadth
        return select_same_difficulty(available_questions, current_domain)
```

#### Domain Coverage Priority

```python
# Don't focus only on same domain
if questions_in_current_domain > 3:
    # Switch to different domain
    return select_question_from_different_domain(available_questions)
```

---

### In Our Context (Phase-Based)

**Adaptive Probing** (instead of question selection):
```python
def determine_probing_strategy(
    recent_performance: float,
    current_phase: str
) -> str:
    """Adapt examiner probing based on performance"""
    
    if recent_performance > 0.85:
        return "deep_probe"  # Ask harder, more specific questions
    elif recent_performance < 0.60:
        return "guidance"  # Provide more guidance, ask foundational questions
    else:
        return "standard"  # Standard probing
```

**Example**:
```python
# Candidate doing well (recent scores: 90, 88, 92)
# Examiner: "Good. Now, walk me through the specific landmarks for the medial gastrocnemius flap harvest, including how you would identify and protect the sural nerve."

# Candidate struggling (recent scores: 55, 60, 58)
# Examiner: "Let's step back. Can you explain why we would use a flap for coverage in this case?"
```

---

## Audit Capabilities

### What It Is

Automated system checks to ensure fairness, quality, and identify issues.

### Weekly Audit Checks

#### 1. Score Distribution Fairness

**Check**: Are scores normally distributed? Any bias?

```python
def check_score_distribution(case_id: str):
    """Check if score distribution is fair"""
    scores = get_all_scores(case_id)
    
    # Check for normal distribution
    is_normal = shapiro_wilk_test(scores)  # Statistical test
    
    # Check for skew
    skewness = calculate_skewness(scores)
    if abs(skewness) > 1.0:  # Highly skewed
        flag_for_review("Score distribution is skewed")
    
    # Check for outliers
    outliers = detect_outliers(scores)
    if len(outliers) > len(scores) * 0.05:  # >5% outliers
        flag_for_review("High number of outliers")
```

---

#### 2. Clarification Frequency

**Check**: Which questions/cases require frequent clarification?

```python
def check_clarification_frequency():
    """Flag questions with high clarification rates"""
    for question in all_questions:
        clarification_rate = question.clarifications_count / question.attempts_count
        
        if clarification_rate > 0.30:  # >30% need clarification
            flag_for_review(
                question_id=question.id,
                reason="High clarification rate",
                rate=clarification_rate
            )
```

**Action**: Review question wording, make it clearer, or remove if problematic.

---

#### 3. Item Discrimination

**Check**: Do questions separate high and low performers?

```python
def check_item_discrimination():
    """Check if questions discriminate between performers"""
    for question in all_questions:
        high_performers_scores = get_scores_for_question(
            question_id=question.id,
            user_performance="high"  # Top 25%
        )
        low_performers_scores = get_scores_for_question(
            question_id=question.id,
            user_performance="low"  # Bottom 25%
        )
        
        high_avg = mean(high_performers_scores)
        low_avg = mean(low_performers_scores)
        
        discrimination = high_avg - low_avg
        
        if discrimination < 10:  # Low discrimination
            flag_for_review(
                question_id=question.id,
                reason="Poor discrimination",
                discrimination=discrimination
            )
```

**Interpretation**:
- High discrimination (>20): Good question, separates performers
- Low discrimination (<10): Poor question, everyone scores similarly
- Negative discrimination: Question is backwards (low performers score higher!)

---

#### 4. Demographic Parity

**Check**: Are scores fair across demographics? (if data available)

```python
def check_demographic_parity():
    """Check for demographic bias"""
    # Group by demographic (if data available)
    groups = {
        "native_speakers": get_scores(demographic="native"),
        "non_native_speakers": get_scores(demographic="non_native")
    }
    
    # Statistical test for difference
    p_value = t_test(groups["native_speakers"], groups["non_native_speakers"])
    
    if p_value < 0.05:  # Significant difference
        flag_for_review(
            reason="Demographic disparity detected",
            p_value=p_value
        )
```

**Note**: Only for analysis, NOT for scoring adjustments.

---

### Audit Report

**Weekly Audit Report**:
```json
{
  "audit_date": "2025-01-15",
  "checks": {
    "score_distribution": {
      "status": "pass",
      "skewness": 0.2,
      "outliers": 2
    },
    "clarification_frequency": {
      "status": "warning",
      "flagged_questions": [
        {
          "question_id": "q123",
          "clarification_rate": 0.45,
          "action": "review_required"
        }
      ]
    },
    "item_discrimination": {
      "status": "pass",
      "low_discrimination_count": 0
    },
    "demographic_parity": {
      "status": "pass",
      "p_value": 0.12
    }
  },
  "recommendations": [
    "Review question q123 - high clarification rate (45%)"
  ]
}
```

---

## Summary: What Each Strategy Actually Does

### Cohort Normalization
**What**: Adjusts scores to account for case difficulty differences
**How**: Z-scores, percentiles, final score = 50 + 10×Z
**Result**: Fair ranking across different cases

### Difficulty Scaling
**What**: Rewards harder cases with bonus points
**How**: Multiply score by difficulty factor (1.0-1.3)
**Result**: Harder cases worth more in ranking

### 4-Dimension Evaluation
**What**: Score each response on 4 universal dimensions
**How**: CC (40%) + RJ (25%) + SD (20%) + CL (15%)
**Result**: More granular, transparent scoring

### Explicit Clarification
**What**: System asks for clarification before penalizing
**How**: Detect ambiguity → Ask question → Adjust scoring
**Result**: Fairer evaluation, better for non-native speakers

### Per-Turn Scoring
**What**: Score each response immediately
**How**: Score each turn, aggregate to session score
**Result**: Transparency, actionable feedback

### Adaptive Selection
**What**: Adjust difficulty based on performance
**How**: High performance → harder questions, Low → easier
**Result**: Personalized assessment

### Audit Capabilities
**What**: Automated quality checks
**How**: Weekly checks for fairness, discrimination, etc.
**Result**: System quality assurance

---

**Status**: ✅ **Documentation Complete - Ready for Future Implementation**

**Next**: Proceed with Phase 1 of LangGraph migration

