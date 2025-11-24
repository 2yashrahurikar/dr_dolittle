"""
User-related Pydantic schemas for request/response validation
"""
from datetime import datetime
from typing import Optional

from app.models.role import RoleName
from pydantic import BaseModel, EmailStr, Field, field_validator


class UserBase(BaseModel):
    """Base user schema"""
    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=100)


class UserCreate(UserBase):
    """Schema for user registration with password"""
    password: str = Field(..., min_length=8, max_length=72)  # bcrypt max is 72 bytes
    role: Optional[RoleName] = RoleName.USER
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password strength and length"""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        
        # Check byte length (bcrypt limit is 72 bytes, not characters)
        password_bytes = v.encode('utf-8')
        if len(password_bytes) > 72:
            raise ValueError(
                f'Password is too long. Maximum 72 bytes allowed. '
                f'Your password is {len(password_bytes)} bytes. '
                f'Please use a shorter password.'
            )
        
        return v


class UserLogin(BaseModel):
    """Schema for user login with email and password"""
    email: EmailStr
    password: str


class OTPRequest(BaseModel):
    """Schema for OTP request"""
    email: EmailStr


class OTPVerify(BaseModel):
    """Schema for OTP verification"""
    email: EmailStr
    otp: str = Field(..., min_length=6, max_length=6, pattern="^[0-9]{6}$")


class OTPResponse(BaseModel):
    """Schema for OTP request response"""
    message: str
    success: bool


class UserResponse(UserBase):
    """Schema for user response (without sensitive data)"""
    id: str
    role: RoleName
    is_active: bool
    email_verified: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    """Schema for authentication token"""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schema for token data"""
    user_id: Optional[str] = None
