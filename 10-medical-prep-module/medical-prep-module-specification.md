# Medical Test Preparation Module - Specification

## Overview

The Medical Test Preparation Module is a Proof of Concept (POC) system that provides medical students and professionals with scenario-based assessments. Users take medical tests with realistic scenarios, submit their answers, and receive AI-powered grading with detailed feedback and global ranking.

## Table of Contents

1. [System Overview](#system-overview)
2. [Core Features](#core-features)
3. [Technical Architecture](#technical-architecture)
4. [Grading System Design](#grading-system-design)
5. [Database Schema](#database-schema)
6. [API Specification](#api-specification)
7. [Implementation Plan](#implementation-plan)
8. [Success Metrics](#success-metrics)

---

## System Overview

### Vision
Create an unbiased, consistent, and comprehensive medical assessment platform that helps medical professionals prepare for real-world scenarios through AI-powered evaluation and global ranking.

### Target Users
- **Medical Students** - Preparing for exams and clinical rotations
- **Residents** - Practicing diagnostic and treatment scenarios
- **Attending Physicians** - Continuing education and skill assessment
- **Medical Educators** - Creating and managing assessment content

### Key Value Propositions
- **Realistic Medical Scenarios** - Based on actual clinical cases
- **AI-Powered Grading** - Consistent, unbiased evaluation
- **Global Ranking System** - Competitive learning environment
- **Detailed Feedback** - Learning-focused assessment
- **Progress Tracking** - Individual and cohort analytics

---

## Core Features

### 1. Test Management System

#### Test Categories
- **Emergency Medicine** - Trauma, cardiac arrest, stroke protocols
- **Internal Medicine** - Diagnosis, treatment plans, differential diagnosis
- **Surgery** - Pre-op assessment, post-op care, complications
- **Pediatrics** - Age-specific protocols, developmental milestones
- **Psychiatry** - Mental health assessment, crisis intervention
- **Radiology** - Image interpretation, diagnostic reasoning

#### Test Structure
```typescript
interface MedicalTest {
  id: string;
  title: string;
  category: TestCategory;
  difficulty: 'Beginner' | 'Intermediate' | 'Advanced' | 'Expert';
  timeLimit: number; // minutes
  scenarios: MedicalScenario[];
  passingScore: number; // percentage
  maxAttempts: number;
  prerequisites?: string[]; // required tests
  tags: string[];
  createdBy: string;
  createdAt: Date;
  updatedAt: Date;
}
```

### 2. Medical Scenario System

#### Scenario Structure
```typescript
interface MedicalScenario {
  id: string;
  testId: string;
  title: string;
  description: string;
  patientInfo: {
    age: number;
    gender: 'Male' | 'Female' | 'Other';
    chiefComplaint: string;
    vitalSigns: VitalSigns;
    medicalHistory: string[];
    currentMedications: string[];
    allergies: string[];
  };
  clinicalData: {
    labResults: LabResult[];
    imaging: ImagingResult[];
    physicalExam: PhysicalExamFinding[];
    additionalHistory: string;
  };
  question: string;
  expectedAnswer: ExpectedAnswer;
  gradingCriteria: GradingCriteria;
  timeLimit: number; // seconds
}
```

#### Expected Answer Framework
```typescript
interface ExpectedAnswer {
  primaryDiagnosis: string;
  differentialDiagnoses: string[];
  treatmentPlan: TreatmentStep[];
  reasoning: string;
  keyPoints: string[];
  criticalActions: string[];
  contraindications: string[];
  followUp: FollowUpPlan[];
}
```

### 3. User Response System

#### Response Structure
```typescript
interface UserResponse {
  id: string;
  userId: string;
  testId: string;
  scenarioId: string;
  response: {
    diagnosis: string;
    reasoning: string;
    treatmentPlan: string[];
    additionalTests: string[];
    followUp: string;
    confidence: number; // 1-10 scale
  };
  timeSpent: number; // seconds
  submittedAt: Date;
}
```

### 4. AI Grading Engine

#### Grading Components
```typescript
interface GradingResult {
  overallScore: number; // 0-100
  componentScores: {
    diagnosticAccuracy: number;
    clinicalReasoning: number;
    treatmentAppropriateness: number;
    completeness: number;
    safety: number;
  };
  detailedFeedback: {
    strengths: string[];
    weaknesses: string[];
    suggestions: string[];
    criticalErrors: string[];
  };
  comparisonMetrics: {
    percentileRank: number;
    categoryAverage: number;
    difficultyAdjustment: number;
  };
}
```

---

## Technical Architecture

### Backend Architecture
```
server/app/
├── routes/
│   ├── medical_tests.py          # Test CRUD operations
│   ├── medical_scenarios.py      # Scenario management
│   ├── user_responses.py         # Response submission
│   ├── grading_engine.py         # AI grading system
│   └── rankings.py               # Global ranking system
├── services/
│   ├── medical_grading_service.py    # Core grading logic
│   ├── ranking_calculation.py       # Ranking algorithms
│   ├── feedback_generator.py         # AI feedback generation
│   └── analytics_service.py          # Performance analytics
├── models/
│   ├── medical_test.py
│   ├── medical_scenario.py
│   ├── user_response.py
│   ├── grading_result.py
│   └── user_ranking.py
└── utils/
    ├── medical_knowledge_base.py     # Medical knowledge validation
    ├── grading_metrics.py           # Scoring algorithms
    └── ranking_algorithms.py         # Ranking calculations
```

### Frontend Architecture
```
client/
├── app/
│   ├── medical-prep/
│   │   ├── page.tsx                # Main dashboard
│   │   ├── tests/
│   │   │   ├── [id]/page.tsx       # Test taking interface
│   │   │   └── results/page.tsx    # Results and feedback
│   │   ├── rankings/page.tsx       # Global rankings
│   │   └── analytics/page.tsx      # Personal analytics
├── components/
│   ├── medical-prep/
│   │   ├── TestCard.tsx            # Test selection cards
│   │   ├── ScenarioInterface.tsx   # Test taking interface
│   │   ├── GradingResults.tsx      # Results display
│   │   ├── RankingTable.tsx        # Rankings display
│   │   └── AnalyticsDashboard.tsx   # Performance analytics
│   └── shared/
│       ├── MedicalKnowledgeBase.tsx # Medical reference
│       └── ProgressTracker.tsx      # Progress visualization
```

---

## Grading System Design

### Core Challenge: Unbiased and Consistent Grading

The grading system is the most critical component, requiring:
- **Consistency** across different users and time periods
- **Unbiased evaluation** regardless of user demographics
- **Transparent criteria** for user trust
- **Scalable algorithms** for global ranking

### Grading Framework

#### 1. Multi-Dimensional Scoring

```typescript
interface GradingDimensions {
  diagnosticAccuracy: {
    weight: 0.30,
    criteria: [
      'Correct primary diagnosis',
      'Appropriate differential diagnoses',
      'Clinical reasoning quality'
    ]
  },
  treatmentAppropriateness: {
    weight: 0.25,
    criteria: [
      'Evidence-based treatment selection',
      'Dosage and timing accuracy',
      'Contraindication awareness'
    ]
  },
  clinicalReasoning: {
    weight: 0.20,
    criteria: [
      'Logical thought process',
      'Data interpretation accuracy',
      'Risk assessment quality'
    ]
  },
  completeness: {
    weight: 0.15,
    criteria: [
      'Comprehensive assessment',
      'Follow-up planning',
      'Patient education'
    ]
  },
  safety: {
    weight: 0.10,
    criteria: [
      'Patient safety considerations',
      'Error prevention',
      'Emergency protocols'
    ]
  }
}
```

#### 2. AI-Powered Evaluation

**Primary LLM**: GPT-4 or Claude-3.5 for medical reasoning
**Validation LLM**: Separate model for consistency checking
**Medical Knowledge Base**: Curated medical literature and guidelines

```python
class MedicalGradingEngine:
    def __init__(self):
        self.primary_llm = OpenAI(model="gpt-4")
        self.validation_llm = OpenAI(model="gpt-3.5-turbo")
        self.medical_kb = MedicalKnowledgeBase()
    
    async def grade_response(self, scenario: MedicalScenario, response: UserResponse) -> GradingResult:
        # Step 1: Extract key components from user response
        components = self.extract_response_components(response)
        
        # Step 2: Compare against expected answer
        comparison = await self.compare_with_expected(scenario.expectedAnswer, components)
        
        # Step 3: Apply grading criteria
        scores = await self.apply_grading_criteria(comparison, scenario.gradingCriteria)
        
        # Step 4: Generate detailed feedback
        feedback = await self.generate_feedback(scenario, response, scores)
        
        # Step 5: Calculate final score with normalization
        final_score = self.calculate_final_score(scores, scenario.difficulty)
        
        return GradingResult(
            overallScore=final_score,
            componentScores=scores,
            detailedFeedback=feedback,
            comparisonMetrics=self.calculate_comparison_metrics(final_score, scenario)
        )
```

#### 3. Consistency Mechanisms

**Calibration Questions**: Standard questions used to calibrate grading
**Multiple Evaluators**: Cross-validation with different LLM instances
**Human Expert Validation**: Periodic validation by medical experts
**Statistical Normalization**: Adjust for difficulty and user demographics

```python
class ConsistencyEnsurer:
    async def ensure_consistency(self, grading_result: GradingResult) -> GradingResult:
        # Cross-validation with secondary LLM
        validation_score = await self.validate_with_secondary_llm(grading_result)
        
        # Check against calibration questions
        calibration_check = await self.check_calibration_consistency(grading_result)
        
        # Apply statistical normalization
        normalized_score = self.apply_statistical_normalization(grading_result)
        
        # Flag for human review if needed
        if self.requires_human_review(grading_result, validation_score):
            grading_result.flagged_for_review = True
        
        return grading_result
```

### Grading Metrics and Statistics

#### 1. Core Metrics

**Diagnostic Accuracy Metrics**:
- Primary diagnosis correctness (binary)
- Differential diagnosis overlap (Jaccard similarity)
- Clinical reasoning quality (semantic similarity)

**Treatment Appropriateness Metrics**:
- Evidence-based treatment selection (citation matching)
- Dosage accuracy (numerical comparison)
- Timing appropriateness (temporal logic)

**Safety Metrics**:
- Contraindication detection (keyword matching)
- Risk assessment quality (risk factor identification)
- Emergency protocol adherence (protocol compliance)

#### 2. Statistical Measures

**Difficulty Adjustment**:
```python
def calculate_difficulty_adjustment(scenario: MedicalScenario, user_demographics: UserDemographics) -> float:
    base_difficulty = scenario.difficulty_score
    user_experience = user_demographics.experience_level
    category_familiarity = user_demographics.category_expertise[scenario.category]
    
    # Adjust score based on user's expected performance
    expected_performance = calculate_expected_performance(user_experience, category_familiarity)
    adjustment_factor = expected_performance / base_difficulty
    
    return adjustment_factor
```

**Consistency Measures**:
- Inter-rater reliability (when using multiple evaluators)
- Test-retest reliability (consistency over time)
- Internal consistency (Cronbach's alpha for multi-part questions)

#### 3. Ranking Algorithms

**Global Ranking System**:
```python
class RankingCalculator:
    def calculate_global_ranking(self, user_id: str) -> RankingResult:
        # Get user's performance across all tests
        user_performance = self.get_user_performance(user_id)
        
        # Calculate weighted average score
        weighted_score = self.calculate_weighted_average(user_performance)
        
        # Apply difficulty normalization
        normalized_score = self.apply_difficulty_normalization(weighted_score)
        
        # Calculate percentile rank
        percentile_rank = self.calculate_percentile_rank(normalized_score)
        
        # Determine ranking tier
        tier = self.determine_ranking_tier(percentile_rank)
        
        return RankingResult(
            globalRank=percentile_rank,
            tier=tier,
            score=normalized_score,
            testsCompleted=len(user_performance),
            lastUpdated=datetime.now()
        )
```

---

## Database Schema

### Core Tables

#### Medical Tests
```sql
CREATE TABLE medical_tests (
    id UUID PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    difficulty ENUM('Beginner', 'Intermediate', 'Advanced', 'Expert') NOT NULL,
    time_limit INTEGER NOT NULL, -- minutes
    passing_score DECIMAL(5,2) NOT NULL, -- percentage
    max_attempts INTEGER DEFAULT 3,
    prerequisites JSON, -- array of test IDs
    tags JSON, -- array of tags
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);
```

#### Medical Scenarios
```sql
CREATE TABLE medical_scenarios (
    id UUID PRIMARY KEY,
    test_id UUID REFERENCES medical_tests(id),
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    patient_info JSON NOT NULL,
    clinical_data JSON NOT NULL,
    question TEXT NOT NULL,
    expected_answer JSON NOT NULL,
    grading_criteria JSON NOT NULL,
    time_limit INTEGER NOT NULL, -- seconds
    difficulty_score DECIMAL(3,2) NOT NULL, -- 1.00 - 10.00
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

#### User Responses
```sql
CREATE TABLE user_responses (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    test_id UUID REFERENCES medical_tests(id),
    scenario_id UUID REFERENCES medical_scenarios(id),
    response JSON NOT NULL,
    time_spent INTEGER NOT NULL, -- seconds
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    grading_result JSON, -- populated after grading
    is_graded BOOLEAN DEFAULT FALSE
);
```

#### Grading Results
```sql
CREATE TABLE grading_results (
    id UUID PRIMARY KEY,
    response_id UUID REFERENCES user_responses(id),
    overall_score DECIMAL(5,2) NOT NULL,
    component_scores JSON NOT NULL,
    detailed_feedback JSON NOT NULL,
    comparison_metrics JSON NOT NULL,
    grading_model_version VARCHAR(50) NOT NULL,
    consistency_score DECIMAL(3,2), -- 0.00 - 1.00
    flagged_for_review BOOLEAN DEFAULT FALSE,
    human_reviewed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### User Rankings
```sql
CREATE TABLE user_rankings (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    global_rank INTEGER NOT NULL,
    tier ENUM('Bronze', 'Silver', 'Gold', 'Platinum', 'Diamond') NOT NULL,
    weighted_score DECIMAL(5,2) NOT NULL,
    tests_completed INTEGER NOT NULL,
    category_rankings JSON, -- rankings by category
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE(user_id)
);
```

---

## API Specification

### Test Management Endpoints

#### Get Available Tests
```http
GET /api/medical-prep/tests
Authorization: Bearer <token>
Query Parameters:
  - category: string (optional)
  - difficulty: string (optional)
  - limit: integer (default: 20)
  - offset: integer (default: 0)

Response:
{
  "tests": [
    {
      "id": "uuid",
      "title": "Emergency Medicine Fundamentals",
      "category": "Emergency Medicine",
      "difficulty": "Intermediate",
      "timeLimit": 60,
      "scenariosCount": 5,
      "passingScore": 70.0,
      "maxAttempts": 3,
      "tags": ["trauma", "cardiac", "stroke"],
      "userProgress": {
        "attemptsUsed": 1,
        "bestScore": 85.5,
        "lastAttempted": "2024-01-15T10:30:00Z"
      }
    }
  ],
  "total": 25,
  "hasMore": true
}
```

#### Start Test
```http
POST /api/medical-prep/tests/{testId}/start
Authorization: Bearer <token>

Response:
{
  "testSessionId": "uuid",
  "test": {
    "id": "uuid",
    "title": "Emergency Medicine Fundamentals",
    "timeLimit": 60,
    "scenarios": [
      {
        "id": "uuid",
        "title": "Trauma Assessment",
        "description": "A 35-year-old male presents to the ER...",
        "patientInfo": { ... },
        "clinicalData": { ... },
        "question": "What is your primary diagnosis and treatment plan?",
        "timeLimit": 720
      }
    ]
  },
  "startedAt": "2024-01-15T10:30:00Z"
}
```

### Response Submission Endpoints

#### Submit Response
```http
POST /api/medical-prep/responses
Authorization: Bearer <token>
Content-Type: application/json

Request Body:
{
  "testSessionId": "uuid",
  "scenarioId": "uuid",
  "response": {
    "diagnosis": "Acute myocardial infarction",
    "reasoning": "Based on the chest pain, elevated troponins...",
    "treatmentPlan": [
      "Aspirin 325mg PO",
      "Nitroglycerin SL",
      "Morphine 2-4mg IV"
    ],
    "additionalTests": ["ECG", "Chest X-ray", "Echocardiogram"],
    "followUp": "Monitor cardiac enzymes, consider PCI",
    "confidence": 8
  },
  "timeSpent": 420
}

Response:
{
  "responseId": "uuid",
  "status": "submitted",
  "gradingInProgress": true,
  "estimatedGradingTime": "2-3 minutes"
}
```

### Grading and Results Endpoints

#### Get Grading Results
```http
GET /api/medical-prep/responses/{responseId}/results
Authorization: Bearer <token>

Response:
{
  "gradingResult": {
    "overallScore": 87.5,
    "componentScores": {
      "diagnosticAccuracy": 90.0,
      "clinicalReasoning": 85.0,
      "treatmentAppropriateness": 88.0,
      "completeness": 82.0,
      "safety": 95.0
    },
    "detailedFeedback": {
      "strengths": [
        "Excellent diagnostic accuracy",
        "Comprehensive treatment plan"
      ],
      "weaknesses": [
        "Could have considered additional differential diagnoses"
      ],
      "suggestions": [
        "Consider ordering additional cardiac markers",
        "Document risk factors more thoroughly"
      ],
      "criticalErrors": []
    },
    "comparisonMetrics": {
      "percentileRank": 78.5,
      "categoryAverage": 72.3,
      "difficultyAdjustment": 1.05
    }
  },
  "gradedAt": "2024-01-15T10:35:00Z",
  "gradingModelVersion": "v2.1.0"
}
```

### Ranking Endpoints

#### Get Global Rankings
```http
GET /api/medical-prep/rankings
Authorization: Bearer <token>
Query Parameters:
  - category: string (optional)
  - tier: string (optional)
  - limit: integer (default: 50)
  - offset: integer (default: 0)

Response:
{
  "rankings": [
    {
      "rank": 1,
      "userId": "uuid",
      "displayName": "Dr. Sarah Johnson",
      "tier": "Diamond",
      "weightedScore": 94.2,
      "testsCompleted": 45,
      "categoryRankings": {
        "Emergency Medicine": 1,
        "Internal Medicine": 3,
        "Surgery": 2
      }
    }
  ],
  "userRanking": {
    "rank": 156,
    "tier": "Gold",
    "weightedScore": 78.5,
    "testsCompleted": 12
  },
  "total": 1250
}
```

---

## Implementation Plan

### Phase 1: Core Infrastructure (Week 1-2)
- [ ] Database schema implementation
- [ ] Basic API endpoints for tests and scenarios
- [ ] User authentication and authorization
- [ ] Basic frontend test interface

### Phase 2: Grading Engine (Week 3-4)
- [ ] AI grading service implementation
- [ ] Medical knowledge base integration
- [ ] Consistency mechanisms
- [ ] Feedback generation system

### Phase 3: Ranking System (Week 5-6)
- [ ] Global ranking algorithms
- [ ] Tier calculation system
- [ ] Performance analytics
- [ ] Ranking display components

### Phase 4: Content Creation (Week 7-8)
- [ ] Medical scenario creation tools
- [ ] Expert validation system
- [ ] Test content management
- [ ] Quality assurance processes

### Phase 5: Testing and Optimization (Week 9-10)
- [ ] End-to-end testing
- [ ] Performance optimization
- [ ] Grading accuracy validation
- [ ] User experience refinement

---

## Success Metrics

### Technical Metrics
- **Grading Consistency**: >95% inter-rater reliability
- **Response Time**: <3 seconds for grading completion
- **System Uptime**: >99.5% availability
- **API Performance**: <200ms average response time

### Educational Metrics
- **User Engagement**: >80% test completion rate
- **Learning Improvement**: >15% score improvement over time
- **Content Quality**: >90% expert validation approval
- **User Satisfaction**: >4.5/5 average rating

### Business Metrics
- **User Adoption**: >1000 active users in first month
- **Retention Rate**: >70% monthly active users
- **Content Growth**: >50 new scenarios per month
- **Global Participation**: Users from >20 countries

---

## Risk Mitigation

### Technical Risks
- **Grading Bias**: Implement multiple validation layers and human expert review
- **Scalability**: Design for horizontal scaling and caching strategies
- **Data Privacy**: Ensure HIPAA compliance for medical data
- **AI Reliability**: Maintain human oversight and fallback mechanisms

### Educational Risks
- **Content Quality**: Establish expert review processes
- **Grading Accuracy**: Continuous validation against expert assessments
- **User Trust**: Transparent grading criteria and feedback mechanisms
- **Learning Outcomes**: Regular assessment of educational effectiveness

---

## Conclusion

The Medical Test Preparation Module represents a significant opportunity to revolutionize medical education through AI-powered assessment. The key to success lies in creating an unbiased, consistent grading system that users trust and that provides meaningful educational value.

The proposed architecture addresses the core challenges of:
- **Consistent Grading**: Multi-dimensional scoring with AI validation
- **Unbiased Evaluation**: Statistical normalization and demographic considerations
- **Global Ranking**: Fair comparison across different user groups
- **Educational Value**: Detailed feedback and progress tracking

This POC will demonstrate the feasibility of AI-powered medical assessment and provide a foundation for scaling to a comprehensive medical education platform.

---

**Document Version**: 1.0  
**Last Updated**: January 2025  
**Next Review**: After Phase 1 completion
