"""
Test Service: CRUD operations for medical tests
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId
from fastapi import HTTPException, status
from app.core.database import get_database
from app.models.medical_prep.medical_test import MedicalTest, TestCategory, DifficultyLevel
from app.schemas.medical_prep.test_schemas import TestCreate, TestUpdate, TestProgress
from app.models.user import User


class TestService:
    """Service for medical test operations"""
    
    @staticmethod
    async def create_test(test_data: TestCreate, user: User) -> MedicalTest:
        """
        Create a new medical test
        
        Args:
            test_data: Test creation data
            user: Current user creating the test
            
        Returns:
            Created MedicalTest instance
            
        Raises:
            HTTPException: If test creation fails
        """
        db = get_database()
        
        # Check if user has permission (educator or admin)
        if user.role.value not in ["educator", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only educators and admins can create tests"
            )
        
        # Create test object
        test = MedicalTest(
            title=test_data.title,
            description=test_data.description,
            category=test_data.category,
            difficulty=test_data.difficulty,
            time_limit=test_data.time_limit,
            passing_score=test_data.passing_score,
            max_attempts=test_data.max_attempts,
            scenarios=test_data.scenarios or [],
            prerequisites=test_data.prerequisites or [],
            tags=test_data.tags or [],
            created_by=str(user.id),
            is_active=True,
            is_published=False,  # New tests start as unpublished
        )
        
        # Save to database
        test_dict = test.to_dict()
        result = await db.medical_tests.insert_one(test_dict)
        
        # Set test ID
        test.id = str(result.inserted_id)
        
        # Create indexes if they don't exist
        await db.medical_tests.create_indexes(MedicalTest.get_indexes())
        
        return test
    
    @staticmethod
    async def get_test(test_id: str, user: Optional[User] = None) -> Optional[MedicalTest]:
        """
        Get test by ID
        
        Args:
            test_id: Test ID
            user: Optional user for permission checks
            
        Returns:
            MedicalTest instance or None if not found
        """
        db = get_database()
        
        try:
            test_doc = await db.medical_tests.find_one({"_id": ObjectId(test_id)})
            if not test_doc:
                return None
            
            # Check if test is active
            if not test_doc.get("is_active", True):
                return None
            
            # Check if test is published (or user is owner/admin)
            is_published = test_doc.get("is_published", False)
            created_by = test_doc.get("created_by")
            
            # If not published, only owner or admin can access
            if not is_published:
                if not user:
                    return None
                if created_by != str(user.id) and user.role.value != "admin":
                    return None
            
            return MedicalTest.from_dict(test_doc)
        except Exception:
            return None
    
    @staticmethod
    async def list_tests(
        user: Optional[User] = None,
        category: Optional[TestCategory] = None,
        difficulty: Optional[DifficultyLevel] = None,
        tags: Optional[List[str]] = None,
        is_published: Optional[bool] = True,
        search: Optional[str] = None,
        limit: int = 20,
        skip: int = 0,
    ) -> tuple[List[MedicalTest], int]:
        """
        List tests with filters
        
        Args:
            user: Optional user for permission checks
            category: Filter by category
            difficulty: Filter by difficulty
            tags: Filter by tags
            is_published: Filter by published status
            search: Search in title and description
            limit: Maximum number of results
            skip: Number of results to skip
            
        Returns:
            Tuple of (list of tests, total count)
        """
        db = get_database()
        
        # Build query
        query: Dict[str, Any] = {"is_active": True}
        
        # Published filter
        if is_published is not None:
            query["is_published"] = is_published
        elif user and user.role.value not in ["educator", "admin"]:
            # Regular users only see published tests
            query["is_published"] = True
        
        # Category filter
        if category:
            query["category"] = category.value
        
        # Difficulty filter
        if difficulty:
            query["difficulty"] = difficulty.value
        
        # Tags filter
        if tags:
            query["tags"] = {"$in": tags}
        
        # Search filter
        if search:
            query["$or"] = [
                {"title": {"$regex": search, "$options": "i"}},
                {"description": {"$regex": search, "$options": "i"}},
            ]
        
        # Get total count
        total = await db.medical_tests.count_documents(query)
        
        # Get tests
        cursor = db.medical_tests.find(query).sort("created_at", -1).skip(skip).limit(limit)
        test_docs = await cursor.to_list(length=limit)
        
        tests = [MedicalTest.from_dict(doc) for doc in test_docs]
        
        return tests, total
    
    @staticmethod
    async def update_test(
        test_id: str,
        test_data: TestUpdate,
        user: User
    ) -> Optional[MedicalTest]:
        """
        Update test
        
        Args:
            test_id: Test ID
            test_data: Test update data
            user: Current user
            
        Returns:
            Updated MedicalTest instance
            
        Raises:
            HTTPException: If test not found or permission denied
        """
        db = get_database()
        
        # Get existing test
        test = await TestService.get_test(test_id, user)
        if not test:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Test not found"
            )
        
        # Check ownership or admin
        if test.created_by != str(user.id) and user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only update your own tests"
            )
        
        # Update fields
        update_data: Dict[str, Any] = {"updated_at": datetime.utcnow()}
        
        if test_data.title is not None:
            update_data["title"] = test_data.title
        if test_data.description is not None:
            update_data["description"] = test_data.description
        if test_data.category is not None:
            update_data["category"] = test_data.category.value
        if test_data.difficulty is not None:
            update_data["difficulty"] = test_data.difficulty.value
        if test_data.time_limit is not None:
            update_data["time_limit"] = test_data.time_limit
        if test_data.passing_score is not None:
            update_data["passing_score"] = test_data.passing_score
        if test_data.max_attempts is not None:
            update_data["max_attempts"] = test_data.max_attempts
        if test_data.prerequisites is not None:
            update_data["prerequisites"] = test_data.prerequisites
        if test_data.tags is not None:
            update_data["tags"] = test_data.tags
        if test_data.is_active is not None:
            update_data["is_active"] = test_data.is_active
        if test_data.is_published is not None:
            update_data["is_published"] = test_data.is_published
        
        # Update in database
        result = await db.medical_tests.update_one(
            {"_id": ObjectId(test_id)},
            {"$set": update_data}
        )
        
        if result.modified_count == 0:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update test"
            )
        
        # Return updated test
        return await TestService.get_test(test_id, user)
    
    @staticmethod
    async def delete_test(test_id: str, user: User) -> bool:
        """
        Delete test
        
        Args:
            test_id: Test ID
            user: Current user
            
        Returns:
            True if deleted, False otherwise
            
        Raises:
            HTTPException: If test not found or permission denied
        """
        db = get_database()
        
        # Get existing test
        test = await TestService.get_test(test_id, user)
        if not test:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Test not found"
            )
        
        # Check ownership or admin
        # Educators can only delete unpublished tests, admins can delete any
        if user.role.value != "admin":
            if test.created_by != str(user.id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You can only delete your own tests"
                )
            if test.is_published:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Cannot delete published tests. Unpublish first."
                )
        
        # Delete test
        result = await db.medical_tests.delete_one({"_id": ObjectId(test_id)})
        
        return result.deleted_count > 0
    
    @staticmethod
    async def publish_test(test_id: str, user: User) -> MedicalTest:
        """
        Publish test
        
        Args:
            test_id: Test ID
            user: Current user
            
        Returns:
            Updated MedicalTest instance
            
        Raises:
            HTTPException: If test not found or permission denied
        """
        test = await TestService.get_test(test_id, user)
        if not test:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Test not found"
            )
        
        # Check ownership or admin
        if test.created_by != str(user.id) and user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only publish your own tests"
            )
        
        # Update test
        update_data = TestUpdate(is_published=True)
        return await TestService.update_test(test_id, update_data, user)
    
    @staticmethod
    async def add_scenario_to_test(test_id: str, scenario_id: str, user: User) -> MedicalTest:
        """
        Add scenario to test
        
        Args:
            test_id: Test ID
            scenario_id: Scenario ID
            user: Current user
            
        Returns:
            Updated MedicalTest instance
        """
        test = await TestService.get_test(test_id, user)
        if not test:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Test not found"
            )
        
        # Check ownership or admin
        if test.created_by != str(user.id) and user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only modify your own tests"
            )
        
        # Verify scenario exists
        db = get_database()
        scenario = await db.medical_scenarios.find_one({"_id": ObjectId(scenario_id)})
        if not scenario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Scenario not found"
            )
        
        # Add scenario if not already present
        if scenario_id not in test.scenarios:
            test.scenarios.append(scenario_id)
            
            db = get_database()
            await db.medical_tests.update_one(
                {"_id": ObjectId(test_id)},
                {"$set": {"scenarios": test.scenarios, "updated_at": datetime.utcnow()}}
            )
        
        return await TestService.get_test(test_id, user)
    
    @staticmethod
    async def remove_scenario_from_test(test_id: str, scenario_id: str, user: User) -> MedicalTest:
        """
        Remove scenario from test
        
        Args:
            test_id: Test ID
            scenario_id: Scenario ID
            user: Current user
            
        Returns:
            Updated MedicalTest instance
        """
        test = await TestService.get_test(test_id, user)
        if not test:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Test not found"
            )
        
        # Check ownership or admin
        if test.created_by != str(user.id) and user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only modify your own tests"
            )
        
        # Remove scenario
        if scenario_id in test.scenarios:
            test.scenarios.remove(scenario_id)
            
            db = get_database()
            await db.medical_tests.update_one(
                {"_id": ObjectId(test_id)},
                {"$set": {"scenarios": test.scenarios, "updated_at": datetime.utcnow()}}
            )
        
        return await TestService.get_test(test_id, user)
    
    @staticmethod
    async def get_user_progress(test_id: str, user_id: str) -> Optional[TestProgress]:
        """
        Get user's progress on a test
        
        Args:
            test_id: Test ID
            user_id: User ID
            
        Returns:
            TestProgress instance or None
        """
        db = get_database()
        
        # Get test
        test = await TestService.get_test(test_id)
        if not test:
            return None
        
        # Get user's responses for this test
        # TODO: Implement when user_responses collection is created
        # For now, return placeholder
        return TestProgress(
            test_id=test_id,
            attempts_used=0,
            best_score=None,
            last_attempted=None,
            is_completed=False,
        )

