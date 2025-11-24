"""
Scenario Service: CRUD operations for medical scenarios
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId
from fastapi import HTTPException, status
from app.core.database import get_database
from app.models.medical_prep.medical_scenario import MedicalScenario
from app.schemas.medical_prep.scenario_schemas import ScenarioCreate, ScenarioUpdate
from app.models.user import User


class ScenarioService:
    """Service for medical scenario operations"""
    
    @staticmethod
    async def create_scenario(scenario_data: ScenarioCreate, user: User) -> MedicalScenario:
        """
        Create a new medical scenario
        
        Args:
            scenario_data: Scenario creation data
            user: Current user creating the scenario
            
        Returns:
            Created MedicalScenario instance
            
        Raises:
            HTTPException: If scenario creation fails
        """
        db = get_database()
        
        # Check if user has permission (educator or admin)
        if user.role.value not in ["educator", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only educators and admins can create scenarios"
            )
        
        # Validate test_id if provided
        if scenario_data.test_id:
            test = await db.medical_tests.find_one({"_id": ObjectId(scenario_data.test_id)})
            if not test:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Test not found"
                )
        
        # Create scenario object
        scenario = MedicalScenario(
            test_id=scenario_data.test_id,
            title=scenario_data.title,
            description=scenario_data.description,
            patient_info=scenario_data.patient_info.dict() if scenario_data.patient_info else {},
            clinical_data=scenario_data.clinical_data.dict() if scenario_data.clinical_data else {},
            question=scenario_data.question,
            expected_answer=scenario_data.expected_answer.dict() if scenario_data.expected_answer else {},
            grading_criteria=scenario_data.grading_criteria.dict() if scenario_data.grading_criteria else {},
            time_limit=scenario_data.time_limit,
            difficulty_score=scenario_data.difficulty_score,
            created_by=str(user.id),
        )
        
        # Save to database
        scenario_dict = scenario.to_dict()
        result = await db.medical_scenarios.insert_one(scenario_dict)
        
        # Set scenario ID
        scenario.id = str(result.inserted_id)
        
        # If scenario is part of a test, add it to test's scenarios list
        # Note: We'll handle this in the API route to avoid circular imports
        # The API route will call TestService.add_scenario_to_test after creating the scenario
        
        # Create indexes if they don't exist
        await db.medical_scenarios.create_indexes(MedicalScenario.get_indexes())
        
        return scenario
    
    @staticmethod
    async def get_scenario(scenario_id: str, user: Optional[User] = None) -> Optional[MedicalScenario]:
        """
        Get scenario by ID
        
        Args:
            scenario_id: Scenario ID
            user: Optional user for permission checks
            
        Returns:
            MedicalScenario instance or None if not found
        """
        db = get_database()
        
        try:
            scenario_doc = await db.medical_scenarios.find_one({"_id": ObjectId(scenario_id)})
            if not scenario_doc:
                return None
            
            # If scenario is part of a test, check test permissions
            if scenario_doc.get("test_id"):
                test_service = __import__("app.services.medical_prep.test_service", fromlist=["TestService"]).TestService
                test = await test_service.get_test(scenario_doc["test_id"], user)
                if not test:
                    return None
            
            return MedicalScenario.from_dict(scenario_doc)
        except Exception:
            return None
    
    @staticmethod
    async def list_scenarios(
        user: Optional[User] = None,
        test_id: Optional[str] = None,
        created_by: Optional[str] = None,
        difficulty_score_min: Optional[float] = None,
        difficulty_score_max: Optional[float] = None,
        search: Optional[str] = None,
        limit: int = 20,
        skip: int = 0,
    ) -> tuple[List[MedicalScenario], int]:
        """
        List scenarios with filters
        
        Args:
            user: Optional user for permission checks
            test_id: Filter by test ID
            created_by: Filter by creator
            difficulty_score_min: Minimum difficulty score
            difficulty_score_max: Maximum difficulty score
            search: Search in title and description
            limit: Maximum number of results
            skip: Number of results to skip
            
        Returns:
            Tuple of (list of scenarios, total count)
        """
        db = get_database()
        
        # Build query
        query: Dict[str, Any] = {}
        
        # Test ID filter
        if test_id:
            query["test_id"] = test_id
        
        # Created by filter
        if created_by:
            query["created_by"] = created_by
        
        # Difficulty score filter
        if difficulty_score_min is not None or difficulty_score_max is not None:
            difficulty_query: Dict[str, Any] = {}
            if difficulty_score_min is not None:
                difficulty_query["$gte"] = difficulty_score_min
            if difficulty_score_max is not None:
                difficulty_query["$lte"] = difficulty_score_max
            query["difficulty_score"] = difficulty_query
        
        # Search filter
        if search:
            query["$or"] = [
                {"title": {"$regex": search, "$options": "i"}},
                {"description": {"$regex": search, "$options": "i"}},
                {"question": {"$regex": search, "$options": "i"}},
            ]
        
        # Get total count
        total = await db.medical_scenarios.count_documents(query)
        
        # Get scenarios
        cursor = db.medical_scenarios.find(query).sort("created_at", -1).skip(skip).limit(limit)
        scenario_docs = await cursor.to_list(length=limit)
        
        scenarios = [MedicalScenario.from_dict(doc) for doc in scenario_docs]
        
        return scenarios, total
    
    @staticmethod
    async def update_scenario(
        scenario_id: str,
        scenario_data: ScenarioUpdate,
        user: User
    ) -> Optional[MedicalScenario]:
        """
        Update scenario
        
        Args:
            scenario_id: Scenario ID
            scenario_data: Scenario update data
            user: Current user
            
        Returns:
            Updated MedicalScenario instance
            
        Raises:
            HTTPException: If scenario not found or permission denied
        """
        db = get_database()
        
        # Get existing scenario
        scenario = await ScenarioService.get_scenario(scenario_id, user)
        if not scenario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Scenario not found"
            )
        
        # Check ownership or admin
        if scenario.created_by != str(user.id) and user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only update your own scenarios"
            )
        
        # Update fields
        update_data: Dict[str, Any] = {"updated_at": datetime.utcnow()}
        
        if scenario_data.title is not None:
            update_data["title"] = scenario_data.title
        if scenario_data.description is not None:
            update_data["description"] = scenario_data.description
        if scenario_data.patient_info is not None:
            update_data["patient_info"] = scenario_data.patient_info.dict()
        if scenario_data.clinical_data is not None:
            update_data["clinical_data"] = scenario_data.clinical_data.dict()
        if scenario_data.question is not None:
            update_data["question"] = scenario_data.question
        if scenario_data.expected_answer is not None:
            update_data["expected_answer"] = scenario_data.expected_answer.dict()
        if scenario_data.grading_criteria is not None:
            update_data["grading_criteria"] = scenario_data.grading_criteria.dict()
        if scenario_data.time_limit is not None:
            update_data["time_limit"] = scenario_data.time_limit
        if scenario_data.difficulty_score is not None:
            update_data["difficulty_score"] = scenario_data.difficulty_score
        
        # Update in database
        result = await db.medical_scenarios.update_one(
            {"_id": ObjectId(scenario_id)},
            {"$set": update_data}
        )
        
        if result.modified_count == 0:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update scenario"
            )
        
        # Return updated scenario
        return await ScenarioService.get_scenario(scenario_id, user)
    
    @staticmethod
    async def delete_scenario(scenario_id: str, user: User) -> bool:
        """
        Delete scenario
        
        Args:
            scenario_id: Scenario ID
            user: Current user
            
        Returns:
            True if deleted, False otherwise
            
        Raises:
            HTTPException: If scenario not found or permission denied
        """
        db = get_database()
        
        # Get existing scenario
        scenario = await ScenarioService.get_scenario(scenario_id, user)
        if not scenario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Scenario not found"
            )
        
        # Check ownership or admin
        if scenario.created_by != str(user.id) and user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only delete your own scenarios"
            )
        
        # If scenario is part of a test, remove it from test
        # Note: We'll handle this in the API route to avoid circular imports
        # The API route should call TestService.remove_scenario_from_test before deleting
        
        # Delete scenario
        result = await db.medical_scenarios.delete_one({"_id": ObjectId(scenario_id)})
        
        return result.deleted_count > 0
    
    @staticmethod
    async def validate_scenario(scenario: MedicalScenario) -> tuple[bool, List[str]]:
        """
        Validate scenario completeness
        
        Args:
            scenario: Scenario to validate
            
        Returns:
            Tuple of (is_valid, list of errors)
        """
        errors: List[str] = []
        
        # Required fields
        if not scenario.title:
            errors.append("Title is required")
        if not scenario.question:
            errors.append("Question is required")
        if not scenario.expected_answer or not scenario.expected_answer.get("primary_diagnosis"):
            errors.append("Expected answer with primary diagnosis is required")
        
        # Patient info validation
        if not scenario.patient_info:
            errors.append("Patient information is required")
        elif not scenario.patient_info.get("chief_complaint"):
            errors.append("Chief complaint is required")
        
        # Clinical data validation
        if not scenario.clinical_data:
            errors.append("Clinical data is required")
        
        return len(errors) == 0, errors

