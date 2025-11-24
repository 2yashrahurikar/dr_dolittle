"""
Case Generator: Generate random medical cases for testing

This utility generates random medical cases with proper schema for testing
and development purposes. Cases are generated with realistic medical data
following the Case model structure.

Usage:
    generator = CaseGenerator()
    case = await generator.generate_random_case(
        specialty="Surgery",
        difficulty="Intermediate"
    )
"""
import random
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from app.models.medical_prep.case import (
    Case,
    CaseBackground,
    Rubric,
    GoldenResponses,
    Specialty,
    DifficultyLevel
)

logger = logging.getLogger(__name__)


class CaseGenerator:
    """
    Generator for random medical cases.
    
    This class generates realistic medical cases with proper schema
    for testing and development.
    """
    
    # Medical case templates
    CASE_TEMPLATES = {
        "Surgery": [
            {
                "title": "Infected Wound with Exposed Hardware",
                "vignette": "{age}-year-old {sex} with infected wound and exposed hardware {time} post-surgery",
                "tags": ["infection", "hardware", "wound", "surgery"],
                "comorbidities": ["Diabetes", "Hypertension", "Obesity"],
                "allergies": ["Penicillin", "Latex", "Sulfa"],
                "medications": ["Metformin", "Lisinopril", "Aspirin"]
            },
            {
                "title": "Acute Appendicitis",
                "vignette": "{age}-year-old {sex} with right lower quadrant pain for {duration} hours",
                "tags": ["appendicitis", "acute", "abdomen", "surgery"],
                "comorbidities": ["None"],
                "allergies": ["Penicillin"],
                "medications": ["None"]
            },
            {
                "title": "Cholecystitis",
                "vignette": "{age}-year-old {sex} with right upper quadrant pain and fever",
                "tags": ["cholecystitis", "gallbladder", "acute", "surgery"],
                "comorbidities": ["Diabetes", "Obesity"],
                "allergies": ["None"],
                "medications": ["Metformin"]
            },
            {
                "title": "Bowel Obstruction",
                "vignette": "{age}-year-old {sex} with abdominal distension and vomiting",
                "tags": ["bowel", "obstruction", "abdomen", "surgery"],
                "comorbidities": ["Previous surgery", "Hernia"],
                "allergies": ["None"],
                "medications": ["None"]
            },
            {
                "title": "Traumatic Injury with Open Fracture",
                "vignette": "{age}-year-old {sex} with open fracture after {mechanism}",
                "tags": ["trauma", "fracture", "open", "surgery"],
                "comorbidities": ["None"],
                "allergies": ["Penicillin"],
                "medications": ["None"]
            }
        ],
        "Emergency Medicine": [
            {
                "title": "Chest Pain - Possible MI",
                "vignette": "{age}-year-old {sex} with chest pain radiating to left arm",
                "tags": ["chest pain", "cardiac", "MI", "emergency"],
                "comorbidities": ["Hypertension", "Diabetes", "Smoking"],
                "allergies": ["Aspirin"],
                "medications": ["Lisinopril", "Metformin"]
            },
            {
                "title": "Respiratory Distress",
                "vignette": "{age}-year-old {sex} with acute respiratory distress",
                "tags": ["respiratory", "distress", "emergency"],
                "comorbidities": ["COPD", "Asthma"],
                "allergies": ["None"],
                "medications": ["Albuterol", "Prednisone"]
            }
        ],
        "Plastic Surgery": [
            {
                "title": "Burn Injury",
                "vignette": "{age}-year-old {sex} with {percentage}% TBSA burn",
                "tags": ["burn", "trauma", "plastic surgery"],
                "comorbidities": ["None"],
                "allergies": ["None"],
                "medications": ["None"]
            },
            {
                "title": "Facial Laceration",
                "vignette": "{age}-year-old {sex} with facial laceration after {mechanism}",
                "tags": ["laceration", "facial", "plastic surgery"],
                "comorbidities": ["None"],
                "allergies": ["None"],
                "medications": ["None"]
            }
        ]
    }
    
    # Disclosure templates
    HPI_TEMPLATES = [
        "Patient presents with {chief_complaint}. Onset was {onset_time}. Associated symptoms include {symptoms}.",
        "{age}-year-old {sex} with history of {comorbidities} presents with {chief_complaint}.",
        "Chief complaint: {chief_complaint}. Duration: {duration}. Severity: {severity}."
    ]
    
    PE_TEMPLATES = [
        "Vital signs: BP {bp}, HR {hr}, RR {rr}, Temp {temp}, O2 Sat {o2}%. General: {general}. {system_specific}.",
        "Physical examination reveals: {findings}. Vital signs stable.",
        "Exam findings: {findings}. Patient appears {appearance}."
    ]
    
    LAB_TEMPLATES = [
        {"name": "WBC", "value": "{wbc} K/uL"},
        {"name": "Hemoglobin", "value": "{hgb} g/dL"},
        {"name": "Platelets", "value": "{plt} K/uL"},
        {"name": "Creatinine", "value": "{creat} mg/dL"},
        {"name": "Glucose", "value": "{glucose} mg/dL"}
    ]
    
    IMAGING_TEMPLATES = [
        {"modality": "XR", "finding": "{finding}"},
        {"modality": "CT", "finding": "{finding}"},
        {"modality": "MRI", "finding": "{finding}"},
        {"modality": "US", "finding": "{finding}"}
    ]
    
    def __init__(self):
        """Initialize case generator"""
        pass
    
    def generate_random_case(
        self,
        specialty: Optional[str] = None,
        difficulty: Optional[str] = None,
        user_id: str = "system"
    ) -> Case:
        """
        Generate a random medical case.
        
        Args:
            specialty: Medical specialty (default: random)
            difficulty: Difficulty level (default: random)
            user_id: User ID for created_by field
        
        Returns:
            Generated Case instance
        """
        # Select specialty
        if not specialty:
            specialty = random.choice(list(Specialty)).value
        else:
            specialty = Specialty(specialty).value
        
        # Select difficulty
        if not difficulty:
            difficulty = random.choice(list(DifficultyLevel)).value
        else:
            difficulty = DifficultyLevel(difficulty).value
        
        # Get template for specialty
        templates = self.CASE_TEMPLATES.get(specialty, self.CASE_TEMPLATES["Surgery"])
        template = random.choice(templates)
        
        # Generate patient demographics
        age = random.randint(18, 80)
        sex = random.choice(["M", "F"])
        
        # Generate case data
        title = template["title"]
        vignette = self._format_vignette(template["vignette"], age, sex)
        tags = template["tags"]
        
        # Generate background
        background = self._generate_background(age, sex, template)
        
        # Generate phases
        phases = self._generate_phases(specialty, difficulty, title)
        
        # Generate rubric
        rubric = self._generate_rubric()
        
        # Generate golden responses
        golden_responses = self._generate_golden_responses(title, specialty)
        
        # Create case
        case = Case(
            title=title,
            vignette_one_liner=vignette,
            tags=tags,
            specialty=Specialty(specialty),
            difficulty=DifficultyLevel(difficulty),
            background=background,
            phases=phases,
            complication_branches=[],
            rubric=rubric,
            golden_responses=golden_responses,
            created_by=user_id,
            is_published=True
        )
        
        return case
    
    def _format_vignette(self, template: str, age: int, sex: str) -> str:
        """Format vignette template with values"""
        replacements = {
            "age": str(age),
            "sex": "male" if sex == "M" else "female",
            "time": random.choice(["2 weeks", "1 month", "3 months", "6 months"]),
            "duration": str(random.randint(6, 48)),
            "percentage": str(random.randint(10, 40)),
            "mechanism": random.choice(["MVA", "fall", "assault", "work injury"])
        }
        
        result = template
        for key, value in replacements.items():
            result = result.replace(f"{{{key}}}", value)
        
        return result
    
    def _generate_background(
        self,
        age: int,
        sex: str,
        template: Dict[str, Any]
    ) -> CaseBackground:
        """Generate patient background"""
        return CaseBackground(
            age=age,
            sex=sex,
            comorbid=random.sample(template["comorbidities"], k=random.randint(0, len(template["comorbidities"]))),
            allergies=random.sample(template["allergies"], k=random.randint(0, len(template["allergies"]))),
            meds=random.sample(template["medications"], k=random.randint(0, len(template["medications"]))),
            tetanus_status=random.choice(["up_to_date", "unknown", "due", "n/a"])
        )
    
    def _generate_phases(
        self,
        specialty: str,
        difficulty: str,
        case_title: str
    ) -> List[Dict[str, Any]]:
        """Generate all 7 phases for a case"""
        phases = []
        
        # Phase 1: Case Intro
        phases.append({
            "name": "Case Intro",
            "examiner_prompts": [
                f"Welcome. You have a {case_title} case. How would you like to proceed?",
                f"Here's your case: {case_title}. What's your initial approach?"
            ],
            "allowed_disclosures": [],
            "disclosures": {},
            "phase_rules": {
                "transition_on": ["candidate_requests_workup", "time"],
                "time_limit_s": 120
            }
        })
        
        # Phase 2: Workup
        phases.append({
            "name": "Workup",
            "examiner_prompts": [
                "What information would you like to gather?",
                "What workup would you order?"
            ],
            "allowed_disclosures": ["HPI", "PE", "Labs", "Imaging"],
            "disclosures": {
                "HPI": self._generate_hpi(case_title),
                "PE": self._generate_pe(),
                "Labs": self._generate_labs(),
                "Imaging": self._generate_imaging()
            },
            "phase_rules": {
                "transition_on": ["candidate_requests_op_plan", "time"],
                "time_limit_s": 600
            }
        })
        
        # Phase 3: Op Plan
        phases.append({
            "name": "Op Plan",
            "examiner_prompts": [
                "What's your operative plan?",
                "How would you proceed surgically?"
            ],
            "allowed_disclosures": [],
            "disclosures": {},
            "phase_rules": {
                "transition_on": ["candidate_requests_intraop", "time"],
                "time_limit_s": 300
            }
        })
        
        # Phase 4: Intraop
        phases.append({
            "name": "Intraop",
            "examiner_prompts": [
                "Walk me through the procedure.",
                "What do you find intraoperatively?"
            ],
            "allowed_disclosures": ["OR_Findings"],
            "disclosures": {
                "OR_Findings": self._generate_or_findings(case_title)
            },
            "phase_rules": {
                "transition_on": ["candidate_requests_complication", "candidate_requests_postop", "time"],
                "time_limit_s": 600
            }
        })
        
        # Phase 5: Complication (optional)
        phases.append({
            "name": "Complication",
            "examiner_prompts": [
                "A complication arises. How do you manage it?",
                "There's a complication. What's your approach?"
            ],
            "allowed_disclosures": [],
            "disclosures": {},
            "phase_rules": {
                "transition_on": ["candidate_requests_postop", "time"],
                "time_limit_s": 300
            }
        })
        
        # Phase 6: Post-op
        phases.append({
            "name": "Post-op",
            "examiner_prompts": [
                "What's your post-operative plan?",
                "How do you manage the patient post-operatively?"
            ],
            "allowed_disclosures": [],
            "disclosures": {},
            "phase_rules": {
                "transition_on": ["candidate_requests_debrief", "time"],
                "time_limit_s": 300
            }
        })
        
        # Phase 7: Debrief
        phases.append({
            "name": "Debrief",
            "examiner_prompts": [
                "Any final thoughts?",
                "What alternatives would you consider?"
            ],
            "allowed_disclosures": [],
            "disclosures": {},
            "phase_rules": {
                "transition_on": ["candidate_completes", "time"],
                "time_limit_s": 180
            }
        })
        
        return phases
    
    def _generate_hpi(self, case_title: str) -> str:
        """Generate History of Present Illness"""
        templates = [
            f"Patient presents with {case_title.lower()}. Symptoms began {random.randint(1, 7)} days ago.",
            f"Chief complaint: {case_title.lower()}. Progressive worsening over {random.randint(2, 14)} days.",
            f"History: {case_title.lower()}. Onset: {random.randint(1, 5)} days ago. Severity: {random.choice(['mild', 'moderate', 'severe'])}."
        ]
        return random.choice(templates)
    
    def _generate_pe(self) -> str:
        """Generate Physical Exam findings"""
        vital_signs = {
            "bp": f"{random.randint(100, 160)}/{random.randint(60, 100)}",
            "hr": random.randint(60, 120),
            "rr": random.randint(12, 20),
            "temp": round(random.uniform(36.5, 39.0), 1),
            "o2": random.randint(94, 100)
        }
        
        templates = [
            f"Vital signs: BP {vital_signs['bp']}, HR {vital_signs['hr']}, RR {vital_signs['rr']}, Temp {vital_signs['temp']}°C, O2 Sat {vital_signs['o2']}%. General: {random.choice(['well-appearing', 'ill-appearing', 'comfortable', 'in distress'])}.",
            f"Physical exam: {random.choice(['Normal', 'Abnormal'])} findings. Vital signs stable.",
            f"Exam: {random.choice(['Unremarkable', 'Significant findings present'])}. Patient appears {random.choice(['comfortable', 'uncomfortable', 'distressed'])}."
        ]
        return random.choice(templates)
    
    def _generate_labs(self) -> List[Dict[str, str]]:
        """Generate lab results"""
        labs = [
            {"name": "WBC", "value": f"{random.randint(4, 15)} K/uL"},
            {"name": "Hemoglobin", "value": f"{random.randint(10, 16)} g/dL"},
            {"name": "Platelets", "value": f"{random.randint(150, 450)} K/uL"},
            {"name": "Creatinine", "value": f"{round(random.uniform(0.7, 1.5), 2)} mg/dL"},
            {"name": "Glucose", "value": f"{random.randint(80, 200)} mg/dL"}
        ]
        return random.sample(labs, k=random.randint(3, 5))
    
    def _generate_imaging(self) -> List[Dict[str, str]]:
        """Generate imaging results"""
        modalities = ["XR", "CT", "MRI", "US"]
        findings = [
            "Normal",
            "Abnormal findings consistent with diagnosis",
            "Significant pathology noted",
            "Findings suggestive of condition"
        ]
        
        imaging = []
        for modality in random.sample(modalities, k=random.randint(1, 2)):
            imaging.append({
                "modality": modality,
                "finding": random.choice(findings)
            })
        
        return imaging
    
    def _generate_or_findings(self, case_title: str) -> str:
        """Generate OR findings"""
        templates = [
            f"Intraoperative findings consistent with {case_title.lower()}.",
            f"OR findings: {random.choice(['Normal anatomy', 'Pathology noted', 'Complications encountered'])}.",
            f"Intraoperative: {random.choice(['Unremarkable', 'Significant findings'])}."
        ]
        return random.choice(templates)
    
    def _generate_rubric(self) -> Rubric:
        """Generate evaluation rubric"""
        return Rubric(
            weights={
                "diagnosis": random.randint(10, 15),
                "workup": random.randint(15, 25),
                "op_plan": random.randint(20, 25),
                "technique": random.randint(15, 20),
                "complication": random.randint(15, 20),
                "postop": random.randint(10, 15)
            }
        )
    
    def _generate_golden_responses(self, case_title: str, specialty: str) -> GoldenResponses:
        """Generate golden responses (pearls and pitfalls)"""
        pearls = [
            f"Key learning point for {case_title}",
            f"Important consideration in {specialty}",
            "Critical management step"
        ]
        
        pitfalls = [
            f"Common mistake in {case_title}",
            f"Avoid this error in {specialty}",
            "Critical pitfall to avoid"
        ]
        
        return GoldenResponses(
            pearls=pearls,
            pitfalls=pitfalls
        )
    
    async def generate_and_save_case(
        self,
        specialty: Optional[str] = None,
        difficulty: Optional[str] = None,
        user_id: str = "system"
    ) -> Case:
        """
        Generate a random case and save it to database.
        
        Args:
            specialty: Medical specialty (default: random)
            difficulty: Difficulty level (default: random)
            user_id: User ID for created_by field
        
        Returns:
            Generated and saved Case instance
        """
        from app.core.database import get_database
        
        # Generate case
        case = self.generate_random_case(specialty, difficulty, user_id)
        
        # Save to database
        from app.core.database import get_database
        from bson import ObjectId
        
        db = get_database()
        case_dict = case.to_dict()
        result = await db.cases.insert_one(case_dict)
        case.id = str(result.inserted_id)
        
        logger.info(f"Generated and saved case: {case.title} (ID: {case.id})")
        
        return case

