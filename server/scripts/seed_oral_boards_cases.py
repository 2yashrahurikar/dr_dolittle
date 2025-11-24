"""
Seed Oral Boards Test Cases

This script seeds the database with example oral boards cases based on the PRD specifications.
Includes three complete cases:
1. Infected Knee Wound with Exposed Hardware
2. Reduction Mammaplasty with Post-Op Hematoma
3. Infant Unilateral Complete Cleft Lip

Usage:
    python -m scripts.seed_oral_boards_cases
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import get_database, connect_db, close_db
from app.models.medical_prep.case import Case, CaseBackground, Rubric, GoldenResponses
from bson import ObjectId
from datetime import datetime


async def seed_cases():
    """Seed database with example oral boards cases."""
    # Initialize database connection
    await connect_db()
    try:
        db = get_database()
        
        # Check existing cases
        existing_titles = await db.cases.distinct("title", {"created_by": "system"})
        print(f"📋 Found {len(existing_titles)} existing system cases.")
        print("🌱 Adding new test cases...")
        
        # Case 1: Infected Knee Wound with Exposed Hardware
        case1 = Case(
            title="Infected Knee Wound with Exposed Hardware",
        vignette_one_liner="45-year-old male with infected knee wound and exposed hardware 2 weeks post-ORIF",
        tags=["trauma", "infection", "hardware", "flap"],
        specialty="Surgery",
        difficulty="Advanced",
        background=CaseBackground(
            age=45,
            sex="M",
            comorbid=["Type 2 Diabetes", "Hypertension"],
            allergies=["Penicillin"],
            meds=["Metformin 1000mg BID", "Lisinopril 10mg daily"],
            tetanus_status="up_to_date"
        ),
        phases=[
            {
                "name": "Case Intro",
                "examiner_prompts": [
                    "You're seeing a 45-year-old male in the ER. He has an infected wound over his left knee with exposed hardware. What's your initial assessment?"
                ],
                "allowed_disclosures": ["HPI", "ROS"],
                "disclosures": {
                    "HPI": "Patient had ORIF of left tibial plateau fracture 2 weeks ago. POD10, he noticed increasing redness and drainage from the incision. He's been on oral Keflex for 3 days with no improvement.",
                    "ROS": "Fever to 101F, chills, increasing pain. No chest pain, SOB, or other systemic symptoms."
                },
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Workup",
                "examiner_prompts": [
                    "What workup would you order?",
                    "What labs and imaging do you need?"
                ],
                "allowed_disclosures": ["PE", "Labs", "Imaging", "Cultures"],
                "disclosures": {
                    "PE": "Left knee: 5cm wound with exposed plate and screws. Purulent drainage. Surrounding erythema extends 8cm. No fluctuance. Knee ROM limited by pain. Distal pulses intact. Sensation intact.",
                    "Labs": [
                        {
                            "test_name": "WBC",
                            "value": "14.2",
                            "normal_range": "4.0-11.0",
                            "interpretation": "Elevated"
                        },
                        {
                            "test_name": "ESR",
                            "value": "85",
                            "normal_range": "0-20",
                            "interpretation": "Markedly elevated"
                        },
                        {
                            "test_name": "CRP",
                            "value": "120",
                            "normal_range": "<3",
                            "interpretation": "Markedly elevated"
                        }
                    ],
                    "Imaging": [
                        {
                            "study_type": "X-ray",
                            "body_part": "Left knee",
                            "findings": "Hardware in place. No obvious loosening. Soft tissue swelling.",
                            "interpretation": "Hardware appears stable"
                        }
                    ],
                    "Cultures": [
                        {
                            "specimen_type": "Wound culture",
                            "organism": "MSSA",
                            "sensitivity": "Sensitive to: Vancomycin, Cefazolin, Clindamycin. Resistant to: Penicillin"
                        }
                    ]
                },
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Op Plan",
                "examiner_prompts": [
                    "What's your operative plan?",
                    "How would you manage this?"
                ],
                "allowed_disclosures": [],
                "disclosures": {},
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Intraop",
                "examiner_prompts": [
                    "Walk me through the case.",
                    "What do you find in the OR?"
                ],
                "allowed_disclosures": ["OR_Findings"],
                "disclosures": {
                    "OR_Findings": "Extensive debridement performed. Hardware appears stable. Soft tissue coverage insufficient. Decision made to proceed with flap coverage."
                },
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Complication",
                "examiner_prompts": [
                    "POD3, the flap looks dusky. What do you do?"
                ],
                "allowed_disclosures": [],
                "disclosures": {},
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Post-op",
                "examiner_prompts": [
                    "What's your post-op protocol?",
                    "How do you follow this patient?"
                ],
                "allowed_disclosures": [],
                "disclosures": {},
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Debrief",
                "examiner_prompts": [
                    "Any final thoughts?",
                    "What are the key learning points?"
                ],
                "allowed_disclosures": [],
                "disclosures": {},
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            }
        ],
        complication_branches=[],
        rubric=Rubric(
            weights={
                "diagnosis": 20.0,
                "workup": 15.0,
                "op_plan": 20.0,
                "technique": 15.0,
                "complication": 15.0,
                "postop": 15.0
            },
            hard_safety_gates=["must_mention_iv_antibiotics", "must_check_tetanus", "must_consider_flap"]
        ),
        golden_responses=GoldenResponses(
            pearls=[
                "IV antibiotics are essential for deep infection with exposed hardware",
                "Tetanus status must be checked and updated if needed",
                "Hardware removal vs retention decision based on stability and infection control",
                "Flap coverage needed when soft tissue insufficient",
                "Early recognition of flap compromise is critical"
            ],
            pitfalls=[
                "Failing to start IV antibiotics immediately",
                "Missing tetanus status check",
                "Proposing unsafe flap without proper evaluation",
                "Not considering hardware removal when indicated",
                "Delaying flap coverage decision"
            ]
        ),
        created_by="system",
        is_active=True,
        is_published=True
        )
        
        # Insert case 1 (only if it doesn't exist)
        if case1.title not in existing_titles:
            case1_dict = case1.to_dict()
            result1 = await db.cases.insert_one(case1_dict)
            print(f"✅ Created case: {case1.title} (ID: {result1.inserted_id})")
        else:
            print(f"⏭️  Skipped case: {case1.title} (already exists)")
        
        # Case 2: Reduction Mammaplasty with Post-Op Hematoma
        case2 = Case(
            title="Reduction Mammaplasty with Post-Op Hematoma",
        vignette_one_liner="32-year-old female POD1 after reduction mammaplasty presents with expanding hematoma",
        tags=["breast", "aesthetic", "hematoma", "emergency"],
        specialty="Plastic Surgery",
        difficulty="Intermediate",
        background=CaseBackground(
            age=32,
            sex="F",
            comorbid=[],
            allergies=["Latex"],
            meds=["Birth control pill"],
            tetanus_status="up_to_date"
        ),
        phases=[
            {
                "name": "Case Intro",
                "examiner_prompts": [
                    "You're called to PACU for a patient who just had reduction mammaplasty. What's your concern?"
                ],
                "allowed_disclosures": ["HPI", "ROS"],
                "disclosures": {
                    "HPI": "32-year-old female underwent reduction mammaplasty 4 hours ago. Now in PACU with expanding left breast swelling and increasing pain.",
                    "ROS": "Increasing pain, feeling of pressure. No SOB, chest pain, or other symptoms."
                },
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Workup",
                "examiner_prompts": [
                    "What's your assessment?",
                    "What do you need to check?"
                ],
                "allowed_disclosures": ["PE", "Labs"],
                "disclosures": {
                    "PE": "Left breast: Markedly enlarged, tense, ecchymotic. Right breast: Normal post-op appearance. Vital signs: BP 110/70, HR 95, O2 sat 98% on room air.",
                    "Labs": [
                        {
                            "test_name": "Hgb",
                            "value": "9.2",
                            "normal_range": "12.0-16.0",
                            "interpretation": "Low (was 13.5 pre-op)"
                        }
                    ]
                },
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Op Plan",
                "examiner_prompts": [
                    "What's your plan?",
                    "Do you need to go back to the OR?"
                ],
                "allowed_disclosures": [],
                "disclosures": {},
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Intraop",
                "examiner_prompts": [
                    "What do you find?",
                    "How do you manage this?"
                ],
                "allowed_disclosures": ["OR_Findings"],
                "disclosures": {
                    "OR_Findings": "Large hematoma evacuated. Active bleeding from lateral pedicle. Hemostasis achieved. NAC perfusion checked and intact."
                },
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Post-op",
                "examiner_prompts": [
                    "What's your post-op protocol?",
                    "How do you prevent recurrence?"
                ],
                "allowed_disclosures": [],
                "disclosures": {},
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Debrief",
                "examiner_prompts": [
                    "Key learning points?",
                    "What could have been prevented?"
                ],
                "allowed_disclosures": [],
                "disclosures": {},
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            }
        ],
        complication_branches=[],
        rubric=Rubric(
            weights={
                "diagnosis": 25.0,
                "workup": 15.0,
                "op_plan": 20.0,
                "technique": 15.0,
                "complication": 10.0,
                "postop": 15.0
            },
            hard_safety_gates=["must_recognize_hematoma", "must_check_nac_perfusion", "must_evacuate"]
        ),
        golden_responses=GoldenResponses(
            pearls=[
                "Early recognition of expanding hematoma is critical",
                "NAC perfusion must be checked after hematoma evacuation",
                "VTE prophylaxis should be considered post-operatively",
                "Active bleeding source must be identified and controlled"
            ],
            pitfalls=[
                "Delaying hematoma evacuation",
                "Not checking NAC perfusion",
                "Missing active bleeding source",
                "Not considering VTE prophylaxis"
            ]
        ),
        created_by="system",
        is_active=True,
        is_published=True
        )
        
        # Insert case 2 (only if it doesn't exist)
        if case2.title not in existing_titles:
            case2_dict = case2.to_dict()
            result2 = await db.cases.insert_one(case2_dict)
            print(f"✅ Created case: {case2.title} (ID: {result2.inserted_id})")
        else:
            print(f"⏭️  Skipped case: {case2.title} (already exists)")
        
        # Case 3: Infant Unilateral Complete Cleft Lip
        case3 = Case(
            title="Infant Unilateral Complete Cleft Lip",
        vignette_one_liner="3-month-old infant with unilateral complete cleft lip, parents seeking repair",
        tags=["pediatrics", "cleft", "craniofacial", "feeding"],
        specialty="Plastic Surgery",
        difficulty="Intermediate",
        background=CaseBackground(
            age=3,  # months
            sex="M",
            comorbid=[],
            allergies=[],
            meds=[],
            tetanus_status="n/a"
        ),
        phases=[
            {
                "name": "Case Intro",
                "examiner_prompts": [
                    "You're seeing a 3-month-old with unilateral complete cleft lip. Parents want to know about repair. What's your approach?"
                ],
                "allowed_disclosures": ["HPI", "ROS"],
                "disclosures": {
                    "HPI": "3-month-old male with left unilateral complete cleft lip. Born at term, otherwise healthy. Parents seeking consultation for repair.",
                    "ROS": "Feeding well with specialized bottle. No respiratory issues. Meeting developmental milestones."
                },
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Workup",
                "examiner_prompts": [
                    "What's your workup?",
                    "What do you need to assess?"
                ],
                "allowed_disclosures": ["PE", "Imaging"],
                "disclosures": {
                    "PE": "Left unilateral complete cleft lip extending into nasal floor. Alveolar cleft present. Nasal deformity with columella deviation. Weight: 5.2kg (50th percentile).",
                    "Imaging": [
                        {
                            "study_type": "Chest X-ray",
                            "body_part": "Chest",
                            "findings": "Normal cardiac silhouette. Clear lungs.",
                            "interpretation": "No cardiac anomalies"
                        }
                    ]
                },
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Op Plan",
                "examiner_prompts": [
                    "What's your surgical plan?",
                    "When would you operate?"
                ],
                "allowed_disclosures": [],
                "disclosures": {},
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Intraop",
                "examiner_prompts": [
                    "Walk me through the repair.",
                    "What technique do you use?"
                ],
                "allowed_disclosures": ["OR_Findings"],
                "disclosures": {
                    "OR_Findings": "Millard rotation-advancement technique used. Muscle repair performed. Nasal correction included."
                },
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Complication",
                "examiner_prompts": [
                    "POD5, parents notice partial dehiscence at the vermilion border. What's your management?"
                ],
                "allowed_disclosures": [],
                "disclosures": {},
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Post-op",
                "examiner_prompts": [
                    "What's your post-op protocol?",
                    "How do you manage feeding?"
                ],
                "allowed_disclosures": [],
                "disclosures": {},
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            },
            {
                "name": "Debrief",
                "examiner_prompts": [
                    "Key learning points?",
                    "What about long-term follow-up?"
                ],
                "allowed_disclosures": [],
                "disclosures": {},
                "phase_rules": {
                    "transition_on": ["examiner_determined"],
                    "time_limit_s": 0,
                    "max_turns": None
                }
            }
        ],
        complication_branches=[],
        rubric=Rubric(
            weights={
                "diagnosis": 15.0,
                "workup": 20.0,
                "op_plan": 25.0,
                "technique": 20.0,
                "complication": 10.0,
                "postop": 10.0
            },
            hard_safety_gates=["must_discuss_timing", "must_address_feeding", "must_consider_nam"]
        ),
        golden_responses=GoldenResponses(
            pearls=[
                "Rule of 10s: 10 weeks, 10 pounds, 10g Hgb for cleft lip repair",
                "NAM (Nasoalveolar Molding) can improve outcomes",
                "Feeding optimization is critical pre-operatively",
                "Timing of repair balances growth and development"
            ],
            pitfalls=[
                "Operating too early (before Rule of 10s)",
                "Not addressing feeding issues",
                "Missing NAM consideration",
                "Not discussing long-term follow-up needs"
            ]
        ),
        created_by="system",
        is_active=True,
        is_published=True
        )
        
        # Insert case 3 (only if it doesn't exist)
        if case3.title not in existing_titles:
            case3_dict = case3.to_dict()
            result3 = await db.cases.insert_one(case3_dict)
            print(f"✅ Created case: {case3.title} (ID: {result3.inserted_id})")
        else:
            print(f"⏭️  Skipped case: {case3.title} (already exists)")
        
        # Case 4: Acute Appendicitis
        case4 = Case(
            title="Acute Appendicitis",
            vignette_one_liner="28-year-old male presents with right lower quadrant pain for 12 hours",
            tags=["general_surgery", "acute_abdomen", "appendicitis", "emergency"],
            specialty="Surgery",
            difficulty="Intermediate",
            background=CaseBackground(
                age=28,
                sex="M",
                comorbid=[],
                allergies=[],
                meds=[],
                tetanus_status="up_to_date"
            ),
            phases=[
                {
                    "name": "Case Intro",
                    "examiner_prompts": [
                        "You're seeing a 28-year-old male in the ER with right lower quadrant pain. What's your initial assessment?"
                    ],
                    "allowed_disclosures": ["HPI", "ROS"],
                    "disclosures": {
                        "HPI": "28-year-old male presents with 12 hours of right lower quadrant pain. Pain started periumbilically and migrated to RLQ. Associated with nausea and anorexia.",
                        "ROS": "Fever to 100.5F, chills. No chest pain, SOB, or urinary symptoms."
                    },
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Workup",
                    "examiner_prompts": [
                        "What workup would you order?",
                        "What physical exam findings are you looking for?"
                    ],
                    "allowed_disclosures": ["PE", "Labs", "Imaging"],
                    "disclosures": {
                        "PE": "Vital signs: T 100.5F, HR 95, BP 120/80. Abdomen: RLQ tenderness with guarding, positive McBurney's point, positive Rovsing's sign. No rebound tenderness.",
                        "Labs": [
                            {
                                "test_name": "WBC",
                                "value": "13.5",
                                "normal_range": "4.0-11.0",
                                "interpretation": "Elevated"
                            },
                            {
                                "test_name": "CRP",
                                "value": "45",
                                "normal_range": "<3",
                                "interpretation": "Elevated"
                            }
                        ],
                        "Imaging": [
                            {
                                "study_type": "CT Abdomen/Pelvis",
                                "body_part": "Abdomen",
                                "findings": "Enlarged appendix with wall thickening, periappendiceal fat stranding, no abscess or perforation",
                                "interpretation": "Consistent with acute appendicitis"
                            }
                        ]
                    },
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Op Plan",
                    "examiner_prompts": [
                        "What's your operative plan?",
                        "How would you approach this?"
                    ],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Intraop",
                    "examiner_prompts": [
                        "Walk me through the case.",
                        "What do you find?"
                    ],
                    "allowed_disclosures": ["OR_Findings"],
                    "disclosures": {
                        "OR_Findings": "Laparoscopic appendectomy performed. Appendix is inflamed and distended. No evidence of perforation. Appendiceal base appears healthy."
                    },
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Post-op",
                    "examiner_prompts": [
                        "What's your post-op protocol?",
                        "How do you manage this patient?"
                    ],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Debrief",
                    "examiner_prompts": [
                        "Key learning points?",
                        "What about complications?"
                    ],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                }
            ],
            complication_branches=[],
            rubric=Rubric(
                weights={
                    "diagnosis": 25.0,
                    "workup": 20.0,
                    "op_plan": 20.0,
                    "technique": 15.0,
                    "complication": 10.0,
                    "postop": 10.0
                },
                hard_safety_gates=["must_recognize_appendicitis", "must_order_imaging", "must_proceed_to_or"]
            ),
            golden_responses=GoldenResponses(
                pearls=[
                    "Classic migration of pain from periumbilical to RLQ is pathognomonic",
                    "CT scan is gold standard for diagnosis",
                    "Early appendectomy prevents perforation",
                    "Laparoscopic approach is preferred when feasible"
                ],
                pitfalls=[
                    "Delaying surgery in clear appendicitis",
                    "Missing atypical presentations",
                    "Not considering differential diagnoses",
                    "Missing signs of perforation"
                ]
            ),
            created_by="system",
            is_active=True,
            is_published=True
        )
        
        # Insert case 4 (only if it doesn't exist)
        if case4.title not in existing_titles:
            case4_dict = case4.to_dict()
            result4 = await db.cases.insert_one(case4_dict)
            print(f"✅ Created case: {case4.title} (ID: {result4.inserted_id})")
        else:
            print(f"⏭️  Skipped case: {case4.title} (already exists)")
        
        # Case 5: Diabetic Foot Ulcer
        case5 = Case(
            title="Diabetic Foot Ulcer with Osteomyelitis",
            vignette_one_liner="55-year-old diabetic male with non-healing foot ulcer and exposed bone",
            tags=["diabetes", "infection", "wound", "amputation"],
            specialty="Surgery",
            difficulty="Advanced",
            background=CaseBackground(
                age=55,
                sex="M",
                comorbid=["Type 2 Diabetes", "Peripheral Neuropathy", "Hypertension"],
                allergies=[],
                meds=["Metformin 1000mg BID", "Lisinopril 10mg daily", "Gabapentin 300mg TID"],
                tetanus_status="up_to_date"
            ),
            phases=[
                {
                    "name": "Case Intro",
                    "examiner_prompts": [
                        "You're seeing a 55-year-old diabetic male with a non-healing foot ulcer. What's your concern?"
                    ],
                    "allowed_disclosures": ["HPI", "ROS"],
                    "disclosures": {
                        "HPI": "55-year-old diabetic male with 3-month history of non-healing ulcer on plantar surface of left foot. Recently noticed exposed bone. No history of trauma.",
                        "ROS": "No fever, chills, or systemic symptoms. Pain is minimal due to neuropathy."
                    },
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Workup",
                    "examiner_prompts": [
                        "What's your workup?",
                        "What do you need to assess?"
                    ],
                    "allowed_disclosures": ["PE", "Labs", "Imaging", "Cultures"],
                    "disclosures": {
                        "PE": "Left foot: 3cm x 2cm ulcer on plantar surface with exposed bone. Surrounding erythema. No fluctuance. Sensation absent distally. Pulses: DP 1+, PT 1+.",
                        "Labs": [
                            {
                                "test_name": "WBC",
                                "value": "11.2",
                                "normal_range": "4.0-11.0",
                                "interpretation": "Slightly elevated"
                            },
                            {
                                "test_name": "HgbA1c",
                                "value": "9.2",
                                "normal_range": "<7.0",
                                "interpretation": "Poorly controlled"
                            },
                            {
                                "test_name": "ESR",
                                "value": "78",
                                "normal_range": "0-20",
                                "interpretation": "Markedly elevated"
                            }
                        ],
                        "Imaging": [
                            {
                                "study_type": "X-ray",
                                "body_part": "Left foot",
                                "findings": "Cortical erosion of 5th metatarsal head, consistent with osteomyelitis",
                                "interpretation": "Osteomyelitis present"
                            }
                        ],
                        "Cultures": [
                            {
                                "specimen_type": "Bone biopsy",
                                "organism": "MSSA",
                                "sensitivity": "Sensitive to: Vancomycin, Cefazolin, Clindamycin"
                            }
                        ]
                    },
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Op Plan",
                    "examiner_prompts": [
                        "What's your operative plan?",
                        "How would you manage this?"
                    ],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Intraop",
                    "examiner_prompts": [
                        "Walk me through the case.",
                        "What do you find?"
                    ],
                    "allowed_disclosures": ["OR_Findings"],
                    "disclosures": {
                        "OR_Findings": "Extensive debridement performed. 5th metatarsal head resected. Soft tissue coverage insufficient. Decision made for partial foot amputation."
                    },
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Complication",
                    "examiner_prompts": [
                        "POD5, wound edges show signs of ischemia. What's your management?"
                    ],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Post-op",
                    "examiner_prompts": [
                        "What's your post-op protocol?",
                        "How do you prevent recurrence?"
                    ],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Debrief",
                    "examiner_prompts": [
                        "Key learning points?",
                        "What about prevention?"
                    ],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                }
            ],
            complication_branches=[],
            rubric=Rubric(
                weights={
                    "diagnosis": 20.0,
                    "workup": 20.0,
                    "op_plan": 20.0,
                    "technique": 15.0,
                    "complication": 15.0,
                    "postop": 10.0
                },
                hard_safety_gates=["must_recognize_osteomyelitis", "must_obtain_bone_biopsy", "must_consider_amputation"]
            ),
            golden_responses=GoldenResponses(
                pearls=[
                    "Exposed bone in diabetic foot ulcer = osteomyelitis until proven otherwise",
                    "Bone biopsy is gold standard for diagnosis",
                    "Aggressive debridement is essential",
                    "Amputation may be limb-saving in severe cases"
                ],
                pitfalls=[
                    "Missing osteomyelitis diagnosis",
                    "Not obtaining bone biopsy",
                    "Inadequate debridement",
                    "Delaying amputation when indicated"
                ]
            ),
            created_by="system",
            is_active=True,
            is_published=True
        )
        
        # Insert case 5 (only if it doesn't exist)
        if case5.title not in existing_titles:
            case5_dict = case5.to_dict()
            result5 = await db.cases.insert_one(case5_dict)
            print(f"✅ Created case: {case5.title} (ID: {result5.inserted_id})")
        else:
            print(f"⏭️  Skipped case: {case5.title} (already exists)")
        
        # Case 6: Thyroid Nodule
        case6 = Case(
            title="Thyroid Nodule with Suspicious FNA",
            vignette_one_liner="42-year-old female with thyroid nodule and Bethesda V FNA result",
            tags=["thyroid", "oncology", "endocrine", "surgery"],
            specialty="Surgery",
            difficulty="Intermediate",
            background=CaseBackground(
                age=42,
                sex="F",
                comorbid=[],
                allergies=[],
                meds=[],
                tetanus_status="up_to_date"
            ),
            phases=[
                {
                    "name": "Case Intro",
                    "examiner_prompts": [
                        "You're seeing a 42-year-old female with a thyroid nodule. FNA shows Bethesda V. What's your approach?"
                    ],
                    "allowed_disclosures": ["HPI", "ROS"],
                    "disclosures": {
                        "HPI": "42-year-old female found to have 2.5cm thyroid nodule on routine exam. FNA performed shows Bethesda V (suspicious for malignancy).",
                        "ROS": "No symptoms of hyperthyroidism or hypothyroidism. No voice changes, dysphagia, or dyspnea."
                    },
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Workup",
                    "examiner_prompts": [
                        "What additional workup do you need?",
                        "What are you looking for?"
                    ],
                    "allowed_disclosures": ["PE", "Labs", "Imaging"],
                    "disclosures": {
                        "PE": "Neck: 2.5cm firm nodule in right thyroid lobe. No lymphadenopathy. No signs of compression.",
                        "Labs": [
                            {
                                "test_name": "TSH",
                                "value": "2.5",
                                "normal_range": "0.5-5.0",
                                "interpretation": "Normal"
                            },
                            {
                                "test_name": "Free T4",
                                "value": "1.2",
                                "normal_range": "0.8-1.8",
                                "interpretation": "Normal"
                            }
                        ],
                        "Imaging": [
                            {
                                "study_type": "Ultrasound",
                                "body_part": "Thyroid",
                                "findings": "2.5cm hypoechoic nodule with microcalcifications, irregular borders. No suspicious lymph nodes.",
                                "interpretation": "Suspicious features present"
                            }
                        ]
                    },
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Op Plan",
                    "examiner_prompts": [
                        "What's your surgical plan?",
                        "Lobectomy vs total thyroidectomy?"
                    ],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Intraop",
                    "examiner_prompts": [
                        "Walk me through the case.",
                        "What do you find?"
                    ],
                    "allowed_disclosures": ["OR_Findings"],
                    "disclosures": {
                        "OR_Findings": "Right thyroid lobectomy performed. Nodule is firm and suspicious. Frozen section shows papillary thyroid carcinoma. Decision made to proceed with completion thyroidectomy."
                    },
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Post-op",
                    "examiner_prompts": [
                        "What's your post-op protocol?",
                        "What about adjuvant therapy?"
                    ],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Debrief",
                    "examiner_prompts": [
                        "Key learning points?",
                        "What about follow-up?"
                    ],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                }
            ],
            complication_branches=[],
            rubric=Rubric(
                weights={
                    "diagnosis": 20.0,
                    "workup": 20.0,
                    "op_plan": 25.0,
                    "technique": 15.0,
                    "complication": 10.0,
                    "postop": 10.0
                },
                hard_safety_gates=["must_recognize_bethesda_v", "must_discuss_surgery", "must_address_completion"]
            ),
            golden_responses=GoldenResponses(
                pearls=[
                    "Bethesda V requires surgical intervention",
                    "Lobectomy vs total thyroidectomy decision based on risk factors",
                    "Frozen section can guide intraoperative decision",
                    "RAI may be needed post-operatively"
                ],
                pitfalls=[
                    "Not recognizing Bethesda V significance",
                    "Missing discussion of completion thyroidectomy",
                    "Not addressing RAI indication",
                    "Missing follow-up planning"
                ]
            ),
            created_by="system",
            is_active=True,
            is_published=True
        )
        
        # Insert case 6 (only if it doesn't exist)
        if case6.title not in existing_titles:
            case6_dict = case6.to_dict()
            result6 = await db.cases.insert_one(case6_dict)
            print(f"✅ Created case: {case6.title} (ID: {result6.inserted_id})")
        else:
            print(f"⏭️  Skipped case: {case6.title} (already exists)")
        
        # Case 7: Inguinal Hernia
        case7 = Case(
            title="Symptomatic Inguinal Hernia",
            vignette_one_liner="35-year-old male with symptomatic right inguinal hernia",
            tags=["hernia", "general_surgery", "elective"],
            specialty="Surgery",
            difficulty="Beginner",
            background=CaseBackground(
                age=35,
                sex="M",
                comorbid=[],
                allergies=[],
                meds=[],
                tetanus_status="up_to_date"
            ),
            phases=[
                {
                    "name": "Case Intro",
                    "examiner_prompts": [
                        "You're seeing a 35-year-old male with a symptomatic inguinal hernia. What's your approach?"
                    ],
                    "allowed_disclosures": ["HPI", "ROS"],
                    "disclosures": {
                        "HPI": "35-year-old male with 6-month history of right groin bulge. Bulge increases with standing and Valsalva. Associated with discomfort.",
                        "ROS": "No signs of incarceration or strangulation. No bowel obstruction symptoms."
                    },
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Workup",
                    "examiner_prompts": [
                        "What's your workup?",
                        "What physical exam findings are you looking for?"
                    ],
                    "allowed_disclosures": ["PE", "Imaging"],
                    "disclosures": {
                        "PE": "Right inguinal region: Visible bulge with Valsalva. Reducible. No tenderness. No signs of incarceration.",
                        "Imaging": [
                            {
                                "study_type": "Ultrasound",
                                "body_part": "Right groin",
                                "findings": "Indirect inguinal hernia with bowel contents. Reducible.",
                                "interpretation": "Indirect inguinal hernia confirmed"
                            }
                        ]
                    },
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Op Plan",
                    "examiner_prompts": [
                        "What's your operative plan?",
                        "Open vs laparoscopic?"
                    ],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Intraop",
                    "examiner_prompts": [
                        "Walk me through the case.",
                        "What technique do you use?"
                    ],
                    "allowed_disclosures": ["OR_Findings"],
                    "disclosures": {
                        "OR_Findings": "Laparoscopic TAPP repair performed. Indirect hernia sac identified and reduced. Mesh placed and secured."
                    },
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Post-op",
                    "examiner_prompts": [
                        "What's your post-op protocol?",
                        "Activity restrictions?"
                    ],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                },
                {
                    "name": "Debrief",
                    "examiner_prompts": [
                        "Key learning points?",
                        "What about recurrence?"
                    ],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {
                        "transition_on": ["examiner_determined"],
                        "time_limit_s": 0,
                        "max_turns": None
                    }
                }
            ],
            complication_branches=[],
            rubric=Rubric(
                weights={
                    "diagnosis": 25.0,
                    "workup": 15.0,
                    "op_plan": 25.0,
                    "technique": 20.0,
                    "complication": 5.0,
                    "postop": 10.0
                },
                hard_safety_gates=["must_recognize_hernia", "must_discuss_repair", "must_use_mesh"]
            ),
            golden_responses=GoldenResponses(
                pearls=[
                    "Symptomatic hernias should be repaired",
                    "Laparoscopic approach has faster recovery",
                    "Mesh repair reduces recurrence",
                    "Activity restrictions are important post-op"
                ],
                pitfalls=[
                    "Missing signs of incarceration",
                    "Not discussing mesh vs non-mesh",
                    "Missing activity restrictions",
                    "Not addressing recurrence risk"
                ]
            ),
            created_by="system",
            is_active=True,
            is_published=True
        )
        
        # Insert case 7 (only if it doesn't exist)
        if case7.title not in existing_titles:
            case7_dict = case7.to_dict()
            result7 = await db.cases.insert_one(case7_dict)
            print(f"✅ Created case: {case7.title} (ID: {result7.inserted_id})")
        else:
            print(f"⏭️  Skipped case: {case7.title} (already exists)")
        
        # Count total cases
        total_cases = await db.cases.count_documents({"created_by": "system"})
        print(f"\n🎉 Total system cases: {total_cases}")
        print("   Cases are now available for testing.")
    finally:
        # Close database connection
        await close_db()


if __name__ == "__main__":
    asyncio.run(seed_cases())

