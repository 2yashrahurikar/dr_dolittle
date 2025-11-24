"""
Medical Test Pydantic schemas for request/response validation
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from app.models.medical_prep.medical_test import TestCategory, DifficultyLevel


class TestBase(BaseModel):
    """Base test schema"""
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(default="", max_length=2000)
    category: TestCategory = TestCategory.INTERNAL_MEDICINE
    difficulty: DifficultyLevel = DifficultyLevel.INTERMEDIATE
    time_limit: int = Field(default=60, ge=1, le=480)  # 1 minute to 8 hours
    passing_score: float = Field(default=70.0, ge=0.0, le=100.0)
    max_attempts: int = Field(default=3, ge=1, le=10)
    tags: List[str] = Field(default_factory=list, max_items=20)


class TestCreate(TestBase):
    """Schema for creating a new test"""
    prerequisites: Optional[List[str]] = Field(default_factory=list, max_items=10)
    scenarios: Optional[List[str]] = Field(default_factory=list)  # Scenario IDs


class TestUpdate(BaseModel):
    """Schema for updating a test"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)
    category: Optional[TestCategory] = None
    difficulty: Optional[DifficultyLevel] = None
    time_limit: Optional[int] = Field(None, ge=1, le=480)
    passing_score: Optional[float] = Field(None, ge=0.0, le=100.0)
    max_attempts: Optional[int] = Field(None, ge=1, le=10)
    prerequisites: Optional[List[str]] = Field(None, max_items=10)
    tags: Optional[List[str]] = Field(None, max_items=20)
    is_active: Optional[bool] = None
    is_published: Optional[bool] = None


class TestResponse(TestBase):
    """Schema for test response"""
    id: str
    scenarios: List[str]  # Scenario IDs
    prerequisites: List[str]  # Test IDs
    created_by: str
    created_at: datetime
    updated_at: datetime
    is_active: bool
    is_published: bool
    scenarios_count: Optional[int] = None  # Count of scenarios
    metadata: Optional[dict] = None  # For future extensibility
    
    class Config:
        from_attributes = True


class TestListResponse(BaseModel):
    """Schema for test list response"""
    tests: List[TestResponse]
    total: int
    limit: int
    skip: int
    has_more: bool


class TestProgress(BaseModel):
    """Schema for user progress on a test"""
    test_id: str
    attempts_used: int
    best_score: Optional[float] = None
    last_attempted: Optional[datetime] = None
    is_completed: bool = False


class TestWithProgress(TestResponse):
    """Test response with user progress"""
    user_progress: Optional[TestProgress] = None

