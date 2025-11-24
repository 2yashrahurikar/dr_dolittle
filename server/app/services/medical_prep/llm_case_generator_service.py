"""
LLM Case Generator Service: Generate complete cases from scenario using LLM

This service uses LLM to generate complete medical cases from a simple scenario
description. The LLM generates all phases, disclosures, rubric, and golden responses.

Usage:
    service = LLMCaseGeneratorService()
    case = await service.generate_case_from_scenario(
        scenario="45-year-old male with infected knee wound",
        specialty="Surgery",
        difficulty="Intermediate"
    )
"""
import logging
import json
import re
from typing import Dict, Any, Optional
from app.services.llm.llm_service import LLMService
from app.models.medical_prep.case import (
    Case,
    CaseBackground,
    Rubric,
    GoldenResponses,
    Specialty,
    DifficultyLevel
)

logger = logging.getLogger(__name__)


class LLMCaseGeneratorService:
    """
    Service for generating complete medical cases from scenario using LLM.
    
    This service takes a simple scenario description and uses LLM to generate
    a complete case with all phases, disclosures, rubric, and golden responses.
    """
    
    def __init__(self):
        """Initialize LLM case generator service"""
        self.llm_service = LLMService(temperature=0.7)  # Creative for case generation
    
    async def generate_scenario(
        self,
        specialty: Optional[str] = None,
        difficulty: Optional[str] = None
    ) -> str:
        """
        Generate a medical case scenario using LLM.
        
        This method generates a realistic medical case scenario that can be used
        as a starting point for case creation. The scenario is a brief one-liner
        description suitable for oral boards simulation.
        
        Args:
            specialty: Medical specialty (optional, will be random if not provided)
            difficulty: Difficulty level (optional, will be random if not provided)
        
        Returns:
            Generated scenario string (one-liner, 10-500 characters)
        """
        logger.info(f"Generating scenario for specialty={specialty}, difficulty={difficulty}")
        
        # Build prompt for scenario generation
        specialty_context = f" in {specialty}" if specialty else ""
        difficulty_context = f" at {difficulty} level" if difficulty else ""
        
        prompt = f"""
        Generate a realistic medical case scenario for an oral boards examination{specialty_context}{difficulty_context}.
        
        The scenario should be:
        - A brief one-liner description (10-100 words)
        - Clinically realistic and appropriate for oral boards
        - Include patient demographics (age, sex) and key presenting complaint
        - Include relevant clinical context (e.g., timing, previous procedures, complications)
        - Suitable for a {difficulty or "intermediate"} difficulty level case
        
        Examples of good scenarios:
        - "45-year-old male with infected knee wound and exposed hardware 2 weeks post-ORIF"
        - "28-year-old female with acute appendicitis presenting to emergency department"
        - "65-year-old male with post-operative wound dehiscence 1 week after abdominal surgery"
        - "35-year-old construction worker with crush injury to hand requiring immediate evaluation"
        
        Generate ONE scenario. Return ONLY the scenario text, no additional explanation, no quotes, no markdown.
        """
        
        try:
            response = await self.llm_service.generate_examiner_response(
                prompt=prompt,
                context={"specialty": specialty, "difficulty": difficulty}
            )
            
            # Clean up response - remove quotes, markdown, extra whitespace
            scenario = response.strip()
            # Remove surrounding quotes if present
            if scenario.startswith('"') and scenario.endswith('"'):
                scenario = scenario[1:-1]
            elif scenario.startswith("'") and scenario.endswith("'"):
                scenario = scenario[1:-1]
            # Remove markdown code blocks if present
            scenario = re.sub(r'^```.*?\n', '', scenario, flags=re.MULTILINE)
            scenario = re.sub(r'\n```.*?$', '', scenario, flags=re.MULTILINE)
            scenario = scenario.strip()
            
            # Validate length
            if len(scenario) < 10:
                logger.warning(f"Generated scenario too short ({len(scenario)} chars), using fallback")
                return self._generate_fallback_scenario(specialty, difficulty)
            if len(scenario) > 500:
                logger.warning(f"Generated scenario too long ({len(scenario)} chars), truncating")
                scenario = scenario[:497] + "..."
            
            logger.info(f"Generated scenario: {scenario[:50]}...")
            return scenario
            
        except Exception as e:
            logger.error(f"Error generating scenario: {e}", exc_info=True)
            # Return fallback scenario
            return self._generate_fallback_scenario(specialty, difficulty)
    
    def _generate_fallback_scenario(
        self,
        specialty: Optional[str] = None,
        difficulty: Optional[str] = None
    ) -> str:
        """Generate a fallback scenario if LLM generation fails"""
        import random
        
        specialties = {
            "Surgery": [
                "45-year-old male with acute appendicitis presenting to emergency department",
                "65-year-old female with symptomatic cholelithiasis requiring evaluation",
                "35-year-old male with incarcerated inguinal hernia"
            ],
            "Emergency Medicine": [
                "28-year-old female with acute chest pain and shortness of breath",
                "50-year-old male with traumatic injury from motor vehicle accident",
                "22-year-old athlete with acute knee injury during competition"
            ],
            "Orthopedics": [
                "45-year-old male with infected knee wound and exposed hardware 2 weeks post-ORIF",
                "30-year-old female with displaced ankle fracture requiring surgical evaluation",
                "55-year-old male with chronic shoulder pain and limited range of motion"
            ],
            "Plastic Surgery": [
                "25-year-old female with facial laceration from dog bite requiring repair",
                "40-year-old male with burn injury to hand requiring immediate evaluation",
                "35-year-old female with complex wound requiring reconstruction"
            ],
            "Dermatology": [
                "50-year-old male with suspicious skin lesion requiring biopsy",
                "30-year-old female with chronic rash unresponsive to treatment",
                "45-year-old male with non-healing ulcer on lower extremity"
            ],
            "General Medicine": [
                "60-year-old male with chest pain and abnormal EKG findings",
                "45-year-old female with acute abdominal pain and fever",
                "70-year-old male with syncope and hypotension"
            ]
        }
        
        if specialty and specialty in specialties:
            scenarios = specialties[specialty]
        else:
            # Combine all scenarios
            scenarios = []
            for spec_scenarios in specialties.values():
                scenarios.extend(spec_scenarios)
        
        return random.choice(scenarios)
    
    async def generate_case_from_scenario(
        self,
        scenario: str,
        specialty: Optional[str] = None,
        difficulty: Optional[str] = None,
        user_id: str = "system"
    ) -> Case:
        """
        Generate a complete case from a scenario description.
        
        Args:
            scenario: Brief scenario description (e.g., "45-year-old male with infected knee wound")
            specialty: Medical specialty (optional, will be inferred if not provided)
            difficulty: Difficulty level (optional, defaults to Intermediate)
            user_id: User ID for created_by field
        
        Returns:
            Generated Case instance
        """
        logger.info(f"Generating case from scenario: {scenario}")
        
        # Infer specialty if not provided
        if not specialty:
            specialty = await self._infer_specialty(scenario)
        
        # Set default difficulty
        if not difficulty:
            difficulty = DifficultyLevel.INTERMEDIATE.value
        
        # Generate case using LLM
        case_data = await self._generate_case_with_llm(scenario, specialty, difficulty)
        
        # Create Case instance
        case = self._create_case_from_data(case_data, user_id, specialty, difficulty)
        
        logger.info(f"Generated case: {case.title}")
        
        return case
    
    async def _infer_specialty(self, scenario: str) -> str:
        """
        Infer medical specialty from scenario.
        
        Args:
            scenario: Scenario description
        
        Returns:
            Specialty name
        """
        prompt = f"""
        Based on this medical scenario, determine the most appropriate medical specialty.
        
        Scenario: {scenario}
        
        Available specialties: Surgery, Emergency Medicine, Plastic Surgery, Dermatology, Orthopedics, General Medicine
        
        Respond with just the specialty name (e.g., "Surgery").
        """
        
        try:
            response = await self.llm_service.generate_examiner_response(
                prompt=prompt,
                context={"scenario": scenario}
            )
            
            # Extract specialty from response
            specialty = response.strip().split('\n')[0].strip()
            
            # Validate specialty
            valid_specialties = [s.value for s in Specialty]
            if specialty in valid_specialties:
                return specialty
            
            # Default to Surgery if can't determine
            return Specialty.SURGERY.value
            
        except Exception as e:
            logger.error(f"Error inferring specialty: {e}", exc_info=True)
            return Specialty.SURGERY.value
    
    async def _generate_case_with_llm(
        self,
        scenario: str,
        specialty: str,
        difficulty: str
    ) -> Dict[str, Any]:
        """
        Generate complete case data using LLM.
        
        Args:
            scenario: Scenario description
            specialty: Medical specialty
            difficulty: Difficulty level
        
        Returns:
            Dictionary with complete case data
        """
        prompt = f"""
        Generate a complete oral boards medical case based on this scenario.
        
        Scenario: {scenario}
        Specialty: {specialty}
        Difficulty: {difficulty}
        
        Generate a complete case following this JSON structure:
        {{
            "title": "Case Title",
            "vignette_one_liner": "Brief one-line description",
            "tags": ["tag1", "tag2", "tag3"],
            "background": {{
                "age": 45,
                "sex": "M",
                "comorbid": ["condition1", "condition2"],
                "allergies": ["allergy1"],
                "meds": ["medication1"],
                "tetanus_status": "up_to_date"
            }},
            "phases": [
                {{
                    "name": "Case Intro",
                    "examiner_prompts": ["prompt1", "prompt2"],
                    "allowed_disclosures": [],
                    "disclosures": {{}},
                    "phase_rules": {{
                        "transition_on": ["candidate_requests_workup", "time"],
                        "time_limit_s": 120
                    }}
                }},
                {{
                    "name": "Workup",
                    "examiner_prompts": ["What workup would you order?"],
                    "allowed_disclosures": ["HPI", "PE", "Labs", "Imaging"],
                    "disclosures": {{
                        "HPI": "Detailed history of present illness",
                        "PE": "Physical examination findings with vital signs",
                        "Labs": [
                            {{"name": "WBC", "value": "14.2 K/uL"}},
                            {{"name": "Hemoglobin", "value": "12.5 g/dL"}}
                        ],
                        "Imaging": [
                            {{"modality": "XR", "finding": "X-ray findings"}},
                            {{"modality": "CT", "finding": "CT findings"}}
                        ]
                    }},
                    "phase_rules": {{
                        "transition_on": ["candidate_requests_op_plan", "time"],
                        "time_limit_s": 600
                    }}
                }},
                {{
                    "name": "Op Plan",
                    "examiner_prompts": ["What's your operative plan?"],
                    "allowed_disclosures": [],
                    "disclosures": {{}},
                    "phase_rules": {{
                        "transition_on": ["candidate_requests_intraop", "time"],
                        "time_limit_s": 300
                    }}
                }},
                {{
                    "name": "Intraop",
                    "examiner_prompts": ["Walk me through the procedure"],
                    "allowed_disclosures": ["OR_Findings"],
                    "disclosures": {{
                        "OR_Findings": "Intraoperative findings"
                    }},
                    "phase_rules": {{
                        "transition_on": ["candidate_requests_complication", "candidate_requests_postop", "time"],
                        "time_limit_s": 600
                    }}
                }},
                {{
                    "name": "Complication",
                    "examiner_prompts": ["A complication arises. How do you manage it?"],
                    "allowed_disclosures": [],
                    "disclosures": {{}},
                    "phase_rules": {{
                        "transition_on": ["candidate_requests_postop", "time"],
                        "time_limit_s": 300
                    }}
                }},
                {{
                    "name": "Post-op",
                    "examiner_prompts": ["What's your post-operative plan?"],
                    "allowed_disclosures": [],
                    "disclosures": {{}},
                    "phase_rules": {{
                        "transition_on": ["candidate_requests_debrief", "time"],
                        "time_limit_s": 300
                    }}
                }},
                {{
                    "name": "Debrief",
                    "examiner_prompts": ["Any final thoughts?"],
                    "allowed_disclosures": [],
                    "disclosures": {{}},
                    "phase_rules": {{
                        "transition_on": ["candidate_completes", "time"],
                        "time_limit_s": 180
                    }}
                }}
            ],
            "rubric": {{
                "weights": {{
                    "diagnosis": 15,
                    "workup": 20,
                    "op_plan": 25,
                    "technique": 15,
                    "complication": 15,
                    "postop": 10
                }}
            }},
            "golden_responses": {{
                "pearls": [
                    "Key learning point 1",
                    "Key learning point 2"
                ],
                "pitfalls": [
                    "Common mistake 1",
                    "Common mistake 2"
                ]
            }}
        }}
        
        Make sure:
        - All 7 phases are included
        - Disclosures are realistic and medically accurate
        - Lab values are appropriate for the case
        - Imaging findings are relevant
        - Rubric weights sum to 100
        - Golden responses are educational
        
        CRITICAL FORMATTING REQUIREMENTS:
        - tetanus_status MUST be lowercase: "up_to_date", "unknown", "due", or "n/a" (NOT "Unknown" or "Up to date")
        - sex MUST be uppercase: "M" or "F" (NOT "m" or "f" or "male" or "female")
        
        Return ONLY valid JSON, no markdown, no code blocks.
        """
        
        try:
            response = await self.llm_service.generate_examiner_response(
                prompt=prompt,
                context={"scenario": scenario, "specialty": specialty, "difficulty": difficulty}
            )
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                case_data = json.loads(json_match.group())
                return case_data
            
            # Try to parse entire response as JSON
            try:
                case_data = json.loads(response)
                return case_data
            except:
                pass
            
            # Fallback: create minimal case
            logger.warning("Failed to parse LLM response as JSON, creating minimal case")
            return self._create_minimal_case_data(scenario, specialty, difficulty)
            
        except Exception as e:
            logger.error(f"Error generating case with LLM: {e}", exc_info=True)
            # Fallback to minimal case
            return self._create_minimal_case_data(scenario, specialty, difficulty)
    
    def _create_minimal_case_data(
        self,
        scenario: str,
        specialty: str,
        difficulty: str
    ) -> Dict[str, Any]:
        """Create minimal case data as fallback"""
        return {
            "title": scenario[:50],  # Use scenario as title
            "vignette_one_liner": scenario,
            "tags": [specialty.lower(), difficulty.lower()],
            "background": {
                "age": 45,
                "sex": "M",
                "comorbid": [],
                "allergies": [],
                "meds": [],
                "tetanus_status": "unknown"
            },
            "phases": [
                {
                    "name": "Case Intro",
                    "examiner_prompts": [f"Here's your case: {scenario}. How would you proceed?"],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {"transition_on": ["candidate_requests_workup"], "time_limit_s": 120}
                },
                {
                    "name": "Workup",
                    "examiner_prompts": ["What workup would you order?"],
                    "allowed_disclosures": ["HPI", "PE", "Labs", "Imaging"],
                    "disclosures": {
                        "HPI": f"Patient presents with {scenario}.",
                        "PE": "Physical examination findings pending.",
                        "Labs": [{"name": "WBC", "value": "Normal"}],
                        "Imaging": [{"modality": "XR", "finding": "Pending"}]
                    },
                    "phase_rules": {"transition_on": ["candidate_requests_op_plan"], "time_limit_s": 600}
                },
                {
                    "name": "Op Plan",
                    "examiner_prompts": ["What's your operative plan?"],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {"transition_on": ["candidate_requests_intraop"], "time_limit_s": 300}
                },
                {
                    "name": "Intraop",
                    "examiner_prompts": ["Walk me through the procedure"],
                    "allowed_disclosures": ["OR_Findings"],
                    "disclosures": {"OR_Findings": "Intraoperative findings."},
                    "phase_rules": {"transition_on": ["candidate_requests_postop"], "time_limit_s": 600}
                },
                {
                    "name": "Complication",
                    "examiner_prompts": ["A complication arises. How do you manage it?"],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {"transition_on": ["candidate_requests_postop"], "time_limit_s": 300}
                },
                {
                    "name": "Post-op",
                    "examiner_prompts": ["What's your post-operative plan?"],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {"transition_on": ["candidate_requests_debrief"], "time_limit_s": 300}
                },
                {
                    "name": "Debrief",
                    "examiner_prompts": ["Any final thoughts?"],
                    "allowed_disclosures": [],
                    "disclosures": {},
                    "phase_rules": {"transition_on": ["candidate_completes"], "time_limit_s": 180}
                }
            ],
            "rubric": {
                "weights": {
                    "diagnosis": 15,
                    "workup": 20,
                    "op_plan": 25,
                    "technique": 15,
                    "complication": 15,
                    "postop": 10
                }
            },
            "golden_responses": {
                "pearls": ["Key learning point for this case"],
                "pitfalls": ["Common mistake to avoid"]
            }
        }
    
    def _create_case_from_data(
        self,
        case_data: Dict[str, Any],
        user_id: str,
        specialty: str,
        difficulty: str
    ) -> Case:
        """
        Create Case instance from generated data.
        
        Args:
            case_data: Generated case data dictionary
            user_id: User ID for created_by
            specialty: Medical specialty
            difficulty: Difficulty level
        
        Returns:
            Case instance
        """
        # Parse background with normalization
        background_data = case_data.get("background", {})
        
        # Normalize tetanus_status to lowercase (LLM might generate "Unknown" instead of "unknown")
        tetanus_status = background_data.get("tetanus_status", "unknown")
        if isinstance(tetanus_status, str):
            tetanus_status = tetanus_status.lower().strip()
            # Map common variations to valid values
            tetanus_status_map = {
                "unknown": "unknown",
                "up to date": "up_to_date",
                "up-to-date": "up_to_date",
                "uptodate": "up_to_date",
                "due": "due",
                "n/a": "n/a",
                "na": "n/a",
                "not applicable": "n/a"
            }
            tetanus_status = tetanus_status_map.get(tetanus_status, tetanus_status)
            # Ensure it's a valid value, default to "unknown" if not
            valid_statuses = ["up_to_date", "unknown", "due", "n/a"]
            if tetanus_status not in valid_statuses:
                logger.warning(f"Invalid tetanus_status '{tetanus_status}', defaulting to 'unknown'")
                tetanus_status = "unknown"
        
        # Normalize sex to uppercase (should be "M" or "F")
        sex = background_data.get("sex", "M")
        if isinstance(sex, str):
            sex = sex.upper().strip()
            if sex not in ["M", "F"]:
                logger.warning(f"Invalid sex '{sex}', defaulting to 'M'")
                sex = "M"
        
        background = CaseBackground(
            age=background_data.get("age", 45),
            sex=sex,
            comorbid=background_data.get("comorbid", []),
            allergies=background_data.get("allergies", []),
            meds=background_data.get("meds", []),
            tetanus_status=tetanus_status
        )
        
        # Parse rubric
        rubric_data = case_data.get("rubric", {}).get("weights", {})
        rubric = Rubric(weights=rubric_data)
        
        # Parse golden responses
        golden_data = case_data.get("golden_responses", {})
        golden_responses = GoldenResponses(
            pearls=golden_data.get("pearls", []),
            pitfalls=golden_data.get("pitfalls", [])
        )
        
        # Create case
        case = Case(
            title=case_data.get("title", "Generated Case"),
            vignette_one_liner=case_data.get("vignette_one_liner", ""),
            tags=case_data.get("tags", []),
            specialty=Specialty(specialty),
            difficulty=DifficultyLevel(difficulty),
            background=background,
            phases=case_data.get("phases", []),
            complication_branches=[],
            rubric=rubric,
            golden_responses=golden_responses,
            created_by=user_id,
            is_published=True  # Auto-publish generated cases
        )
        
        return case

