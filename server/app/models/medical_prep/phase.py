"""
Phase Model for Oral Boards Simulation

A Phase represents one stage in the case progression. Each case has 7 phases:
1. Case Intro - Initial presentation
2. Workup - History, physical exam, labs, imaging
3. Op Plan - Operative plan discussion
4. Intraop - Intraoperative management
5. Complication - Optional complication scenario
6. Post-op - Post-operative care
7. Debrief - Final discussion

Each phase defines:
- Examiner prompts (initial prompts for this phase)
- Allowed disclosures (what information can be requested)
- Available information (HPI, PE, Labs, Imaging, etc.)
- Phase rules (how to transition to next phase)

Usage:
    phase = Phase(
        name="Workup",
        examiner_prompts=["What would you like to know about this patient?"],
        allowed_disclosures=["HPI", "PE", "Labs", "Imaging"],
        disclosures=PhaseDisclosures(...),
        phase_rules=PhaseRules(...)
    )
"""
from typing import Optional, List, Dict, Any
from enum import Enum


class PhaseName(str, Enum):
    """Phase names for oral boards simulation"""
    CASE_INTRO = "Case Intro"
    WORKUP = "Workup"
    OP_PLAN = "Op Plan"
    INTRAOP = "Intraop"
    COMPLICATION = "Complication"
    POST_OP = "Post-op"
    DEBRIEF = "Debrief"


class DisclosureType(str, Enum):
    """Types of information that can be disclosed"""
    HPI = "HPI"  # History of Present Illness
    ROS = "ROS"  # Review of Systems
    PE = "PE"  # Physical Examination
    LABS = "Labs"  # Laboratory results
    IMAGING = "Imaging"  # Imaging studies (X-ray, CT, MRI, etc.)
    CULTURES = "Cultures"  # Microbiology results
    PHOTOS = "Photos"  # Photo URLs or base64
    OR_FINDINGS = "OR_Findings"  # Intraoperative findings
    PATH = "Path"  # Pathology results


class LabResult:
    """
    Laboratory result.
    
    Attributes:
        test_name: Name of the test (e.g., "CBC", "Basic Metabolic Panel")
        value: Test value (e.g., "WBC: 12,000", "Glucose: 95")
        normal_range: Normal range (e.g., "WBC: 4,000-11,000")
        interpretation: Optional interpretation (e.g., "Elevated WBC suggests infection")
    """
    
    def __init__(
        self,
        test_name: str = "",
        value: str = "",
        normal_range: Optional[str] = None,
        interpretation: Optional[str] = None
    ):
        self.test_name = test_name
        self.value = value
        self.normal_range = normal_range
        self.interpretation = interpretation
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "test_name": self.test_name,
            "value": self.value,
            "normal_range": self.normal_range,
            "interpretation": self.interpretation
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LabResult":
        """Create from dictionary"""
        return cls(
            test_name=data.get("test_name", ""),
            value=data.get("value", ""),
            normal_range=data.get("normal_range"),
            interpretation=data.get("interpretation")
        )


class ImagingResult:
    """
    Imaging study result.
    
    Attributes:
        study_type: Type of imaging (e.g., "X-ray", "CT", "MRI", "Ultrasound")
        body_part: Body part imaged (e.g., "Knee", "Chest", "Abdomen")
        findings: Imaging findings (e.g., "Soft tissue swelling, no fracture")
        interpretation: Optional interpretation
    """
    
    def __init__(
        self,
        study_type: str = "",
        body_part: str = "",
        findings: str = "",
        interpretation: Optional[str] = None
    ):
        self.study_type = study_type
        self.body_part = body_part
        self.findings = findings
        self.interpretation = interpretation
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "study_type": self.study_type,
            "body_part": self.body_part,
            "findings": self.findings,
            "interpretation": self.interpretation
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ImagingResult":
        """Create from dictionary"""
        return cls(
            study_type=data.get("study_type", ""),
            body_part=data.get("body_part", ""),
            findings=data.get("findings", ""),
            interpretation=data.get("interpretation")
        )


class CultureResult:
    """
    Microbiology culture result.
    
    Attributes:
        specimen_type: Type of specimen (e.g., "Wound", "Blood", "Urine")
        organism: Organism identified (e.g., "Staphylococcus aureus")
        sensitivity: Antibiotic sensitivity (e.g., "Sensitive to vancomycin")
    """
    
    def __init__(
        self,
        specimen_type: str = "",
        organism: str = "",
        sensitivity: Optional[str] = None
    ):
        self.specimen_type = specimen_type
        self.organism = organism
        self.sensitivity = sensitivity
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "specimen_type": self.specimen_type,
            "organism": self.organism,
            "sensitivity": self.sensitivity
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CultureResult":
        """Create from dictionary"""
        return cls(
            specimen_type=data.get("specimen_type", ""),
            organism=data.get("organism", ""),
            sensitivity=data.get("sensitivity")
        )


class PhaseDisclosures:
    """
    Information available in a specific phase.
    
    This defines what information can be disclosed to the candidate when they
    request it. Information is only available if it's in the allowed_disclosures
    list for the phase.
    
    Attributes:
        HPI: History of Present Illness (text)
        ROS: Review of Systems (text)
        PE: Physical Examination findings (text)
        Labs: List of laboratory results (List[LabResult])
        Imaging: List of imaging studies (List[ImagingResult])
        Cultures: List of microbiology results (List[CultureResult])
        Photos: List of photo URLs or base64 strings
        OR_Findings: Intraoperative findings (text)
        Path: Pathology results (text)
    """
    
    def __init__(
        self,
        HPI: Optional[str] = None,
        ROS: Optional[str] = None,
        PE: Optional[str] = None,
        Labs: Optional[List[Dict[str, Any]]] = None,  # List of LabResult dicts
        Imaging: Optional[List[Dict[str, Any]]] = None,  # List of ImagingResult dicts
        Cultures: Optional[List[Dict[str, Any]]] = None,  # List of CultureResult dicts
        Photos: Optional[List[str]] = None,
        OR_Findings: Optional[str] = None,
        Path: Optional[str] = None
    ):
        self.HPI = HPI
        self.ROS = ROS
        self.PE = PE
        self.Labs = Labs or []  # List of lab result dictionaries
        self.Imaging = Imaging or []  # List of imaging result dictionaries
        self.Cultures = Cultures or []  # List of culture result dictionaries
        self.Photos = Photos or []
        self.OR_Findings = OR_Findings
        self.Path = Path
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "HPI": self.HPI,
            "ROS": self.ROS,
            "PE": self.PE,
            "Labs": self.Labs,  # List of dictionaries
            "Imaging": self.Imaging,  # List of dictionaries
            "Cultures": self.Cultures,  # List of dictionaries
            "Photos": self.Photos,
            "OR_Findings": self.OR_Findings,
            "Path": self.Path
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PhaseDisclosures":
        """Create from dictionary"""
        return cls(
            HPI=data.get("HPI"),
            ROS=data.get("ROS"),
            PE=data.get("PE"),
            Labs=data.get("Labs", []),
            Imaging=data.get("Imaging", []),
            Cultures=data.get("Cultures", []),
            Photos=data.get("Photos", []),
            OR_Findings=data.get("OR_Findings"),
            Path=data.get("Path")
        )


class PhaseRules:
    """
    Rules for phase progression and behavior.
    
    Defines how the phase transitions to the next phase and any time/turn limits.
    
    Attributes:
        transition_on: List of conditions that trigger phase transition
            - "candidate_requests_op_plan": Candidate explicitly requests operative plan
            - "time": Time limit reached
            - "examiner_determined": Examiner decides to transition
        time_limit_s: Time limit in seconds (0 = no limit)
        max_turns: Optional turn limit for this phase (None = no limit)
    """
    
    def __init__(
        self,
        transition_on: Optional[List[str]] = None,
        time_limit_s: int = 0,
        max_turns: Optional[int] = None
    ):
        self.transition_on = transition_on or ["examiner_determined"]
        self.time_limit_s = time_limit_s
        self.max_turns = max_turns
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "transition_on": self.transition_on,
            "time_limit_s": self.time_limit_s,
            "max_turns": self.max_turns
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PhaseRules":
        """Create from dictionary"""
        return cls(
            transition_on=data.get("transition_on", ["examiner_determined"]),
            time_limit_s=data.get("time_limit_s", 0),
            max_turns=data.get("max_turns")
        )


class Phase:
    """
    Phase model for oral boards simulation.
    
    A Phase represents one stage in the case progression. Each case has 7 phases
    (Complication is optional). Each phase defines what information is available
    and how to progress to the next phase.
    
    Attributes:
        name: Phase name (e.g., "Workup", "Op Plan", "Intraop")
        examiner_prompts: List of initial examiner prompts for this phase
        allowed_disclosures: List of disclosure types allowed in this phase
            (e.g., ["HPI", "PE", "Labs", "Imaging"])
        disclosures: Information available in this phase (PhaseDisclosures)
        phase_rules: Rules for phase progression (PhaseRules)
    """
    
    def __init__(
        self,
        name: str = "",
        examiner_prompts: Optional[List[str]] = None,
        allowed_disclosures: Optional[List[str]] = None,
        disclosures: Optional[PhaseDisclosures] = None,
        phase_rules: Optional[PhaseRules] = None
    ):
        self.name = name
        self.examiner_prompts = examiner_prompts or []
        self.allowed_disclosures = allowed_disclosures or []
        self.disclosures = disclosures or PhaseDisclosures()
        self.phase_rules = phase_rules or PhaseRules()
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert Phase instance to dictionary.
        
        Returns:
            Dictionary representation of phase
        """
        return {
            "name": self.name,
            "examiner_prompts": self.examiner_prompts,
            "allowed_disclosures": self.allowed_disclosures,
            "disclosures": self.disclosures.to_dict() if self.disclosures else PhaseDisclosures().to_dict(),
            "phase_rules": self.phase_rules.to_dict() if self.phase_rules else PhaseRules().to_dict()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Phase":
        """
        Create Phase instance from dictionary.
        
        Args:
            data: Dictionary representation of phase
            
        Returns:
            Phase instance
        """
        # Handle nested objects
        disclosures = None
        if "disclosures" in data and isinstance(data["disclosures"], dict):
            disclosures = PhaseDisclosures.from_dict(data["disclosures"])
        
        phase_rules = None
        if "phase_rules" in data and isinstance(data["phase_rules"], dict):
            phase_rules = PhaseRules.from_dict(data["phase_rules"])
        
        return cls(
            name=data.get("name", ""),
            examiner_prompts=data.get("examiner_prompts", []),
            allowed_disclosures=data.get("allowed_disclosures", []),
            disclosures=disclosures,
            phase_rules=phase_rules
        )

