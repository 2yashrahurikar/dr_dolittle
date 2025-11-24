#!/usr/bin/env python3
"""
Seed script for medical tests and scenarios
"""
import asyncio
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import connect_db, get_database, close_db
from app.models.medical_prep.medical_test import MedicalTest, TestCategory, DifficultyLevel
from app.models.medical_prep.medical_scenario import MedicalScenario
from app.models.user import User
from app.models.role import RoleName
from app.utils.security import hash_password
from datetime import datetime
from bson import ObjectId


async def get_or_create_seed_user() -> User:
    """
    Get or create a seed user (educator/admin) for seeding tests
    
    Returns:
        User instance
    """
    db = get_database()
    
    # Try to find an existing admin or educator user
    admin_user = await db.users.find_one({"role": "admin"})
    if admin_user:
        print(f"✓ Using existing admin user: {admin_user.get('email')}")
        return User.from_dict(admin_user)
    
    educator_user = await db.users.find_one({"role": "educator"})
    if educator_user:
        print(f"✓ Using existing educator user: {educator_user.get('email')}")
        return User.from_dict(educator_user)
    
    # Create a seed user if none exists
    print("Creating seed user...")
    seed_user = User(
        email="seed@example.com",
        password_hash=hash_password("seed_password123"),
        full_name="Seed User",
        role=RoleName.EDUCATOR,
        is_active=True,
        email_verified=True,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    user_dict = seed_user.to_dict()
    result = await db.users.insert_one(user_dict)
    seed_user.id = str(result.inserted_id)
    
    print(f"✓ Created seed user: {seed_user.email} (ID: {seed_user.id})")
    return seed_user


async def create_sample_scenarios(user: User) -> list[str]:
    """
    Create sample medical scenarios
    
    Args:
        user: User creating the scenarios
        
    Returns:
        List of scenario IDs
    """
    db = get_database()
    scenario_ids = []
    
    scenarios_data = [
        {
            "title": "Acute Myocardial Infarction",
            "description": "A 55-year-old male presents to the emergency department with chest pain",
            "patient_info": {
                "age": 55,
                "gender": "Male",
                "chief_complaint": "Severe chest pain radiating to left arm for 2 hours",
                "vital_signs": {
                    "bp": "150/90",
                    "hr": 95,
                    "rr": 18,
                    "temp": 98.6,
                    "spo2": 98
                },
                "medical_history": ["Hypertension", "Type 2 Diabetes"],
                "current_medications": ["Metformin 500mg BID", "Lisinopril 10mg daily"],
                "allergies": ["Penicillin"]
            },
            "clinical_data": {
                "lab_results": [
                    {"test": "Troponin I", "value": "2.5 ng/mL", "normal_range": "<0.04 ng/mL", "status": "Elevated"},
                    {"test": "CK-MB", "value": "45 ng/mL", "normal_range": "<5 ng/mL", "status": "Elevated"},
                    {"test": "BNP", "value": "350 pg/mL", "normal_range": "<100 pg/mL", "status": "Elevated"},
                    {"test": "Creatinine", "value": "1.1 mg/dL", "normal_range": "0.7-1.3 mg/dL", "status": "Normal"},
                    {"test": "Glucose", "value": "180 mg/dL", "normal_range": "70-100 mg/dL", "status": "Elevated"}
                ],
                "imaging": [
                    {"type": "ECG", "findings": "ST elevation in leads II, III, aVF, V4-V6", "impression": "Acute ST-elevation MI (inferior and lateral)"},
                    {"type": "Chest X-ray", "findings": "Mild cardiomegaly, no acute pulmonary edema", "impression": "Unremarkable"}
                ],
                "physical_exam": [
                    {"finding": "General appearance", "description": "Anxious, diaphoretic"},
                    {"finding": "Cardiovascular", "description": "Regular rhythm, no murmurs, S3 gallop present"},
                    {"finding": "Respiratory", "description": "Clear to auscultation bilaterally"},
                    {"finding": "Abdomen", "description": "Soft, non-tender, non-distended"}
                ],
                "additional_history": "Patient reports the chest pain started while at rest. Denies nausea or vomiting. No history of trauma."
            },
            "question": "What is your primary diagnosis and immediate treatment plan for this patient?",
            "expected_answer": {
                "primary_diagnosis": "Acute ST-elevation myocardial infarction (STEMI) - Inferior and lateral wall",
                "differential_diagnoses": [
                    "Unstable angina",
                    "Aortic dissection",
                    "Pulmonary embolism",
                    "Pericarditis"
                ],
                "treatment_plan": [
                    {"action": "Aspirin 325mg PO", "rationale": "Antiplatelet therapy for ACS"},
                    {"action": "Atorvastatin 80mg PO", "rationale": "High-intensity statin therapy"},
                    {"action": "Clopidogrel 600mg PO loading dose", "rationale": "Dual antiplatelet therapy"},
                    {"action": "Primary PCI or thrombolytics", "rationale": "Reperfusion therapy for STEMI"},
                    {"action": "Beta-blocker (if hemodynamically stable)", "rationale": "Cardioprotection"},
                    {"action": "ACE inhibitor (if hemodynamically stable)", "rationale": "Cardioprotection and afterload reduction"}
                ],
                "reasoning": "Elevated troponin with ST elevation on ECG is diagnostic of STEMI. Immediate reperfusion is critical. Dual antiplatelet therapy and statin are standard of care.",
                "key_points": [
                    "Time is muscle - need immediate reperfusion",
                    "STEMI diagnosis requires ST elevation + cardiac enzymes",
                    "Dual antiplatelet therapy is essential",
                    "Assess for contraindications to thrombolytics"
                ],
                "critical_actions": [
                    "Activate cardiac catheterization lab or prepare for thrombolytics",
                    "Administer dual antiplatelet therapy",
                    "Obtain serial troponins",
                    "Monitor for complications (arrhythmias, heart failure)"
                ],
                "contraindications": [
                    "Active bleeding",
                    "Recent major surgery",
                    "History of intracranial hemorrhage",
                    "Severe uncontrolled hypertension"
                ],
                "follow_up": [
                    "Cardiac catheterization within 90 minutes",
                    "Serial troponins q6h x3",
                    "Echocardiogram to assess wall motion",
                    "Cardiac rehabilitation referral"
                ]
            },
            "grading_criteria": {
                "diagnostic_accuracy_weight": 0.30,
                "treatment_appropriateness_weight": 0.30,
                "clinical_reasoning_weight": 0.20,
                "completeness_weight": 0.10,
                "safety_weight": 0.10
            },
            "time_limit": 900,  # 15 minutes
            "difficulty_score": 7.5,
            "category": "Emergency Medicine"
        },
        {
            "title": "Pediatric Respiratory Distress",
            "description": "A 2-year-old child presents with difficulty breathing",
            "patient_info": {
                "age": 2,
                "gender": "Female",
                "chief_complaint": "Cough and difficulty breathing for 3 days, worsening today",
                "vital_signs": {
                    "bp": "95/60",
                    "hr": 140,
                    "rr": 50,
                    "temp": 101.2,
                    "spo2": 92
                },
                "medical_history": ["Premature birth at 32 weeks", "History of bronchiolitis at 6 months"],
                "current_medications": [],
                "allergies": ["None known"]
            },
            "clinical_data": {
                "lab_results": [
                    {"test": "WBC", "value": "12,000/mm³", "normal_range": "5,000-15,000/mm³", "status": "Normal"},
                    {"test": "RSV PCR", "value": "Positive", "normal_range": "Negative", "status": "Positive"}
                ],
                "imaging": [
                    {"type": "Chest X-ray", "findings": "Bilateral perihilar infiltrates, hyperinflation", "impression": "Consistent with bronchiolitis"}
                ],
                "physical_exam": [
                    {"finding": "General appearance", "description": "Tachypneic, nasal flaring, subcostal retractions"},
                    {"finding": "Respiratory", "description": "Wheezing bilaterally, prolonged expiratory phase, decreased air entry"},
                    {"finding": "Cardiovascular", "description": "Tachycardic, regular rhythm, no murmurs"},
                    {"finding": "Neurologic", "description": "Alert but irritable, responds to parents"}
                ],
                "additional_history": "Symptoms started 3 days ago with runny nose and cough. Today developed difficulty breathing. No improvement with albuterol at home."
            },
            "question": "What is your diagnosis and management plan for this child?",
            "expected_answer": {
                "primary_diagnosis": "Bronchiolitis secondary to RSV infection",
                "differential_diagnoses": [
                    "Asthma",
                    "Pneumonia",
                    "Foreign body aspiration",
                    "Pertussis"
                ],
                "treatment_plan": [
                    {"action": "Supportive care - oxygen therapy to maintain SpO2 >92%", "rationale": "Maintain adequate oxygenation"},
                    {"action": "Suctioning as needed", "rationale": "Clear nasal secretions"},
                    {"action": "IV fluids if unable to feed", "rationale": "Prevent dehydration"},
                    {"action": "Monitor respiratory status closely", "rationale": "Watch for respiratory failure"},
                    {"action": "Consider ICU transfer if worsening", "rationale": "May need respiratory support"}
                ],
                "reasoning": "RSV bronchiolitis is a clinical diagnosis. Supportive care is mainstay. Avoid unnecessary antibiotics. Bronchodilators may be trialed but often not effective.",
                "key_points": [
                    "Bronchiolitis is primarily a viral illness",
                    "Supportive care is the mainstay of treatment",
                    "Antibiotics are not indicated unless bacterial superinfection",
                    "Monitor for respiratory failure"
                ],
                "critical_actions": [
                    "Assess respiratory status and oxygen saturation",
                    "Provide oxygen support if needed",
                    "Ensure adequate hydration",
                    "Monitor for signs of respiratory failure"
                ],
                "contraindications": [
                    "Routine use of antibiotics",
                    "Corticosteroids (not typically helpful)",
                    "Over-aggressive bronchodilator therapy"
                ],
                "follow_up": [
                    "Monitor respiratory status",
                    "Reassess in 4-6 hours",
                    "Discharge when stable and feeding well",
                    "Parent education on supportive care"
                ]
            },
            "grading_criteria": {
                "diagnostic_accuracy_weight": 0.25,
                "treatment_appropriateness_weight": 0.30,
                "clinical_reasoning_weight": 0.25,
                "completeness_weight": 0.10,
                "safety_weight": 0.10
            },
            "time_limit": 600,  # 10 minutes
            "difficulty_score": 6.0,
            "category": "Pediatrics"
        },
        {
            "title": "Acute Appendicitis",
            "description": "A 22-year-old male with right lower quadrant pain",
            "patient_info": {
                "age": 22,
                "gender": "Male",
                "chief_complaint": "Right lower quadrant pain for 12 hours, migrating from periumbilical area",
                "vital_signs": {
                    "bp": "125/80",
                    "hr": 88,
                    "rr": 16,
                    "temp": 99.8,
                    "spo2": 99
                },
                "medical_history": ["None"],
                "current_medications": [],
                "allergies": ["None known"]
            },
            "clinical_data": {
                "lab_results": [
                    {"test": "WBC", "value": "14,500/mm³", "normal_range": "4,500-11,000/mm³", "status": "Elevated"},
                    {"test": "Neutrophils", "value": "85%", "normal_range": "40-70%", "status": "Elevated"},
                    {"test": "CRP", "value": "45 mg/L", "normal_range": "<3 mg/L", "status": "Elevated"},
                    {"test": "Urinalysis", "value": "Normal", "normal_range": "Normal", "status": "Normal"}
                ],
                "imaging": [
                    {"type": "CT Abdomen/Pelvis", "findings": "Enlarged appendix (11mm), wall thickening, periappendiceal fat stranding, no perforation", "impression": "Acute appendicitis"}
                ],
                "physical_exam": [
                    {"finding": "Abdomen", "description": "Tender in RLQ, guarding present, positive McBurney's point, positive Rovsing's sign, positive psoas sign"},
                    {"finding": "Rectal exam", "description": "Tender on right side"},
                    {"finding": "General appearance", "description": "Anxious, moving carefully"}
                ],
                "additional_history": "Pain started around umbilicus 12 hours ago, migrated to RLQ 6 hours ago. Associated with nausea and anorexia. No vomiting. No urinary symptoms."
            },
            "question": "What is your diagnosis and management plan?",
            "expected_answer": {
                "primary_diagnosis": "Acute appendicitis",
                "differential_diagnoses": [
                    "Mesenteric adenitis",
                    "Gastroenteritis",
                    "Renal colic",
                    "Testicular torsion",
                    "Crohn's disease"
                ],
                "treatment_plan": [
                    {"action": "NPO (nothing by mouth)", "rationale": "Prepare for possible surgery"},
                    {"action": "IV fluids", "rationale": "Maintain hydration"},
                    {"action": "IV antibiotics (cefotetan or cefoxitin)", "rationale": "Coverage for common pathogens"},
                    {"action": "Surgical consultation", "rationale": "Appendectomy is definitive treatment"},
                    {"action": "Appendectomy (laparoscopic or open)", "rationale": "Definitive treatment for appendicitis"}
                ],
                "reasoning": "Classic presentation with migration of pain, positive physical exam findings, elevated WBC, and confirmatory CT scan. Appendectomy is the standard of care.",
                "key_points": [
                    "Classic presentation: periumbilical pain migrating to RLQ",
                    "CT scan confirms diagnosis",
                    "Appendectomy is definitive treatment",
                    "Early intervention prevents perforation"
                ],
                "critical_actions": [
                    "Surgical consultation",
                    "Pre-operative antibiotics",
                    "Prepare for surgery",
                    "Monitor for signs of perforation"
                ],
                "contraindications": [
                    "Delay in surgical intervention",
                    "Inadequate antibiotic coverage"
                ],
                "follow_up": [
                    "Post-operative monitoring",
                    "Continue antibiotics post-op if perforated",
                    "Discharge when tolerating diet and afebrile"
                ]
            },
            "grading_criteria": {
                "diagnostic_accuracy_weight": 0.30,
                "treatment_appropriateness_weight": 0.30,
                "clinical_reasoning_weight": 0.20,
                "completeness_weight": 0.10,
                "safety_weight": 0.10
            },
            "time_limit": 720,  # 12 minutes
            "difficulty_score": 6.5,
            "category": "Surgery"
        },
        {
            "title": "Major Depressive Disorder",
            "description": "A 35-year-old female presents with persistent sadness and loss of interest",
            "patient_info": {
                "age": 35,
                "gender": "Female",
                "chief_complaint": "Feeling sad and hopeless for 3 months, unable to function at work",
                "vital_signs": {
                    "bp": "120/75",
                    "hr": 72,
                    "rr": 14,
                    "temp": 98.6,
                    "spo2": 99
                },
                "medical_history": ["Hypothyroidism (well-controlled)"],
                "current_medications": ["Levothyroxine 75mcg daily"],
                "allergies": ["None"]
            },
            "clinical_data": {
                "lab_results": [
                    {"test": "TSH", "value": "2.5 mIU/L", "normal_range": "0.4-4.0 mIU/L", "status": "Normal"},
                    {"test": "CBC", "value": "Normal", "normal_range": "Normal", "status": "Normal"},
                    {"test": "CMP", "value": "Normal", "normal_range": "Normal", "status": "Normal"}
                ],
                "imaging": [],
                "physical_exam": [
                    {"finding": "Mental status", "description": "Flat affect, poor eye contact, tearful at times"},
                    {"finding": "General appearance", "description": "Disheveled appearance, poor hygiene"},
                    {"finding": "Speech", "description": "Slow, soft, monotone"},
                    {"finding": "Mood", "description": "Depressed, hopeless"},
                    {"finding": "Thought content", "description": "Reports thoughts of worthlessness, passive suicidal ideation (no plan)"}
                ],
                "additional_history": "Patient reports 3 months of persistent sadness, anhedonia, poor sleep, poor appetite with 10lb weight loss, fatigue, difficulty concentrating, and feelings of worthlessness. PHQ-9 score: 18 (moderate-severe depression). No psychotic features. No history of mania."
            },
            "question": "What is your diagnosis and treatment plan?",
            "expected_answer": {
                "primary_diagnosis": "Major Depressive Disorder, single episode, moderate-severe",
                "differential_diagnoses": [
                    "Adjustment disorder with depressed mood",
                    "Bipolar disorder (depressed episode)",
                    "Persistent depressive disorder (dysthymia)",
                    "Medical condition causing depression (hypothyroidism - ruled out)"
                ],
                "treatment_plan": [
                    {"action": "SSRI antidepressant (e.g., sertraline 50mg daily, titrate to 100-200mg)", "rationale": "First-line treatment for MDD"},
                    {"action": "Psychotherapy (CBT or interpersonal therapy)", "rationale": "Evidence-based psychotherapy for depression"},
                    {"action": "Safety assessment - no active suicidal plan", "rationale": "Patient safety is priority"},
                    {"action": "Regular follow-up in 2-4 weeks", "rationale": "Monitor response and adjust treatment"},
                    {"action": "Education about medication side effects and timeline", "rationale": "Set expectations (2-4 weeks for effect)"}
                ],
                "reasoning": "PHQ-9 score of 18 indicates moderate-severe depression. Patient meets criteria for MDD with 5+ symptoms for 2+ weeks. SSRIs are first-line. Psychotherapy is adjunctive. Need to monitor for suicidal ideation.",
                "key_points": [
                    "MDD diagnosis requires 5+ symptoms for 2+ weeks",
                    "SSRIs are first-line pharmacotherapy",
                    "Psychotherapy is evidence-based adjunct",
                    "Monitor for suicidal ideation closely",
                    "Response takes 2-4 weeks"
                ],
                "critical_actions": [
                    "Safety assessment (suicide risk)",
                    "Initiate SSRI",
                    "Refer for psychotherapy",
                    "Schedule close follow-up"
                ],
                "contraindications": [
                    "MAOIs with SSRIs",
                    "Pregnancy without careful consideration",
                    "Known drug interactions"
                ],
                "follow_up": [
                    "Follow-up in 2-4 weeks",
                    "Monitor for side effects",
                    "Assess response and adjust dose",
                    "Continue for 6-12 months after remission"
                ]
            },
            "grading_criteria": {
                "diagnostic_accuracy_weight": 0.30,
                "treatment_appropriateness_weight": 0.30,
                "clinical_reasoning_weight": 0.25,
                "completeness_weight": 0.10,
                "safety_weight": 0.05
            },
            "time_limit": 900,  # 15 minutes
            "difficulty_score": 7.0,
            "category": "Psychiatry"
        },
        {
            "title": "Community-Acquired Pneumonia",
            "description": "A 68-year-old male with fever, cough, and shortness of breath",
            "patient_info": {
                "age": 68,
                "gender": "Male",
                "chief_complaint": "Fever, productive cough, and shortness of breath for 4 days",
                "vital_signs": {
                    "bp": "135/85",
                    "hr": 102,
                    "rr": 22,
                    "temp": 101.8,
                    "spo2": 94
                },
                "medical_history": ["COPD", "Type 2 Diabetes", "Hypertension"],
                "current_medications": ["Metformin 1000mg BID", "Albuterol inhaler PRN", "Lisinopril 10mg daily"],
                "allergies": ["Penicillin - rash"]
            },
            "clinical_data": {
                "lab_results": [
                    {"test": "WBC", "value": "16,000/mm³", "normal_range": "4,500-11,000/mm³", "status": "Elevated"},
                    {"test": "Neutrophils", "value": "82%", "normal_range": "40-70%", "status": "Elevated"},
                    {"test": "CRP", "value": "120 mg/L", "normal_range": "<3 mg/L", "status": "Elevated"},
                    {"test": "Procalcitonin", "value": "0.8 ng/mL", "normal_range": "<0.1 ng/mL", "status": "Elevated"},
                    {"test": "Blood cultures", "value": "Pending", "normal_range": "Negative", "status": "Pending"}
                ],
                "imaging": [
                    {"type": "Chest X-ray", "findings": "Right lower lobe consolidation with air bronchograms", "impression": "Community-acquired pneumonia"}
                ],
                "physical_exam": [
                    {"finding": "Respiratory", "description": "Decreased breath sounds and dullness to percussion in right lower lobe, crackles present"},
                    {"finding": "Cardiovascular", "description": "Tachycardic, regular rhythm, no murmurs"},
                    {"finding": "General appearance", "description": "Ill-appearing, tachypneic"}
                ],
                "additional_history": "Patient reports 4 days of fever, productive cough with yellow-green sputum, and increasing shortness of breath. No improvement with rest. Smoker, 30 pack-years."
            },
            "question": "What is your diagnosis and management plan?",
            "expected_answer": {
                "primary_diagnosis": "Community-acquired pneumonia (CAP), likely bacterial",
                "differential_diagnoses": [
                    "Viral pneumonia",
                    "COPD exacerbation",
                    "Heart failure",
                    "Pulmonary embolism",
                    "Tuberculosis"
                ],
                "treatment_plan": [
                    {"action": "Chest X-ray confirms pneumonia", "rationale": "Diagnostic imaging"},
                    {"action": "Blood cultures and sputum culture", "rationale": "Identify pathogen"},
                    {"action": "IV antibiotics (Ceftriaxone 1g daily + Azithromycin 500mg daily)", "rationale": "Coverage for CAP pathogens (S. pneumoniae, H. influenzae, atypical)"},
                    {"action": "Oxygen therapy to maintain SpO2 >90%", "rationale": "Supportive care"},
                    {"action": "IV fluids if needed", "rationale": "Maintain hydration"},
                    {"action": "CURB-65 score assessment", "rationale": "Determine severity and need for hospitalization"}
                ],
                "reasoning": "Chest X-ray shows consolidation. Elevated WBC and procalcitonin suggest bacterial infection. Patient has risk factors (age, COPD, diabetes). CURB-65 helps determine inpatient vs outpatient management.",
                "key_points": [
                    "CAP diagnosis: clinical + imaging",
                    "CURB-65 score helps determine severity",
                    "Antibiotic choice based on risk factors",
                    "Cover atypical pathogens if indicated",
                    "Monitor for complications"
                ],
                "critical_actions": [
                    "Obtain cultures before antibiotics",
                    "Start empiric antibiotics promptly",
                    "Assess severity (CURB-65)",
                    "Monitor oxygen saturation",
                    "Reassess in 48-72 hours"
                ],
                "contraindications": [
                    "Penicillin allergy (use alternative)",
                    "Delayed antibiotic initiation",
                    "Inadequate coverage for risk factors"
                ],
                "follow_up": [
                    "Reassess in 48-72 hours",
                    "Switch to oral when improving",
                    "Complete 5-7 day course",
                    "Follow-up chest X-ray if slow to improve"
                ]
            },
            "grading_criteria": {
                "diagnostic_accuracy_weight": 0.30,
                "treatment_appropriateness_weight": 0.30,
                "clinical_reasoning_weight": 0.20,
                "completeness_weight": 0.10,
                "safety_weight": 0.10
            },
            "time_limit": 900,  # 15 minutes
            "difficulty_score": 7.0,
            "category": "Internal Medicine"
        }
    ]
    
    print("\nCreating sample scenarios...")
    for i, scenario_data in enumerate(scenarios_data, 1):
        scenario = MedicalScenario(
            title=scenario_data["title"],
            description=scenario_data["description"],
            patient_info=scenario_data["patient_info"],
            clinical_data=scenario_data["clinical_data"],
            question=scenario_data["question"],
            expected_answer=scenario_data["expected_answer"],
            grading_criteria=scenario_data["grading_criteria"],
            time_limit=scenario_data["time_limit"],
            difficulty_score=scenario_data["difficulty_score"],
            created_by=str(user.id),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            metadata={"category": scenario_data.get("category", "General")}
        )
        
        scenario_dict = scenario.to_dict()
        result = await db.medical_scenarios.insert_one(scenario_dict)
        scenario.id = str(result.inserted_id)
        scenario_ids.append(scenario.id)
        
        print(f"  ✓ Created scenario {i}: {scenario.title} (ID: {scenario.id})")
    
    # Create indexes
    await db.medical_scenarios.create_indexes(MedicalScenario.get_indexes())
    
    return scenario_ids


async def create_sample_tests(user: User, scenario_ids: list[str]) -> list[str]:
    """
    Create sample medical tests
    
    Args:
        user: User creating the tests
        scenario_ids: List of scenario IDs to associate with tests
        
    Returns:
        List of test IDs
    """
    db = get_database()
    test_ids = []
    
    # Distribute scenarios across tests
    tests_data = [
        {
            "title": "Emergency Medicine Fundamentals",
            "description": "Test your knowledge of common emergency medicine scenarios including cardiac, respiratory, and trauma cases.",
            "category": TestCategory.EMERGENCY_MEDICINE,
            "difficulty": DifficultyLevel.INTERMEDIATE,
            "time_limit": 90,  # 90 minutes
            "passing_score": 70.0,
            "max_attempts": 3,
            "scenarios": scenario_ids[:1] if len(scenario_ids) >= 1 else [],  # First scenario (AMI)
            "tags": ["emergency", "cardiac", "trauma", "resuscitation"],
            "is_published": True
        },
        {
            "title": "Pediatric Emergency Cases",
            "description": "Assess your skills in pediatric emergency medicine, including respiratory distress, fever, and common pediatric emergencies.",
            "category": TestCategory.PEDIATRICS,
            "difficulty": DifficultyLevel.INTERMEDIATE,
            "time_limit": 60,  # 60 minutes
            "passing_score": 75.0,
            "max_attempts": 3,
            "scenarios": scenario_ids[1:2] if len(scenario_ids) >= 2 else [],  # Second scenario (Pediatric)
            "tags": ["pediatrics", "emergency", "respiratory", "children"],
            "is_published": True
        },
        {
            "title": "General Surgery Cases",
            "description": "Test your knowledge of common general surgery scenarios including acute abdomen, appendicitis, and surgical emergencies.",
            "category": TestCategory.SURGERY,
            "difficulty": DifficultyLevel.INTERMEDIATE,
            "time_limit": 75,  # 75 minutes
            "passing_score": 70.0,
            "max_attempts": 3,
            "scenarios": scenario_ids[2:3] if len(scenario_ids) >= 3 else [],  # Third scenario (Appendicitis)
            "tags": ["surgery", "acute abdomen", "appendicitis", "general surgery"],
            "is_published": True
        },
        {
            "title": "Psychiatric Assessment",
            "description": "Evaluate your understanding of psychiatric disorders, mental health assessment, and treatment planning.",
            "category": TestCategory.PSYCHIATRY,
            "difficulty": DifficultyLevel.ADVANCED,
            "time_limit": 60,  # 60 minutes
            "passing_score": 75.0,
            "max_attempts": 2,
            "scenarios": scenario_ids[3:4] if len(scenario_ids) >= 4 else [],  # Fourth scenario (MDD)
            "tags": ["psychiatry", "mental health", "depression", "assessment"],
            "is_published": True
        },
        {
            "title": "Internal Medicine Cases",
            "description": "Comprehensive test covering common internal medicine scenarios including infectious diseases, cardiovascular, and pulmonary conditions.",
            "category": TestCategory.INTERNAL_MEDICINE,
            "difficulty": DifficultyLevel.ADVANCED,
            "time_limit": 120,  # 120 minutes
            "passing_score": 70.0,
            "max_attempts": 3,
            "scenarios": scenario_ids[4:5] if len(scenario_ids) >= 5 else [],  # Fifth scenario (Pneumonia)
            "tags": ["internal medicine", "infectious disease", "pneumonia", "cardiology"],
            "is_published": True
        },
        {
            "title": "Comprehensive Medical Assessment",
            "description": "A comprehensive test covering multiple specialties with scenarios from emergency medicine, internal medicine, surgery, and pediatrics.",
            "category": TestCategory.INTERNAL_MEDICINE,
            "difficulty": DifficultyLevel.EXPERT,
            "time_limit": 180,  # 180 minutes
            "passing_score": 75.0,
            "max_attempts": 2,
            "scenarios": scenario_ids[:5] if len(scenario_ids) >= 5 else [],  # All scenarios
            "tags": ["comprehensive", "multi-specialty", "advanced", "expert"],
            "is_published": False  # Draft test
        }
    ]
    
    print("\nCreating sample tests...")
    for i, test_data in enumerate(tests_data, 1):
        test = MedicalTest(
            title=test_data["title"],
            description=test_data["description"],
            category=test_data["category"],
            difficulty=test_data["difficulty"],
            time_limit=test_data["time_limit"],
            passing_score=test_data["passing_score"],
            max_attempts=test_data["max_attempts"],
            scenarios=test_data["scenarios"],
            tags=test_data["tags"],
            created_by=str(user.id),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            is_active=True,
            is_published=test_data["is_published"]
        )
        
        test_dict = test.to_dict()
        result = await db.medical_tests.insert_one(test_dict)
        test.id = str(result.inserted_id)
        test_ids.append(test.id)
        
        scenario_count = len(test.scenarios)
        status = "Published" if test.is_published else "Draft"
        print(f"  ✓ Created test {i}: {test.title} ({scenario_count} scenarios, {status}, ID: {test.id})")
    
    # Create indexes
    await db.medical_tests.create_indexes(MedicalTest.get_indexes())
    
    return test_ids


async def seed_tests():
    """Main seeding function"""
    print("="*60)
    print("Medical Tests & Scenarios Seeding Script")
    print("="*60)
    
    try:
        # Connect to database
        await connect_db()
        print("\n✓ Database connected")
        
        # Get or create seed user
        user = await get_or_create_seed_user()
        
        # Create scenarios
        scenario_ids = await create_sample_scenarios(user)
        print(f"\n✓ Created {len(scenario_ids)} scenarios")
        
        # Create tests
        test_ids = await create_sample_tests(user, scenario_ids)
        print(f"\n✓ Created {len(test_ids)} tests")
        
        print("\n" + "="*60)
        print("Seeding Complete!")
        print("="*60)
        print(f"\nSummary:")
        print(f"  • Scenarios created: {len(scenario_ids)}")
        print(f"  • Tests created: {len(test_ids)}")
        print(f"  • Seed user: {user.email}")
        print("\nYou can now access the tests via the API endpoints.")
        
    except Exception as e:
        print(f"\n✗ Error during seeding: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        await close_db()


if __name__ == "__main__":
    asyncio.run(seed_tests())

