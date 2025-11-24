AI Plastic Surgery Oral Test System — Model Manual (Admin + User, Evaluation, Ranking, Exam Window)
Purpose of this manual
This document describes the internal operation and decision rules of the entire assessment system so stakeholders (admins, exam designers, clinicians) can understand exactly how tests are run, how answers are judged, and how ranking is produced — ensuring fairness, repeatability, and transparency.

Table of contents
Roles & responsibilities


Case lifecycle (Admin)


Exam lifecycle (User) — exam window behavior


Core evaluation model (detailed)


Clarification & probing rules


Question selection & adaptive flow


Scoring aggregation and normalization (ranking)


Reporting, audit, and overrides


Edge cases, errors, and fairness checks


Glossary & examples



1. Roles & responsibilities
Admin (content owner)
Creates and uploads Cases (clinical scenario + structured metadata).


Triggers automated Question Bank Generation (AI produces drafts).


Reviews and approves or rejects generated questions (light QC only).


Sets case-level metadata: difficulty profile, domain tags, learning objectives, allowed disclosures.


Can mark a question faulty (post-facto) and trigger re-evaluation for affected sessions.


User (trainee)
Logs in, chooses or is assigned a case, and takes a timed exam session.


Answers questions, clarifies if the examiner asks, and can ask for permitted case clarifications.


Receives numeric & narrative feedback and an anonymized rank.


AI Examiner (system)
Conducts the viva using only the assigned case context and its question bank.


Requests clarification when needed.


Scores each answer based on rubrics and deterministic checks.


Produces normalized scores and percentile rankings.



2. Case lifecycle (Admin)
Drafting


Admin enters a case summary (clinical details, key values, goals).


Admin specifies required tags and objective points (what trainees must know).


Question generation


System generates ~50 candidate questions for the case with model answers + rubrics. These are case-bound.


QC / Approval


Admin reviews generated questions quickly (approve / edit / reject).


Only approved questions become part of the case question bank.


Publication


Case status becomes “Published” — available for user sessions.


Admin constraints: Admins do not evaluate tests or change scoring; their role is content only. They may trigger re-scoring if an approved question is found faulty.

3. Exam lifecycle (User) — exam window behavior
Pre-exam
The user selects a case or is assigned one.


System prepares an exam session: draws a reproducible random sample of 20 questions from that case’s bank using a stored seed (ensures reproducibility).


Exam Window (live session)
Time controls: configurable total time and per-question time. Default behaviour:


Session length set by admin (e.g., 40 minutes).


Optional per-question timer (e.g., 2–4 minutes), shown to user. If time expires, the system may auto-save and move on.


Layout:


Left pane: brief case summary & progress (asked/remaining).


Center: chat-style interface (examiner question → user answer → clarifications).


Right pane: rubric highlights (only visible after question scored, or optionally hidden during exam to preserve challenge).


Interaction rules:


Examiner asks one question at a time.


User answers in free text (or voice-to-text if available).


Examiner may ask clarifying question(s) if the answer is ambiguous (see Clarification rules).


User can request a permitted case clarification (e.g., “Please repeat wound size”), examiner responds with permitted facts.


Continuity:


Examiner maintains case context (previous Q&As are part of the context).


Questions never come from outside the current case.


Adaptive flow:


Next question is chosen based on remaining pool and recent performance (see Q selection).


Session end:


After all questions or time expiry, finalization begins: compute scores, normalize, and present results.



4. Core evaluation model (detailed — how the system judges)
Evaluation centers on measuring a candidate’s medical competence in four independent dimensions per question. Each dimension is explicitly defined and objectively derived from the rubric and deterministic checks.
Per-question evaluation dimensions
Clinical Correctness (CC) — correctness of the medical content (facts, recognised options, correct procedures).


Measured by matching answer content to rubric key points (exact terms, synonyms, and semantic equivalents).


Reasoning & Justification (RJ) — does the candidate explain why the step is chosen? Shows causal logic and stepwise planning.


Measured by presence of rationale terms, conditional statements, and ordered steps.


Safety & Decision-making (SD) — demonstration of patient-safety awareness (contraindications, red flags, immediate priorities).


Measured by detection of risk-mitigation statements and inclusion of safety steps.


Clarity & Communication (CL) — how clearly the candidate expressed the final meaning after any clarification rounds (structure, directness).


Measured by final, clarified response coherence.


Scoring each dimension
Each dimension is scored on a 0–100 scale using deterministic rules:


CC scoring: counts rubric key points present (full/partial/absent) and penalizes contradictions.


RJ scoring: rewards logical chains, causal language, and reasoned prioritization.


SD scoring: checks for safety keywords (airway, hemorrhage control, infection prevention) and appropriate prioritization.


CL scoring: measures sentence structure, completeness, and whether meaning was clarified when needed.


Combining to QScore
Weighted composite:

 QScore = 0.40*CC + 0.25*RJ + 0.20*SD + 0.15*CL


Then apply difficulty scaling:

 NormQ = QScore * (5 / difficulty_level)
 (This increases the value of higher-difficulty correct answers.)



5. Clarification & probing rules (how the system asks and uses clarifications)
Clarification is central to fairness: the system asks before penalizing.
When to ask a clarification
If the understanding confidence < threshold (e.g., 70% match to rubric) OR


If the response contains ambiguous keywords or contradictions, OR


If critical safety elements are missing and the system is unsure whether they were implied.


Clarification design
Clarifications are targeted, short, and always framed neutrally:


Example: “Do you mean a local flap or a free flap for this defect?”


Example: “Please clarify the order of steps you would take immediately after recognizing flap ischemia.”


Up to 2 clarifications allowed per question. If still ambiguous:


The system applies proportional penalties per the rules (see Scoring adjustments).


How clarifications affect scoring
If clarification resolves the ambiguity and the final clarified intent matches rubric:


Only clarity (CL) may be reduced slightly (e.g., -10% of CL) to reflect need for clarification.


Clinical correctness (CC) and reasoning (RJ) are scored based on the clarified answer.


If clarification fails (still ambiguous or contradictory):


CC and RJ reduced by a larger fraction (e.g., 50% reduction).


Safety score reduced if missing safety-critical items.


Clarification logging
Every clarification round is logged with timestamp and text. Reports show number of clarifications per user/question (used in fairness audits).



6. Question selection & adaptive flow
Sampling rules
Each session samples questions only from that case’s question bank.


Default sample size: 20 questions from a 50-question bank.


Difficulty composition per session: 40% easy, 40% medium, 20% hard.


Randomization
Questions are shuffled per-session using a reproducible seed so sessions are repeatable for audits.


Adaptive progression
After each question, the system measures immediate performance (QScore). The next question selection logic:


If performance > high threshold → select a slightly harder question to probe deeper in same domain.


If performance between thresholds → select same difficulty to sample breadth.


If performance < low threshold → select an easier or foundational question to probe basics or provide a chance to recover.


The adaptive system prioritizes domain coverage (do not focus only on same domain repeatedly).


No cross-case mixing
At no point are questions from other cases used; this prevents topic drift and ensures fairness.



7. Scoring aggregation and normalization (ranking)
Session-level aggregation
Compute NormQ for each answered question (see section 4).


Session raw score = mean of NormQ values.


Cohort normalization (per-case)
For fairness, ranking and final scaling are done only within the cohort of users who took the same case (same time window or rolling period).


Compute cohort mean (μ) and standard deviation (σ) of RawSessionScore. Exclude statistical outliers (>3σ) for stability.


Standardization and final score
User z-score:

 Z = (RawSessionScore - μ) / σ


Convert to percentile:

 Percentile = NormalCDF(Z) * 100


Convert to user-friendly final score (centred):

 FinalScore = 50 + 10 * Z
 (Mean = 50, SD = 10 — intuitive grading scale)


Ranking rules
Rank users by Percentile (higher is better).


Leaderboard shows: Candidate ID (anonymized), Percentile, FinalScore.


Cross-case global ranking (optional): combine standardized Z across cases, but only after confirming comparable μ/σ stability.


Small-cohort handling
If cohort size < min threshold (e.g., 10), use historical rolling statistics for that case (last N sessions) to compute μ and σ. Flag low-confidence ranking in report.



8. Reporting, audit, and overrides
Immediate report (post-test)
FinalScore, Percentile.


Question-by-question breakdown: CC, RJ, SD, CL, QScore, whether clarification was used.


Domain-wise summary (Anatomy, Flap planning, Post-op, Ethics) with strengths and improvement suggestions.


Clarification log and timestamps.


Audit capabilities
All sessions and scoring rationales are persisted for review.


Weekly automated audits check:


Score distribution fairness.


Clarification frequency per question (high frequency → review question).


Item discrimination (questions that don't separate high/low performers).


Demographic parity checks (if any demographic data used for analysis only — not for scoring).


Admin override
Admins may flag a question as faulty post-hoc. When flagged:


System re-evaluates affected sessions (recompute RawSessionScore and normalized values) and updates reports.


Re-ranking performed automatically.


Transparency
Reports provide human-readable rationale for each QScore (the key points matched and missing).


This enables trainees to learn from specific gaps.



9. Edge cases, errors, and fairness checks
Common edge cases & system policy
User times out mid-answer: auto-save partial answer; examiner may treat as incomplete and prompt for finishing within residual time; otherwise score with partial credit.


Poor network / disconnect: allow session resume within a grace period using stored state and seed.


Non-English or heavy grammar errors: system requests clarification before penalizing for content; language issues are not scored negatively beyond clarity dimension.


Contradictory answer: system flags contradiction and asks a clarifying question. If contradiction persists, apply penalty to CC and RJ.


Repeated clarifications abuse: limit clarifications to 2 per question; system warns users if they repeatedly request clarifications to avoid gaming.


Cheating detection: high similarity between multiple simultaneous sessions triggers audit.


Fairness checks
Periodic re-weighting if any domain consistently over- or under-inflates scores.


Questions with excessive clarification rates (> configured threshold) are flagged for re-writing or admin review.


Monitor per-question variance: very low variance indicates a poor discriminator and triggers review.



10. Glossary & examples
Glossary
Case: full clinical scenario that contains a bank of questions.


Question Bank: set of 50 candidate viva questions, approved by admin.


QScore: per-question weighted composite score.


NormQ: difficulty-scaled QScore.


RawSessionScore: average of NormQ across the session.


Z-score / Percentile: normalized metrics used for ranking.


Example (short)
Case: Nasal tip defect (difficulty mix in bank).


Question: “Which flap would you select and why?”


Rubric items: identify defect, mention forehead flap, explain subunit principle, list complications.


Candidate answer: “Forehead flap because it provides similar skin and contour; possible donor-site scar; plan two-stage.”


System maps key points → CC high, RJ high, SD moderate, CL high → QScore computed → NormQ scaled by difficulty → aggregated → final score and percentile.



Final notes (policy & trust)
The system is designed to be explainable: every numeric output links back to explicit rubric elements.


Clarification-first policy protects candidates from unfair penalties due to wording or language issues.


Ranking is statistical and transparent, performed within case cohorts to avoid cross-case bias.


Admins control content only; evaluation and ranking are automated to prevent human bias and variability.



