"""
Case Service: CRUD operations for oral boards cases

This service handles all case-related operations including:
- Creating cases with phases, rubric, and golden responses
- Listing cases with filters (specialty, difficulty, tags, search)
- Getting case details
- Updating cases
- Deleting cases
- Publishing/unpublishing cases
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId
from fastapi import HTTPException, status
from app.core.database import get_database
from app.models.medical_prep.case import Case, Specialty, DifficultyLevel
from app.schemas.medical_prep.case_schemas import CaseCreate, CaseUpdate
from app.models.user import User


class CaseService:
    """Service for oral boards case operations"""
    
    @staticmethod
    async def create_case(case_data: CaseCreate, user: User) -> Case:
        """
        Create a new oral boards case.
        
        This method creates a complete case with all phases, rubric, and golden responses.
        Only educators and admins can create cases.
        
        Args:
            case_data: Case creation data (includes phases, rubric, golden_responses)
            user: Current user creating the case
            
        Returns:
            Created Case instance
            
        Raises:
            HTTPException: If case creation fails or user lacks permission
        """
        db = get_database()
        
        # Check if user has permission (educator or admin)
        if user.role.value not in ["educator", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only educators and admins can create cases"
            )
        
        # Validate phases (must have at least Case Intro, Workup, Op Plan, Intraop, Post-op, Debrief)
        required_phases = ["Case Intro", "Workup", "Op Plan", "Intraop", "Post-op", "Debrief"]
        phase_names = [phase.get("name", "") for phase in case_data.phases]
        
        for required_phase in required_phases:
            if required_phase not in phase_names:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Missing required phase: {required_phase}"
                )
        
        # Create case object
        from app.models.medical_prep.case import CaseBackground, Rubric, GoldenResponses
        
        case = Case(
            title=case_data.title,
            vignette_one_liner=case_data.vignette_one_liner,
            tags=case_data.tags or [],
            specialty=case_data.specialty,
            difficulty=case_data.difficulty,
            background=CaseBackground.from_dict(case_data.background.dict()),
            phases=case_data.phases,  # List of phase dictionaries
            complication_branches=case_data.complication_branches or [],
            rubric=Rubric.from_dict(case_data.rubric.dict()),
            golden_responses=GoldenResponses.from_dict(case_data.golden_responses.dict()),
            created_by=str(user.id),
            is_active=True,
            is_published=False,  # New cases start as unpublished
        )
        
        # Save to database
        case_dict = case.to_dict()
        result = await db.cases.insert_one(case_dict)
        
        # Set case ID
        case.id = str(result.inserted_id)
        
        # Create indexes if they don't exist
        await db.cases.create_indexes(Case.get_indexes())
        
        return case
    
    @staticmethod
    async def create_case_from_model(case: Case, user: User) -> Case:
        """
        Create a case from a Case model instance.
        
        This method is used when creating cases from generated Case objects
        (e.g., from LLM generation or case generator).
        
        Args:
            case: Case model instance
            user: Current user creating the case
        
        Returns:
            Created Case instance with ID set
        
        Raises:
            HTTPException: If case creation fails or user lacks permission
        """
        db = get_database()
        
        # Check if user has permission (educator or admin)
        if user.role.value not in ["educator", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only educators and admins can create cases"
            )
        
        # Set created_by if not set
        if not case.created_by:
            case.created_by = str(user.id)
        
        # Save to database
        case_dict = case.to_dict()
        result = await db.cases.insert_one(case_dict)
        
        # Set case ID
        case.id = str(result.inserted_id)
        
        # Create indexes if they don't exist
        await db.cases.create_indexes(Case.get_indexes())
        
        return case
    
    @staticmethod
    async def save_practice_case(case: Case, user: User) -> Case:
        """
        Save a practice/test case for a user (bypasses permission check).
        
        This method is used for saving practice cases generated by users for their own use.
        These cases are marked as unpublished and are only accessible by the user who generated them.
        
        Args:
            case: Case model instance
            user: Current user generating the practice case
            
        Returns:
            Saved Case instance with ID set
        """
        db = get_database()
        
        # Set created_by to the user
        case.created_by = str(user.id)
        
        # Ensure case is marked as unpublished practice case
        case.is_published = False
        if not case.metadata:
            case.metadata = {}
        case.metadata["is_practice_case"] = True
        
        # Save to database
        case_dict = case.to_dict()
        result = await db.cases.insert_one(case_dict)
        
        # Set case ID
        case.id = str(result.inserted_id)
        
        # Create indexes if they don't exist
        await db.cases.create_indexes(Case.get_indexes())
        
        return case
    
    @staticmethod
    async def get_case(case_id: str, user: Optional[User] = None) -> Optional[Case]:
        """
        Get case by ID.
        
        This method retrieves a case by its ID. If the case is not published,
        only the owner or admin can access it.
        
        Args:
            case_id: Case ID
            user: Optional user for permission checks
            
        Returns:
            Case instance or None if not found
        """
        db = get_database()
        
        try:
            case_doc = await db.cases.find_one({"_id": ObjectId(case_id)})
            if not case_doc:
                return None
            
            # Check if case is active
            if not case_doc.get("is_active", True):
                return None
            
            # Check if case is published (or user is owner/admin)
            is_published = case_doc.get("is_published", False)
            created_by = case_doc.get("created_by")
            
            # If not published, only owner or admin can access
            if not is_published:
                if not user:
                    return None
                if created_by != str(user.id) and user.role.value != "admin":
                    return None
            
            return Case.from_dict(case_doc)
        except Exception:
            return None
    
    @staticmethod
    async def list_cases(
        user: Optional[User] = None,
        specialty: Optional[Specialty] = None,
        difficulty: Optional[DifficultyLevel] = None,
        tags: Optional[List[str]] = None,
        is_published: Optional[bool] = True,
        search: Optional[str] = None,
        limit: int = 20,
        skip: int = 0,
    ) -> tuple[List[Case], int]:
        """
        List cases with filters.
        
        This method lists cases with optional filters for specialty, difficulty,
        tags, and search. Regular users only see published cases.
        
        Args:
            user: Optional user for permission checks
            specialty: Filter by specialty
            difficulty: Filter by difficulty
            tags: Filter by tags
            is_published: Filter by published status
            search: Search in title and vignette_one_liner
            limit: Maximum number of results
            skip: Number of results to skip
            
        Returns:
            Tuple of (list of cases, total count)
        """
        db = get_database()
        
        # Build query
        query: Dict[str, Any] = {"is_active": True}
        
        # Published filter
        if is_published is not None:
            query["is_published"] = is_published
        elif user and user.role.value not in ["educator", "admin"]:
            # Regular users only see published cases
            query["is_published"] = True
        
        # Specialty filter
        if specialty:
            query["specialty"] = specialty.value
        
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
                {"vignette_one_liner": {"$regex": search, "$options": "i"}},
            ]
        
        # Get total count
        total = await db.cases.count_documents(query)
        
        # Get cases
        cursor = db.cases.find(query).sort("created_at", -1).skip(skip).limit(limit)
        case_docs = await cursor.to_list(length=limit)
        
        cases = [Case.from_dict(doc) for doc in case_docs]
        
        return cases, total
    
    @staticmethod
    async def update_case(
        case_id: str,
        case_data: CaseUpdate,
        user: User
    ) -> Optional[Case]:
        """
        Update case.
        
        This method updates a case. Only the owner or admin can update a case.
        
        Args:
            case_id: Case ID
            case_data: Case update data
            user: Current user
            
        Returns:
            Updated Case instance
            
        Raises:
            HTTPException: If case not found or permission denied
        """
        db = get_database()
        
        # Get existing case
        case = await CaseService.get_case(case_id, user)
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found"
            )
        
        # Check permission (owner or admin)
        if case.created_by != str(user.id) and user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the case owner or admin can update this case"
            )
        
        # Update fields
        update_dict: Dict[str, Any] = {"updated_at": datetime.utcnow()}
        
        if case_data.title is not None:
            update_dict["title"] = case_data.title
        if case_data.vignette_one_liner is not None:
            update_dict["vignette_one_liner"] = case_data.vignette_one_liner
        if case_data.tags is not None:
            update_dict["tags"] = case_data.tags
        if case_data.specialty is not None:
            update_dict["specialty"] = case_data.specialty.value
        if case_data.difficulty is not None:
            update_dict["difficulty"] = case_data.difficulty.value
        if case_data.background is not None:
            from app.models.medical_prep.case import CaseBackground
            update_dict["background"] = CaseBackground.from_dict(case_data.background.dict()).to_dict()
        if case_data.phases is not None:
            update_dict["phases"] = case_data.phases
        if case_data.complication_branches is not None:
            update_dict["complication_branches"] = case_data.complication_branches
        if case_data.rubric is not None:
            from app.models.medical_prep.case import Rubric
            update_dict["rubric"] = Rubric.from_dict(case_data.rubric.dict()).to_dict()
        if case_data.golden_responses is not None:
            from app.models.medical_prep.case import GoldenResponses
            update_dict["golden_responses"] = GoldenResponses.from_dict(case_data.golden_responses.dict()).to_dict()
        if case_data.is_active is not None:
            update_dict["is_active"] = case_data.is_active
        if case_data.is_published is not None:
            update_dict["is_published"] = case_data.is_published
        
        # Update in database
        await db.cases.update_one(
            {"_id": ObjectId(case_id)},
            {"$set": update_dict}
        )
        
        # Get updated case
        return await CaseService.get_case(case_id, user)
    
    @staticmethod
    async def delete_case(case_id: str, user: User) -> bool:
        """
        Delete case (soft delete by setting is_active=False).
        
        This method soft-deletes a case by setting is_active=False.
        Only the owner or admin can delete a case.
        
        Args:
            case_id: Case ID
            user: Current user
            
        Returns:
            True if deleted successfully
            
        Raises:
            HTTPException: If case not found or permission denied
        """
        db = get_database()
        
        # Get existing case
        case = await CaseService.get_case(case_id, user)
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found"
            )
        
        # Check permission (owner or admin)
        if case.created_by != str(user.id) and user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the case owner or admin can delete this case"
            )
        
        # Soft delete (set is_active=False)
        await db.cases.update_one(
            {"_id": ObjectId(case_id)},
            {"$set": {"is_active": False, "updated_at": datetime.utcnow()}}
        )
        
        return True
    
    @staticmethod
    async def publish_case(case_id: str, user: User) -> Optional[Case]:
        """
        Publish case (make it visible to all users).
        
        This method publishes a case, making it visible to all users.
        Only the owner or admin can publish a case.
        
        Args:
            case_id: Case ID
            user: Current user
            
        Returns:
            Updated Case instance
            
        Raises:
            HTTPException: If case not found or permission denied
        """
        db = get_database()
        
        # Get existing case
        case = await CaseService.get_case(case_id, user)
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found"
            )
        
        # Check permission (owner or admin)
        if case.created_by != str(user.id) and user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the case owner or admin can publish this case"
            )
        
        # Publish case
        await db.cases.update_one(
            {"_id": ObjectId(case_id)},
            {"$set": {"is_published": True, "updated_at": datetime.utcnow()}}
        )
        
        # Get updated case
        return await CaseService.get_case(case_id, user)
    
    @staticmethod
    async def unpublish_case(case_id: str, user: User) -> Optional[Case]:
        """
        Unpublish case (make it visible only to owner/admin).
        
        This method unpublishes a case, making it visible only to the owner and admin.
        Only the owner or admin can unpublish a case.
        
        Args:
            case_id: Case ID
            user: Current user
            
        Returns:
            Updated Case instance
            
        Raises:
            HTTPException: If case not found or permission denied
        """
        db = get_database()
        
        # Get existing case
        case = await CaseService.get_case(case_id, user)
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found"
            )
        
        # Check permission (owner or admin)
        if case.created_by != str(user.id) and user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the case owner or admin can unpublish this case"
            )
        
        # Unpublish case
        await db.cases.update_one(
            {"_id": ObjectId(case_id)},
            {"$set": {"is_published": False, "updated_at": datetime.utcnow()}}
        )
        
        # Get updated case
        return await CaseService.get_case(case_id, user)

