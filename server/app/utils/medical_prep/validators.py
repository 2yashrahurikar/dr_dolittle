"""
Medical Prep Validators
"""
from typing import List, Tuple
from app.models.medical_prep.medical_test import MedicalTest
from app.models.medical_prep.medical_scenario import MedicalScenario


def validate_test(test: MedicalTest) -> Tuple[bool, List[str]]:
    """
    Validate test completeness
    
    Args:
        test: Test to validate
        
    Returns:
        Tuple of (is_valid, list of errors)
    """
    errors: List[str] = []
    
    # Required fields
    if not test.title or not test.title.strip():
        errors.append("Title is required")
    
    if test.time_limit <= 0:
        errors.append("Time limit must be greater than 0")
    
    if test.passing_score < 0 or test.passing_score > 100:
        errors.append("Passing score must be between 0 and 100")
    
    if test.max_attempts <= 0:
        errors.append("Max attempts must be greater than 0")
    
    # Validate scenarios exist (if provided)
    if test.scenarios:
        # TODO: Validate that scenario IDs exist in database
        # This can be done in the service layer
        pass
    
    # Validate prerequisites exist (if provided)
    if test.prerequisites:
        # TODO: Validate that prerequisite test IDs exist in database
        # This can be done in the service layer
        pass
    
    return len(errors) == 0, errors


def validate_scenario(scenario: MedicalScenario) -> Tuple[bool, List[str]]:
    """
    Validate scenario completeness
    
    Args:
        scenario: Scenario to validate
        
    Returns:
        Tuple of (is_valid, list of errors)
    """
    errors: List[str] = []
    
    # Required fields
    if not scenario.title or not scenario.title.strip():
        errors.append("Title is required")
    
    if not scenario.question or not scenario.question.strip():
        errors.append("Question is required")
    
    # Patient info validation
    if not scenario.patient_info:
        errors.append("Patient information is required")
    elif not scenario.patient_info.get("chief_complaint"):
        errors.append("Chief complaint is required")
    
    # Expected answer validation
    if not scenario.expected_answer:
        errors.append("Expected answer is required")
    elif not scenario.expected_answer.get("primary_diagnosis"):
        errors.append("Primary diagnosis is required in expected answer")
    
    # Clinical data validation
    if not scenario.clinical_data:
        errors.append("Clinical data is required")
    
    # Time limit validation
    if scenario.time_limit <= 0:
        errors.append("Time limit must be greater than 0")
    
    # Difficulty score validation
    if scenario.difficulty_score < 1.0 or scenario.difficulty_score > 10.0:
        errors.append("Difficulty score must be between 1.0 and 10.0")
    
    return len(errors) == 0, errors


def validate_grading_criteria(criteria: dict) -> Tuple[bool, List[str]]:
    """
    Validate grading criteria weights
    
    Args:
        criteria: Grading criteria dictionary
        
    Returns:
        Tuple of (is_valid, list of errors)
    """
    errors: List[str] = []
    
    weights = {
        "diagnostic_accuracy_weight": criteria.get("diagnostic_accuracy_weight", 0),
        "treatment_appropriateness_weight": criteria.get("treatment_appropriateness_weight", 0),
        "clinical_reasoning_weight": criteria.get("clinical_reasoning_weight", 0),
        "completeness_weight": criteria.get("completeness_weight", 0),
        "safety_weight": criteria.get("safety_weight", 0),
    }
    
    # Check weights are between 0 and 1
    for key, value in weights.items():
        if value < 0 or value > 1:
            errors.append(f"{key} must be between 0 and 1")
    
    # Check weights sum to approximately 1.0 (allow small floating point errors)
    total_weight = sum(weights.values())
    if abs(total_weight - 1.0) > 0.01:
        errors.append(f"Grading criteria weights must sum to 1.0 (currently {total_weight:.2f})")
    
    return len(errors) == 0, errors

