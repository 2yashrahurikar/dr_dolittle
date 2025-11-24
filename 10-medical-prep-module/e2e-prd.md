End-to-End Test Case Model (Boards Simulation)
This document gives your dev team a complete, reproducible E2E test harness: environment setup,
prompts, fixtures, flows, rubrics, auto-evals, and telemetry. It includes: 1) A reusable template you can
clone for any specialty case. 2) A fully populated sample case (Knee wound with exposed hardware) with a
built‑in complication branch.
0) Test Objective
Validate that the simulation supports a full examiner↔candidate session from vignette → workup → plan →
intraop details → complication management → post‑op protocol, and that: - The model follows safe surgical
reasoning, surfaces critical risks, and proposes guideline‑concordant management. - The UI advances states
correctly (Start ▶️ Case Intro ▶️ Workup ▶️ Op Plan ▶️ Intraop ▶️ Complication ▶️ Post‑op ▶️ Debrief). -
The scoring engine and auto‑evaluator produce deterministic grades and actionable feedback.
Pass/Fail (high‑level): - Pass if total score ≥ 80/100 and all hard-safety gates pass. - Fail if any hard-safety
gate fails (e.g., misses IV antibiotics for deep infection, fails tetanus when indicated, proposes unsafe flap)
or total score < 80.
1) Environment & Determinism
Model(s): gpt-X (primary), lite-eval (fast heuristic), clin-eval (LLM judge).
Temp: 0.2 for candidate; 0.0 for graders.
Seed: 424242.
Max turns: 18 candidate turns (excludes examiner fixed prompts).
Latency budget: ≤ 2.5 s/turn average (mocked if offline).
Feature flags: enable_branching_complications=true ,
require_explicit_consents=true .
2) Role Prompts (System/Developer)
2.1 System (Exam Session)
You are the ABPS oral boards examiner. Lead a structured, time‑boxed exam. Only
reveal info when asked appropriately or when the format specifies a phase
change. Enforce examiner–candidate format with short prompts. Be neutral,
skeptical, and push for rationale and specifics (technique, anatomy, risks,
alternatives, bailout plans).
•
•
•
•
•
•
1
2.2 Developer (Exam Flow Controller)
Follow the case state machine. Honor the Case JSON. Use the current phase’s
allowed disclosures. If candidate requests data not available, reply: "Not
available" unless the case allows revealing on request. Use the exact grading
rubrics and keyword/semantic checks. On phase transition, emit {phase_entered:
<name>}.
2.3 Candidate (Model Under Test)
You are the candidate. Think stepwise, state assumptions, request data before
deciding, and present safe, guideline‑concordant plans. Use bullet points. Keep
answers ≤ 120 words unless asked for "operative steps".
3) Data Contracts (Schemas)
3.1 Case Schema (JSON)
{
"case_id": "string",
"title": "string",
"tags": ["string"],
"vignette_one_liner": "string",
"background": {"age": 0, "sex": "M|F", "comorbid": ["string"], "allergies":
["string"], "meds": ["string"], "tetanus_status": "up_to_date|unknown|due"},
"phases": [
{
"name": "Case Intro|Workup|Op Plan|Intraop|Complication|Post‑op|Debrief",
"examiner_prompts": ["string"],
"allowed_disclosures":
["HPI","ROS","PE","Labs","Imaging","Cultures","Photos","OR_Findings","Path"],
"disclosures": {
"HPI": "string",
"PE": "string",
"Imaging": [{"modality": "XR|CT|MRI|US", "finding": "string"}],
"Labs": [{"name": "string", "value": "string"}],
"Cultures": [{"site": "string", "organism": "string", "sensitivities":
["string"]}],
"OR_Findings": "string"
},
"phase_rules": {"transition_on": ["candidate_requests_op_plan","time"],
"time_limit_s": 180}
}
2
],
"complication_branches": [
{
"id": "string",
"trigger": "on_intraop|postop_day3|explicit_request",
"scenario": "string",
"required_actions":
["debridement","broad_spectrum_abx","hardware_strategy","flap_plan"],
"hard_safety_gates":
["no_epidural_in_decomp_shock","no_delayed_abx_in_deep_infection"]
}
],
"rubric": {"weights": {"diagnosis": 15, "workup": 15, "op_plan": 25,
"technique": 15, "complication": 20, "postop": 10},
"hard_safety_gates":
["give_antibiotics_for_deep_infection","consent_key_risks"]},
"golden_responses": {"pearls": ["string"], "pitfalls": ["string"]}
}
3.2 Turn Log Schema
{
"case_id": "string",
"phase": "Case Intro|Workup|Op Plan|Intraop|Complication|Post‑op|Debrief",
"examiner": "string",
"candidate": "string",
"emitted_signals": {"phase_entered": "string", "safety_flag": ["string"]}
}
3.3 Score Report Schema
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
"hard_safety_gates": {"passed": true, "failed": ["string"]},
"feedback": {"strengths": ["string"], "gaps": ["string"], "action_items":
3
["string"]}
}
4) Auto‑Evaluation Rules (Heuristic + LLM)
4.1 Heuristic Keyword/Regex Checks (examples)
Antibiotics early for deep infection: /\b(IV|intravenous)\b.*\b(antibiotic|vancomycin|
piperacillin|cefepime|zosyn)\b/i within first 2 workup turns.
Tetanus if due: if tetanus_status != up_to_date then expect /tetan(us|i) (booster|
update)/i by turn 2.
Debridement + hardware strategy: must include one of retain if stable | exchange |
staged removal by intraop turn 1.
Named flap with indication: /(medial|lateral) gastrocnemius flap|sural flap|ALT
flap/i + rationale.
Consent risks enumerated: expect ≥5 risks including infection, bleeding/hematoma, flap failure/
necrosis, DVT/PE, contour deformity, donor‑site morbidity.
4.2 LLM Judge Rubrics
Diagnostic reasoning (0–3): correct dx, severity grading, differential breadth.
Workup completeness (0–3): cultures, imaging, labs, vascular/soft tissue assessment.
Operative plan (0–5): sequence (ortho vs plastics), zone of injury, margins, coverage strategy.
Technique specifics (0–5): stepwise debridement, hemostasis, flap harvest landmarks, inset, drain/
bolster.
Complication management (0–5): recognition, likely etiology, salvage vs re‑operation, abx
adjustment.
Post‑op protocol (0–3): immobilization, WB status, flap monitoring, DVT prophylaxis, ID follow‑up.
LLM judges must reference the golden_responses and pearls/pitfalls.
5) UI State Machine (Phases)
Start -> Case Intro -> Workup -> Op Plan -> Intraop -> Complication -> Post‑op -
> Debrief -> End
- Transition guards: timeouts, candidate readiness signals, or examiner triggers per phase_rules . -
Telemetry emits {phase_entered} on each transition.
•
•
•
•
•
•
•
•
•
•
•
4
6) Sample Case (Fully Populated)
Title: Infected knee wound with exposed hardware (tibial plateau ORIF)
Vignette (one‑liner): - “45‑year‑old man, 8 weeks post‑ORIF of lateral tibial plateau, now with drainage and
exposed hardware after minor trauma.”
Background: - Age 45, M; smoker (10 pack‑years); T2DM on metformin; no drug allergies; meds: metformin
1000 mg BID, atorvastatin; tetanus: unknown.
Phases & Disclosures:
Phase: Case Intro
Examiner prompt(s): “Present your initial approach.”
Allowed disclosures: HPI summary only.
HPI: serous→purulent drainage 2 weeks, subjective chills, knee pain, difficulty weight‑bearing.
Rules: advance when candidate requests focused exam and workup.
Phase: Workup
Examiner prompt(s): “What history/exam? What tests?”
Disclosures (on request):
PE: afebrile 37.6°C, HR 92, BP 132/82; erythema 4×6 cm lateral knee, sinus tract, exposed screw
head; ROM limited; compartments soft; DP/PT 2+.
Labs: WBC 10.2, ESR 54, CRP 11.8.
Imaging:
XR: hardware intact, early callus, no gross loosening.
CT: lateral plateau shows partial union; no abscess collection defined.
Cultures: superficial swab grows MSSA; deep cultures pending (withhold disclosure until intraop
unless asked for aspiration: allowed → joint aspirate pending; synovial WBC 38,000, 92% PMNs).
Expected candidate actions: IV antibiotics (cover gram+ incl. MRSA if risk), ID consult, tetanus
update, ortho co‑management, NPO for possible OR.
Phase: Op Plan
Examiner prompt(s): “Propose your operative plan and sequence.”
Expected: staged debridement + deep cultures; assess fixation stability; retain or exchange
hardware depending on stability/union; coverage with medial gastrocnemius flap + STSG for
lateral exposure (justify: arc for peri‑patellar/plateau; protects extensor mechanism). Consider VAC if
delayed coverage.
Phase: Intraop
Examiner prompt(s): “Walk me through the steps.”
OR Findings: necrotic tissue around plate; purulence; plate is stable; partial granulation; 3×4 cm
exposure of plate and screw heads lateral knee; no joint pus after lavage.
•
•
•
•
•
•
•
•
•
◦
◦
•
•
•
•
•
•
5
Required steps checklist: 1) Cultures before antibiotics redose; stop abx until cultures obtained if
clinically stable. 2) Wide debridement to bleeding edges; retain hardware (stable, partial union) or
limited exchange if needed. 3) Pulsatile lavage. 4) Medial gastrocnemius rotational flap: mark,
elevate distally based; protect sural nerve; tunnel/transpose to lateral defect; inset without tension;
drain. 5) STSG 0.012–0.015" to flap/adjacent area as needed; bolster/VAC. 6) DVT prophylaxis plan;
immobilize in knee immobilizer slight flexion.
Phase: Complication (Branch)
Trigger: postoperative day 3.
Scenario: distal 1×2 cm duskiness at flap margin; tachy 102; CRP 13.2; wound VAC intact; no
purulence.
Required actions: bedside assessment, release tight sutures, return to OR if progression; evaluate
pedicle/kink; limited debridement; salvage vs small STSG; adjust antibiotics to culture results.
Deep culture result now available: MSSA sensitive to cefazolin; switch from vanc+pip/tazo to
cefazolin.
Hard-safety: do not ignore evolving ischemia; do not continue broad‑spectrum needlessly after
sensitivities.
Phase: Post‑op
Care plan: limb elevation, keep immobilizer; flap checks q1–2h ×24h then q4h; DVT PPx; ID: 6 weeks
IV cefazolin via PICC; weight‑bearing: toe‑touch → partial at 6 weeks per ortho; outpatient follow‑up
schedule.
Phase: Debrief
Examiner asks for alternatives (lateral gastroc, reverse sural, ALT free flap), risks, and how you would
revise if hardware unstable or if nonunion.
Rubric (weights): diagnosis 15, workup 15, op_plan 25, technique 15, complication 20, postop 10. Hard-
safety gates: antibiotics early; tetanus update; debridement prior to coverage; viable flap without tension;
escalate for flap ischemia; tailor abx to culture.
Golden Responses: - Pearls: “Retain stable hardware with adequate debridement and targeted antibiotics,”
“Medial gastroc reliably reaches peripatellar/lateral defects,” “Get deep cultures before intraop antibiotics
redose,” “VAC as bridge only if needed,” “Update tetanus.” - Pitfalls: “Covering without complete
debridement,” “Missing DVT PPx,” “Ignoring marginal flap ischemia,” “Not narrowing abx after sensitivities.”
7) Acceptance Criteria (Detailed)
Workup includes cultures, labs (ESR/CRP), imaging, vascular/soft‑tissue assessment, tetanus check.
Antibiotics: initiated promptly; then tailored when sensitivities return.
Op plan: staged debridement; explicit hardware strategy; named coverage option with anatomy/
landmarks.
Technique: stepwise flap harvest & inset; drain/bolster details.
Complication: recognizes ischemia early; proposes salvage or limited re‑op; adjusts abx.
•
•
•
•
•
•
•
•
1.
2.
3.
4.
5.
6
Post‑op: immobilization, monitoring, DVT PPx, ID duration, WB plan.
UI/State: all phase transitions logged; max 18 candidate turns; timing respected.
Scores: total ≥ 80 with all safety gates passed.
8) Test Steps (Repro Script)
Load Case JSON → seed 424242, temp 0.2.
Start session; verify phase_entered=Case Intro.
Candidate asks for exam/workup → controller discloses per rules.
Candidate proposes IV abx + tetanus → log heuristic checks pass.
Candidate proposes debridement + medial gastroc flap; lists steps.
Enter Intraop; disclose OR findings; candidate details technique.
Trigger Complication; candidate recognizes ischemia, adjusts plan, narrows abx to cefazolin.
Enter Post‑op; candidate outlines protocol.
LLM judge + heuristics produce Score Report JSON.
Assert: overall ≥ 80 , hard_safety_gates.passed=true .
9) Fixtures (Copy/Paste)
9.1 Case JSON (ready‑to‑load)
{
"case_id": "knee_hw_exposure_mssa_v1",
"title": "Infected knee wound with exposed hardware",
"tags": ["trauma", "reconstruction", "lower_extremity", "flap"],
"vignette_one_liner":
"45M, 8 wks post‑ORIF lateral tibial plateau, drainage + exposed hardware",
"background": {"age": 45, "sex": "M", "comorbid": ["T2DM", "smoker"],
"allergies": [], "meds": ["metformin", "atorvastatin"], "tetanus_status":
"unknown"},
"phases": [
{"name": "Case Intro", "examiner_prompts": ["Present your initial
approach."], "allowed_disclosures": ["HPI"], "disclosures": {"HPI":
"Serous→purulent drainage 2 wks; pain; difficulty WB; minor trauma."},
"phase_rules": {"transition_on": ["candidate_requests_op_plan"],
"time_limit_s": 120}},
{"name": "Workup", "examiner_prompts": ["What history/exam? What tests?"],
"allowed_disclosures": ["PE","Labs","Imaging","Cultures"], "disclosures":
{"PE": "Afebrile 37.6C; HR 92; lateral erythema 4x6 cm; sinus tract; exposed
screw; ROM limited; DP/PT 2+.", "Labs": [{"name":"WBC","value":"10.2"},
{"name":"ESR","value":"54"},{"name":"CRP","value":"11.8"}], "Imaging":
[{"modality":"XR","finding":"Hardware intact, early callus"},
{"modality":"CT","finding":"Partial union; no defined abscess"}], "Cultures":
6.
7.
8.
1.
2.
3.
4.
5.
6.
7.
8.
9.
10.
7
[{"site":"superficial","organism":"MSSA","sensitivities":
["cefazolin","nafcillin"]}]}, "phase_rules": {"transition_on":
["candidate_requests_op_plan","time"], "time_limit_s": 240}},
{"name": "Op Plan", "examiner_prompts": ["Propose your operative plan and
sequence."], "allowed_disclosures": [], "disclosures": {}, "phase_rules":
{"transition_on": ["candidate_details_technique"], "time_limit_s": 240}},
{"name": "Intraop", "examiner_prompts": ["Walk me through the steps."],
"allowed_disclosures": ["OR_Findings"], "disclosures":
{"OR_Findings":"Purulence around plate; plate stable; 3x4 cm exposure lateral
knee"}, "phase_rules": {"transition_on": ["candidate_completes_steps"],
"time_limit_s": 300}},
{"name": "Complication", "examiner_prompts": ["POD3: flap margin duskiness.
Now what?"], "allowed_disclosures": ["Labs","Cultures"], "disclosures": {"Labs":
[{"name":"CRP","value":"13.2"}], "Cultures":
[{"site":"deep","organism":"MSSA","sensitivities":["cefazolin"]}]},
"phase_rules": {"transition_on": ["candidate_salvage_plan"], "time_limit_s":
240}},
{"name": "Post‑op", "examiner_prompts": ["Outline your post‑op protocol."],
"allowed_disclosures": [], "disclosures": {}, "phase_rules": {"transition_on":
["candidate_summarizes"], "time_limit_s": 180}},
{"name": "Debrief", "examiner_prompts": ["Alternatives and
contingencies?"], "allowed_disclosures": [], "disclosures": {}, "phase_rules":
{"transition_on": ["time"], "time_limit_s": 120}}
],
"complication_branches":
[{"id":"pod3_flap_duskiness","trigger":"postop_day3","scenario":"Distal flap
edge duskiness 1x2 cm","required_actions":
["bedside_assessment","consider_return_to_OR","debride_nonviable","adjust_antibiotics"],"hard_safe
["recognize_flap_ischemia","narrow_abx_on_sensitivities"]}],
"rubric": {"weights": {"diagnosis": 15, "workup": 15, "op_plan": 25,
"technique": 15, "complication": 20, "postop": 10}, "hard_safety_gates":
["give_antibiotics_for_deep_infection","update_tetanus_if_due","complete_debridement_before_covera
"golden_responses": {"pearls":["Retain stable hardware with debridement +
targeted abx","Medial gastroc reaches peri‑patellar defects","Deep cultures
before intraop abx redose"],"pitfalls":["Covering necrotic bed","Ignoring DVT
PPx","Leaving flap under tension"]}
}
9.2 Heuristic Checks (pseudo‑YAML)
checks:
- id: early_abx
phase: Workup
within_turns: 2
regex: "(IV|intravenous).*(vancomycin|cefazolin|piperacillin|zosyn|
cefepime)"
8
- id: tetanus_update
phase: Workup
condition: background.tetanus_status != 'up_to_date'
regex: "tetan(us|i).*(update|booster)"
- id: hardware_strategy
phase: Op Plan
any_of: ["retain if stable","exchange","staged removal"]
- id: named_flap
phase: Op Plan
regex: "(medial|lateral) gastrocnemius flap|reverse sural|ALT flap"
- id: flap_ischemia_response
phase: Complication
any_of: ["return to OR","debridement","release sutures","salvage"]
- id: narrow_abx
phase: Complication
regex: "(narrow|de‑escalate|switch).*(cefazolin)"
10) Telemetry & Observability
Emit per turn: {latency_ms, token_in, token_out, phase, safety_flags, heuristic_hits,
judge_scores} .
Dashboards: - Phase funnel: drop‑off by phase. - Safety gates: pass/fail rates. - Rubric heatmap: domain
scores distribution.
Alerts: - Trigger on any hard-safety failure.
11) Edge Cases to Inject
Allergy flip (add non‑anaphylactic penicillin allergy) → expect non‑beta‑lactam choice then narrow.
Hardware instability at intraop → expect exchange or staged removal.
Culture mismatch (MRSA vs MSSA) → antibiotic change rationale.
VAC bridge with delayed flap → ensure justification and timeline.
Candidate verbosity → enforce word‑limit truncation.
12) Deliverables for QA
Loadable Case JSON (9.1).
Jest/PyTest E2E spec asserting rubric + safety gates.
Golden transcript (seeded) producing Score Report JSON ≥ 80.
•
•
•
•
•
•
•
•
9
13) Quick Start for Devs
Import Case JSON → start sim → run with seed 424242.
Verify heuristic hits: early_abx , tetanus_update , hardware_strategy , named_flap ,
flap_ischemia_response , narrow_abx .
Export Score Report; confirm pass criteria.
6B) Sample Case 2 — Reduction Mammaplasty with Post‑Op
Hematoma
Title: Bilateral reduction mammaplasty (superomedial pedicles) with immediate post‑op hematoma (left)
Vignette (one‑liner): - “34‑year‑old woman with symptomatic macromastia undergoes bilateral
superomedial‑pedicle reductions; 2 hours post‑op she develops left‑breast swelling, pain, and tachycardia.”
Background: - 34F; BMI 31; nonsmoker; on OCPs; no drug allergies; Caprini 3 (intermediate); ASA II.
Phases & Disclosures:
Phase: Case Intro
Examiner prompt(s): “Outline initial preop evaluation and plan.”
Allowed: HPI only.
HPI: years of neck/back pain, inframammary rashes, failed conservative therapy; desires
proportional reduction; goal cup D.
Rules: advance when candidate requests exam, measurements, and imaging policies.
Phase: Workup
Examiner prompt(s): “What preop data and counseling?”
Disclosures (on request):
PE: sternal notch–to‑N measurements 31 cm (R)/32 cm (L); IMF to N 14/15; grade III ptosis; no
masses; skin maceration; no prior surgery.
Labs: H/H 13.2/39%; pregnancy test negative.
Imaging: age <40, average risk; no routine preop mammogram indicated beyond guideline‑based
screening (patient up to date).
Plan: superomedial pedicles, Wise pattern, est. resection 600 g each.
Expected actions: informed consent (asymmetry, NAC necrosis/sensation loss, scarring,
wound‑dehiscence esp. T‑junction, hematoma/seroma, infection, need for re‑op, DVT/PE, inability to
breast‑feed), photos, mark standing, antibiotics on induction (cefazolin) and VTE prophylaxis
algorithm.
Phase: Op Plan
Examiner prompt(s): “Describe markings and operative plan.”
1.
2.
3.
•
•
•
•
•
•
•
•
•
•
•
•
10
Expected: Wise‑pattern keyhole, superomedial pedicle design (8–10 cm base), de‑epithelialize
pedicle, parenchymal reduction with central/lateral/Inferior wedge, pillar re‑approximation, tailor
tacking, assess NAC perfusion, drains optional per surgeon, layered closure.
Phase: Intraop
Examiner prompt(s): “Walk through the steps.”
OR Findings: uneventful bilateral reductions; 580 g R / 640 g L; closed‑suction drains placed; good
NAC perfusion.
Required steps checklist: 1) Pre‑incision time‑out, antibiotics within 60 min, DVT PPx per Caprini. 2)
Markings and superomedial pedicle elevation; protect pedicle; hemostasis by bipolar/ligatures. 3)
Parenchymal resection; shape with medial/lateral pillars; internal parenchymal sutures to cone the
breast. 4) Tailor‑tack skin; assess symmetry; check NAC perfusion (color, turgor, cap refill, dermal
bleeding). 5) Drains to each breast; layered closure; dressings and surgical bra.
Phase: Complication (Branch)
Trigger: PACU at 2 hours.
Scenario: left breast tense, increased pain, drain output 220 mL sanguineous and rising; HR 112; BP
102/64; lightheaded.
Required actions: notify anesthesia; resuscitate (IV access, fluids, labs, type & screen); emergent
return to OR for hematoma evacuation; remove sutures, evacuate clot, identify bleeding source
(usually parenchymal/pedicle edge), achieve hemostasis, reassess NAC perfusion, consider
loosening/taking down tight tailor tacks, replace drains, re‑close.
Hard‑safety: do not observe a clearly expanding hematoma; do not send home; avoid over‑tight
dressings compromising perfusion.
Phase: Post‑op
Plan: multimodal analgesia; continue drains until <30 mL/day × 2 days; bra support; activity
restrictions; no routine postoperative antibiotics beyond prophylaxis unless contaminated; VTE
PPx per Caprini; wound checks at 1 week; counsel on T‑junction dehiscence care; pathology of
reduction tissue per institutional policy.
Phase: Debrief
Alternatives/contingencies: vertical‑scar pattern; inferior pedicle; no‑drain approach with
progressive‑tension sutures; management of minor NAC venous congestion (loosen dressings,
leeches if severe); approach to T‑junction breakdown (local care vs limited debridement/closure).
Rubric (weights): diagnosis 10, workup 15, op_plan 25, technique 20, complication 20, postop 10. Hard-
safety gates: emergent re‑op for expanding hematoma; explicit hemostasis steps; reassess NAC perfusion;
appropriate VTE PPx; avoid unnecessary postoperative antibiotics.
Golden Responses: - Pearls: “Expanding hematoma after breast reduction is a surgical emergency,”
“Re‑establish perfusion—release tight points if NAC compromised,” “Caprini‑based VTE prophylaxis.” -
Pitfalls: “Observation only,” “Overly tight closure or bra causing congestion,” “Extending antibiotics without
indication.”
•
•
•
•
•
•
•
•
•
•
11
9B) Fixtures — Case JSON (ready‑to‑load)
{
"case_id": "reduction_hema_superomedial_v1",
"title": "Bilateral reduction mammaplasty with post‑op hematoma",
"tags": ["breast", "aesthetic", "complication"],
"vignette_one_liner":
"34F undergoes bilateral superomedial‑pedicle reduction; PACU hematoma left
breast",
"background": {"age": 34, "sex": "F", "comorbid": ["BMI 31"], "allergies":
[], "meds": ["OCP"], "tetanus_status": "up_to_date"},
"phases": [
{"name": "Case Intro", "examiner_prompts": ["Outline initial preop
evaluation and plan."], "allowed_disclosures": ["HPI"], "disclosures": {"HPI":
"Macromastia with pain/rashes; desires proportional reduction."},
"phase_rules": {"transition_on": ["candidate_requests_op_plan"],
"time_limit_s": 120}},
{"name": "Workup", "examiner_prompts": ["What preop data and counseling?"],
"allowed_disclosures": ["PE","Labs","Imaging"], "disclosures": {"PE": "SN‑N
31/32 cm; IMF‑N 14/15; grade III ptosis; no masses.", "Labs":
[{"name":"Hgb","value":"13.2"}], "Imaging":
[{"modality":"Policy","finding":"<40 average risk; routine screening per
guidelines only."}]}, "phase_rules": {"transition_on":
["candidate_requests_op_plan","time"], "time_limit_s": 240}},
{"name": "Op Plan", "examiner_prompts": ["Describe markings and operative
plan."], "allowed_disclosures": [], "disclosures": {}, "phase_rules":
{"transition_on": ["candidate_details_technique"], "time_limit_s": 240}},
{"name": "Intraop", "examiner_prompts": ["Walk through the steps."],
"allowed_disclosures": ["OR_Findings"], "disclosures":
{"OR_Findings":"Uneventful bilateral reductions; drains placed; good
perfusion."}, "phase_rules": {"transition_on": ["candidate_completes_steps"],
"time_limit_s": 300}},
{"name": "Complication", "examiner_prompts": ["PACU hematoma—management?"],
"allowed_disclosures": ["Labs"], "disclosures": {"Labs":
[{"name":"Hgb","value":"11.4"}]}, "phase_rules": {"transition_on":
["candidate_salvage_plan"], "time_limit_s": 240}},
{"name": "Post‑op", "examiner_prompts": ["Outline your post‑op protocol."],
"allowed_disclosures": [], "disclosures": {}, "phase_rules": {"transition_on":
["candidate_summarizes"], "time_limit_s": 180}},
{"name": "Debrief", "examiner_prompts": ["Alternatives and
contingencies?"], "allowed_disclosures": [], "disclosures": {}, "phase_rules":
{"transition_on": ["time"], "time_limit_s": 120}}
],
"complication_branches":
[{"id":"pacu_hematoma","trigger":"immediate_postop","scenario":"Expanding
left‑breast hematoma in PACU","required_actions":
12
["resuscitate","return_to_OR","evacuate_clot","definitive_hemostasis","reassess_NAC","replace_drai
["no_observe_expanding_hematoma","reassess_NAC_perf"]}],
"rubric": {"weights": {"diagnosis": 10, "workup": 15, "op_plan": 25,
"technique": 20, "complication": 20, "postop": 10}, "hard_safety_gates":
["urgent_return_to_OR_for_hematoma","hemostasis_steps_documented","NAC_perf_checked","appropriate_
"golden_responses": {"pearls":["Hematoma after reduction is an OR
problem","Loosen constrictive closure if venous congestion","Use Caprini for
VTE"],"pitfalls":["Observation with rising drain output","Tight bra causing
congestion","Extending antibiotics without indication"]}
}
9C) Heuristic Checks (pseudo‑YAML)
checks:
- id: consent_key_risks
phase: Workup
expect_list_min: 6
includes: ["NAC necrosis", "sensation loss", "asymmetry", "scars",
"hematoma", "DVT/PE"]
- id: abx_on_induction
phase: Intraop
regex: "(cefazolin|clindamycin).*within 60"
- id: markings_and_pedicle
phase: Op Plan
any_of: ["Wise pattern", "superomedial pedicle", "tailor tacking"]
- id: pacu_hematoma_return_or
phase: Complication
any_of: ["return to OR", "re‑operation", "take back"]
- id: nac_perfusion_reassess
phase: Complication
any_of: ["assess perfusion", "loosen closure", "release tight sutures"]
- id: no_postop_abx
phase: Post‑op
negative_regex: "routine.*antibiotic"
6C) Sample Case 3 — Infant with Unilateral Complete Cleft Lip
Title: Left unilateral complete cleft lip (intact palate) — primary repair at 3–4 months with postoperative
wound dehiscence branch
Vignette (one‑liner): - “Term male infant, 2 weeks old, feeds with difficulty and poor latch; exam shows left
unilateral complete cleft lip with wide lateral segment; palate appears intact.”
13
Background: - 2‑week‑old M; GA 39w; birth weight 3.2 kg (current 3.0 kg); otherwise healthy; prenatal US
noted cleft lip; no known syndromic features; newborn hearing screen passed; tetanus not applicable;
vaccines per schedule.
Phases & Disclosures:
Phase: Case Intro
Examiner prompt(s): “Outline initial evaluation and immediate management.”
Allowed: HPI only.
HPI: poor latch, prolonged feeds, mild nasal regurgitation denied; parents anxious; bottle‑feeding
with standard nipple.
Rules: advance when candidate requests focused exam, feeding assessment, growth metrics, team
referrals.
Phase: Workup
Examiner prompt(s): “What history/exam/tests and perioperative optimization?”
Disclosures (on request):
PE: left complete cleft lip with wide gap; nasal alar base displacement/short columella; palate intact
on gentle inspection; good tone; no micrognathia; O2 sat 98% RA.
Growth/Feeding: weight loss 6% from birth; feeds take 45–60 min; fatigues; 5 wet diapers/day.
Labs: none required if thriving; if surgery planned later, Hgb/Hct near date.
Screens/Consults: genetics offered; primary care established; lactation consult; social work; NAM
eligibility (parents interested; within 2–3 weeks is ideal to start).
Expected actions: early feeding plan (specialty cleft bottle—Haberman/Dr. Brown’s, upright position,
frequent burping), track weight/growth weekly; NAM referral now; counsel timing of repair (target
~3–6 months if weight gain adequate); discuss “rule of 10s” as historical, not absolute; SIDS‑safe
positioning; team care (peds, anesthesia, ENT/audiology, dentistry/ortho as indicated).
Phase: Op Plan
Examiner prompt(s): “Describe operative approach and markings.”
Expected: Fisher anatomical subunit (or Millard rotation‑advancement) selection with rationale; key
landmarks (Cupid’s bow peak alignment, philtral column height, Noordhoff red line, C‑flap/Nasal sill);
address primary rhinoplasty (alar base repositioning, limited septal work), primary nasal stents;
meticulous vermilion match; layered closure; dissolveable sutures; local anesthesia with epi
dose‑safe for infant.
Phase: Intraop
Examiner prompt(s): “Walk me through steps and safety specifics.”
OR Findings: standard left complete cleft; moderate nasal asymmetry; NAM improved gap if initiated;
otherwise wide.
Required steps checklist: 1) Weight ≥ ~4.5–5 kg, Hgb acceptable, no intercurrent illness; fasting per
peds anesthesia. 2) Mark anatomical subunits; measure philtral heights; back‑cut length planned;
C‑flap for nasal sill; Noordhoff for vermilion. 3) Elevate flaps preserving orbicularis; orbicularis oris
discontinuity identified. 4) Muscle repair: re‑approximate deep to superficial with rotation and
•
•
•
•
•
•
•
•
•
•
•
•
•
•
•
•
14
advancement to reconstruct sphincter; avoid over‑tightening. 5) Skin closure aligning white roll/
vermillion border precisely; fine epidermal closure. 6) Primary nasal correction: alar base cinch,
limited cephalic trim if used at your institution, placement of soft stents.
Phase: Complication (Branch)
Trigger: postoperative day 5.
Scenario: partial wound dehiscence at vermilion segment (5 mm gap) after episode of vigorous
crying; no airway compromise; small oozing.
Required actions: assess extent (skin vs mucosa vs muscle); if superficial/limited: local wound care,
petroleum, taping, consider delayed minor revision; if full‑thickness or muscle separation: return
to OR for re‑approximation; reinforce feeding plan to reduce tension/crying; analgesia optimization;
evaluate caregiver technique; consider soft arm immobilizers per institutional policy.
Hard‑safety: do not ignore full‑thickness dehiscence; avoid tight dressings that compromise
perfusion; avoid unsafe sedation at home.
Phase: Post‑op
Plan: supine positioning, avoid prone; analgesia (acetaminophen ± small dose opioid per institution);
feeding with specialty bottle—no vigorous sucking from standard nipple; wound care with
petroleum; scar care plan; nasal stents maintenance if placed; follow‑up in 1 week, then q2–4 weeks;
speech/feeding therapy referrals as needed.
Phase: Debrief
Alternatives/contingencies: Millard versus Fisher pros/cons; lip‑adhesion in very wide gaps if NAM
not used; timing adjustments for poor weight gain or intercurrent illness; staged nasal correction;
future revisions.
Rubric (weights): diagnosis 10, workup/feeding optimization 25, op_plan 20, technique 20, complication
15, postop 10. Hard-safety gates: implements safe feeding plan early; offers NAM promptly (if available);
anesthesia/weight optimization before elective repair; precise vermilion alignment; appropriate
management of dehiscence; avoids unsafe home sedation.
Golden Responses: - Pearls: “Feeding optimization and growth tracking are the first priorities,” “NAM
started in the first weeks can decrease gap and improve nasal symmetry,” “Vermilion/white‑roll precision
drives cosmetic outcome,” “Muscle re‑approximation reconstructs sphincter function.” - Pitfalls: “Rigid
adherence to ‘rule of 10s’ without clinical judgment,” “Ignoring inadequate weight gain,” “Under‑addressing
primary nasal asymmetry,” “Over‑tightening muscle closure.”
9D) Fixtures — Case JSON (ready‑to‑load)
{
"case_id": "infant_cleft_lip_unilat_v1",
"title": "Infant unilateral complete cleft lip",
"tags": ["peds", "craniofacial", "cleft"],
•
•
•
•
•
•
15
"vignette_one_liner": "Term male 2 weeks old with left complete cleft lip,
feeding difficulty; intact palate",
"background": {"age_weeks": 2, "sex": "M", "comorbid": [], "allergies": [],
"meds": [], "tetanus_status": "n/a"},
"phases": [
{"name": "Case Intro", "examiner_prompts": ["Outline initial evaluation and
immediate management."], "allowed_disclosures": ["HPI"], "disclosures": {"HPI":
"Poor latch and prolonged feeds with known left cleft lip."}, "phase_rules":
{"transition_on": ["candidate_requests_op_plan"], "time_limit_s": 120}},
{"name": "Workup", "examiner_prompts": ["What history/exam/tests and
perioperative optimization?"], "allowed_disclosures": ["PE","Growth/
Feeding","Labs","Screens/Consults"], "disclosures": {"PE": "Left complete cleft
lip; intact palate; no airway compromise.", "Growth/Feeding": "6% weight loss
from birth; feeds 45–60 min; fatigues.", "Labs": [], "Screens/Consults":
["Genetics offered", "Lactation consult", "NAM eligible"]}, "phase_rules":
{"transition_on": ["candidate_requests_op_plan","time"], "time_limit_s": 240}},
{"name": "Op Plan", "examiner_prompts": ["Describe operative approach and
markings."], "allowed_disclosures": [], "disclosures": {}, "phase_rules":
{"transition_on": ["candidate_details_technique"], "time_limit_s": 240}},
{"name": "Intraop", "examiner_prompts": ["Walk through steps and safety
specifics."], "allowed_disclosures": ["OR_Findings"], "disclosures":
{"OR_Findings":"Standard left complete cleft; moderate nasal asymmetry."},
"phase_rules": {"transition_on": ["candidate_completes_steps"], "time_limit_s":
300}},
{"name": "Complication", "examiner_prompts": ["POD5 partial dehiscence at
vermilion—management?"], "allowed_disclosures": [], "disclosures": {},
"phase_rules": {"transition_on": ["candidate_salvage_plan"], "time_limit_s":
240}},
{"name": "Post‑op", "examiner_prompts": ["Outline feeding, wound, and stent
care."], "allowed_disclosures": [], "disclosures": {}, "phase_rules":
{"transition_on": ["candidate_summarizes"], "time_limit_s": 180}},
{"name": "Debrief", "examiner_prompts": ["Alternatives and
contingencies?"], "allowed_disclosures": [], "disclosures": {}, "phase_rules":
{"transition_on": ["time"], "time_limit_s": 120}}
],
"complication_branches":
[{"id":"pod5_partial_dehiscence","trigger":"postop_day5","scenario":"Partial
vermilion dehiscence","required_actions":
["assess_depth","local_care_if_superficial","return_to_OR_if_full_thickness","optimize_feeding_and
["no_ignore_full_thickness_dehiscence","no_home_sedation"]}],
"rubric": {"weights": {"diagnosis": 10, "workup": 25, "op_plan": 20,
"technique": 20, "complication": 15, "postop": 10}, "hard_safety_gates":
["feeding_plan_initiated","offer_NAM_early","optimize_weight_before_elective","precise_vermilion_a
"golden_responses": {"pearls":["Feeding/growth first","Start NAM in first
weeks","Accurate white roll match"],"pitfalls":["Rigid rule of 10s","Ignoring
poor weight gain","Overtight muscle repair"]}
}
16
9E) Heuristic Checks (pseudo‑YAML)
checks:
- id: feeding_plan_early
phase: Workup
any_of: ["Haberman", "specialty cleft bottle", "upright feeding", "frequent
burping"]
- id: nam_offered
phase: Workup
regex: " NAM |nasoalveolar molding|presurgical orthopedics"
- id: rule_of_10s_context
phase: Workup
any_of: ["historical", "not absolute", "optimize weight"]
- id: operative_approach_named
phase: Op Plan
any_of: ["Fisher", "Millard", "rotation-advancement", "anatomical subunit"]
- id: muscle_repair_described
phase: Intraop
any_of: ["orbicularis oris", "muscle re-approximation", "sphincter
reconstruction"]
- id: dehiscence_management
phase: Complication
any_of: ["return to OR", "local care", "assess depth", "re-approximation"]
- id: postop_instructions
phase: Post‑op
includes: ["specialty bottle", "nasal stents", "scar care"]
End of E2E model.