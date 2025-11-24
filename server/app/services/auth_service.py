"""
Authentication service: user registration, login, token management
"""
from typing import Optional
from datetime import datetime
from app.core.database import get_database
from app.models.user import User
from app.models.role import RoleName
from app.utils.security import hash_password, verify_password, create_access_token
from app.schemas.user_schemas import UserCreate, UserLogin
from app.services.otp_service import OTPService
from fastapi import HTTPException, status
from bson import ObjectId


class AuthService:
    """Service for authentication operations"""
    
    @staticmethod
    async def register_user(user_data: UserCreate) -> User:
        """
        Register a new user
        
        Args:
            user_data: User creation data
            
        Returns:
            Created User instance
            
        Raises:
            HTTPException: If email already exists
        """
        db = get_database()
        
        # Check if user already exists
        existing_user = await db.users.find_one({"email": user_data.email})
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Hash password
        password_hash = hash_password(user_data.password)
        
        # Create user object (email not verified yet)
        user = User(
            email=user_data.email,
            password_hash=password_hash,
            full_name=user_data.full_name,
            role=user_data.role,
            is_active=True,
            email_verified=False,  # Will be verified via OTP
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        # Save to database
        user_dict = user.to_dict()
        result = await db.users.insert_one(user_dict)
        
        # Set user ID
        user.id = str(result.inserted_id)
        
        # Create indexes if they don't exist
        await db.users.create_indexes(User.get_indexes())
        
        return user
    
    @staticmethod
    async def authenticate_user(login_data: UserLogin) -> Optional[User]:
        """
        Authenticate user with email and password
        
        Args:
            login_data: Login credentials
            
        Returns:
            User instance if authentication successful, None otherwise
        """
        import logging
        logger = logging.getLogger(__name__)
        
        db = get_database()
        
        logger.info(f"Authentication attempt for email: {login_data.email}")
        
        # Find user by email
        user_doc = await db.users.find_one({"email": login_data.email})
        if not user_doc:
            logger.warning(f"User not found: {login_data.email}")
            return None
        
        logger.debug(f"User found: {user_doc.get('email')}, ID: {user_doc.get('_id')}")
        logger.debug(f"Stored password hash: {user_doc.get('password_hash', '')[:50]}...")
        
        # Verify password
        stored_hash = user_doc.get("password_hash")
        if not stored_hash:
            logger.error(f"No password hash found for user: {login_data.email}")
            return None
        
        try:
            password_valid = verify_password(login_data.password, stored_hash)
            logger.debug(f"Password verification result: {password_valid}")
            
            if not password_valid:
                logger.warning(f"Password verification failed for: {login_data.email}")
                # Try to debug: hash the provided password and compare
                try:
                    from app.utils.security import hash_password
                    new_hash = hash_password(login_data.password)
                    logger.debug(f"New hash for comparison: {new_hash[:50]}...")
                    logger.debug(f"Hash formats match: {stored_hash.startswith('$2') and new_hash.startswith('$2')}")
                except Exception as e:
                    logger.debug(f"Could not create comparison hash: {e}")
                return None
        except Exception as e:
            logger.error(f"Error during password verification: {e}", exc_info=True)
            return None
        
        # Check if user is active
        if not user_doc.get("is_active", True):
            logger.warning(f"Inactive user attempted login: {login_data.email}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )
        
        logger.info(f"Authentication successful for: {login_data.email}")
        
        # Convert to User object
        user = User.from_dict(user_doc)
        return user
    
    @staticmethod
    async def verify_email_with_otp(email: str, otp: str) -> Optional[User]:
        """
        Verify user email with OTP code (for email verification after registration)
        
        Args:
            email: User email
            otp: OTP code
            
        Returns:
            User instance if OTP verification successful, None otherwise
        """
        # Verify OTP
        otp_valid = await OTPService.verify_otp(email, otp)
        if not otp_valid:
            return None
        
        db = get_database()
        
        # Find user by email
        user_doc = await db.users.find_one({"email": email})
        if not user_doc:
            return None
        
        # Check if user is active
        if not user_doc.get("is_active", True):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )
        
        # Mark email as verified
        await db.users.update_one(
            {"email": email},
            {"$set": {"email_verified": True, "updated_at": datetime.utcnow()}}
        )
        
        # Update user_doc with verified status
        user_doc["email_verified"] = True
        
        # Convert to User object
        user = User.from_dict(user_doc)
        return user
    
    @staticmethod
    async def get_user_by_id(user_id: str) -> Optional[User]:
        """
        Get user by ID
        
        Args:
            user_id: User ID
            
        Returns:
            User instance if found, None otherwise
        """
        db = get_database()
        
        try:
            user_doc = await db.users.find_one({"_id": ObjectId(user_id)})
            if not user_doc:
                return None
            
            return User.from_dict(user_doc)
        except Exception:
            return None
    
    @staticmethod
    async def get_user_by_email(email: str) -> Optional[User]:
        """
        Get user by email
        
        Args:
            email: User email
            
        Returns:
            User instance if found, None otherwise
        """
        db = get_database()
        
        user_doc = await db.users.find_one({"email": email})
        if not user_doc:
            return None
        
        return User.from_dict(user_doc)
    
    @staticmethod
    def create_token_for_user(user: User) -> str:
        """
        Create JWT token for user
        
        Args:
            user: User instance
            
        Returns:
            JWT access token
        """
        token_data = {"sub": user.id}
        return create_access_token(token_data)

