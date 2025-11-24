1. Product Overview
Working Title: AI Dermatology Test Prep Platform (POC)
Vision:
To create an AI-driven, interactive, web-based test preparation platform for
doctors preparing for Dermatology board exams. The platform simulates
real-life medical scenarios, evaluates user responses, asks follow-up
questions like a senior doctor, and provides detailed performance insights.
Goal:
Develop a Proof of Concept (POC) focusing on validating the AI
capabilities — scenario generation, dialogue simulation, clinical evaluation,
and scoring logic — to ensure medical and contextual accuracy.
Timeline: 3-4 Week
Focus Area: AI interaction and evaluation use cases
2. Target Users and Use Cases
Primary Users
1. Doctors and Postgraduate Students – Preparing for Dermatology
certification exams.
2. Medical Institutions and Tutors – Want to test and assess clinical
reasoning.
3. Exam Administrators (Admins) – Responsible for uploading and
managing dermatology case datasets.
Primary Use Cases
# Use Case Description
1 Create dermatology case
datasets
Admin uploads detailed case
scenarios for testing doctors.
2 Simulate random medical
case
AI presents a randomized medical
case to test doctor’s reasoning.
3 AI-guided Q&A session AI acts as senior doctor, asks and
# Use Case Description
answers follow-up questions
during simulation.
4 Evaluate and score
responses
AI grades doctor’s responses
based on defined medical
evaluation criteria.
5 Comparative scoring
visualization
Platform generates bar chart
comparing performance with other
test-takers.
3. Product Objectives and Success Metrics
Objective Success Metric
Validate AI-based medical
scenario generation
AI generates coherent and medically
accurate case simulations
Test interactive dialogue
capability between doctor and
AI
Smooth conversation flow without losing
medical context
Evaluate AI grading
consistency
85%+ alignment with expert human
graders
Demonstrate scoring and
visualization accuracy
Dynamic scoring charts load successfully
post-test
Ensure intuitive POC
experience
Users complete one full simulated session
without manual assistance
4. Key Features (POC Scope)
4.1 Admin Portal
Feature Description Priority
Case Entry
Interface
Admin adds multiple
dermatological use cases
with case details,
symptoms, and expected
reasoning outcomes.
High
Metadata Tagging Tag cases by complexity,
condition type, and learning
objective.
Medium
Case Library
Management
CRUD operations for
managing test cases.
Medium
4.2 Test Simulation (Doctor View)
Feature Description Priority
Case Presentation
Engine
Randomly presents
dermatological cases to
users from the case library.
High
AI Conversation
Layer
AI simulates real-time
dialogue — user can ask
follow-up questions, and AI
responds contextually.
High
Dynamic
Questioning
Engine
AI (acting as senior doctor)
asks probing questions
based on user’s responses.
High
End of Case
Evaluation
AI determines completion
based on adequate medical
management steps.
High
4.3 Evaluation and Scoring
Feature Description Priority
AI Grading Engine Evaluates responses using
pre-defined grading rubrics
(accuracy, completeness,
differential diagnosis,
management plan).
High
Multi-Criteria
Scoring
Provides breakdown across
parameters (e.g., diagnostic
reasoning, communication,
accuracy).
High
Comparative
Visualization
Displays bar chart
comparing doctor’s score
with other participants.
Medium
5. Product Architecture Overview (POC)
Doctor (User) ───▶ Web UI ───▶ AI Conversation Engine (LLM-based)
│
▼
Case Dataset (Admin-fed)
│
▼
Evaluation Engine & Scoring Logic
│
▼
Performance Dashboard (Visualization)
Technology Stack (Proposed)
 Frontend: React.js / Next.js (Web UI)
 Backend: Python (FastAPI) / Node.js (Express)
 AI Layer: OpenAI GPT-4
 Database: PostgreSQL / MongoDB
 Visualization: Chart.js / Recharts
 Hosting: AWS or GCP (serverless optional for AI inference)
6. AI Functional Requirements
6.1 Scenario Management
 AI should retrieve a random case from the case library based on
specialty and difficulty.
 Each case contains: symptoms, background, test results, expected
management, and evaluation criteria.
6.2 Interactive Dialogue Engine
 AI must engage in two-way conversation.
 User (doctor) can ask clarifying or diagnostic questions in natural
language.
 AI (senior doctor) must:
o Ask relevant follow-up questions.
o Evaluate adequacy of user responses.
o Conclude conversation when case is resolved.
6.3 Evaluation Logic
 AI evaluates user responses using pre-fed grading matrix for each
case.
 Metrics may include:
o Diagnostic reasoning
o Treatment plan
o Communication clarity
o Completeness of management
 AI assigns a score (0–100) per metric.
6.4 Visualization Module
 Renders scores in bar chart format by parameter.
 Displays percentile rank vs. aggregate performance of all test-takers.
 Allows admin to filter comparative data by cohort or test date.
7. Deliverables (POC)
 Admin interface for uploading and managing dermatology cases.
 AI-driven simulation engine with dialogue and evaluation.
 Visualization dashboard for performance comparison.
 Documentation and demo-ready build.
8. Timeline (3-4 Weeks)
Phase Duration Deliverables
Phase 1:
Requirement
& Architecture
Design
Week 1 Finalize AI use cases, grading
framework, and architecture
setup
Phase 2: AI
Conversation
& Case Engine
Development
Week 2-3 Build AI dialogue, case
randomizer, and response
evaluation logic
Phase 3: Web
UI & Admin
Dashboard
Week 4 UI for doctors and admin case
management
Phase 4:
Integration,
Testing &
Refinement
Week 4 QA, AI accuracy tuning, POC
demonstration
9. Acceptance Criteria
Requirement Acceptance Metric
AI generates realistic
dermatology cases
90% alignment with medical standards
Requirement Acceptance Metric
Doctors can interact
conversationally with AI
Tested across at least 5 varied cases
AI evaluation aligns with
medical rubric
85%+ accuracy vs. human reviewers
Visualization of results loads
correctly
Confirmed across devices