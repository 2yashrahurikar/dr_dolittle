"""
Authentication routes: register, login, email verification, get current user
"""
import logging
from fastapi import APIRouter, Depends, HTTPException, status, Request
from app.schemas.user_schemas import (
    UserCreate,
    UserLogin,
    UserResponse, 
    Token,
    OTPRequest,
    OTPVerify,
    OTPResponse
)
from app.services.auth_service import AuthService
from app.services.otp_service import OTPService
from app.api.dependencies import get_current_active_user
from app.models.user import User

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(request: Request, user_data: UserCreate):
    """
    Register a new user with password.
    User will need to verify their email via OTP after registration.
    
    Args:
        request: FastAPI request object
        user_data: User registration data (email, password, full_name)
        
    Returns:
        Created user information (email_verified will be False)
    """
    logger.info(f"Registration request received for email: {user_data.email}")
    logger.debug(f"Registration payload: email={user_data.email}, full_name={user_data.full_name}, "
                 f"password_length={len(user_data.password)}, role={user_data.role}")
    
    try:
        # Register user
        logger.info(f"Creating user account for {user_data.email}")
        user = await AuthService.register_user(user_data)
        logger.info(f"User account created successfully: {user.id}")
        
        # Send OTP for email verification
        logger.info(f"Attempting to send OTP to {user.email} after registration")
        otp_sent = await OTPService.request_otp(user.email)
        
        if not otp_sent:
            logger.warning(f"OTP could not be sent to {user.email} during registration. "
                         f"User can request OTP later via /otp/request endpoint")
        else:
            logger.info(f"OTP sent successfully to {user.email} during registration")
        
        logger.info(f"Registration completed successfully for {user.email}")
        
        return UserResponse(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            role=user.role,
            is_active=user.is_active,
            email_verified=user.email_verified,
            created_at=user.created_at,
            updated_at=user.updated_at
        )
    except HTTPException as e:
        logger.warning(f"Registration failed with HTTP {e.status_code} for {user_data.email}: {e.detail}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error during registration for {user_data.email}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )


@router.post("/otp/request", response_model=OTPResponse)
async def request_otp(otp_request: OTPRequest):
    """
    Request OTP code to be sent to user's email (for email verification)
    
    Args:
        otp_request: Email address to send OTP to
        
    Returns:
        Success message
    """
    email = otp_request.email
    
    # Check if user exists
    from app.core.database import get_database
    db = get_database()
    user_doc = await db.users.find_one({"email": email})
    if not user_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found. Please register first."
        )
    
    # Check rate limiting
    can_request = await OTPService.check_otp_attempts(email)
    if not can_request:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many OTP requests. Please try again later."
        )
    
    # Generate and send OTP
    success = await OTPService.request_otp(email)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send OTP. Please try again."
        )
    
    return OTPResponse(
        message="OTP sent to your email",
        success=True
    )


@router.post("/login", response_model=Token)
async def login(login_data: UserLogin):
    """
    Authenticate user with email and password
    
    Args:
        login_data: User login credentials
        
    Returns:
        JWT access token
    """
    logger.info(f"Login request received for email: {login_data.email}")
    
    try:
        user = await AuthService.authenticate_user(login_data)
        if not user:
            logger.warning(f"Authentication failed for: {login_data.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        logger.info(f"Login successful for: {login_data.email}")
        access_token = AuthService.create_token_for_user(user)
        logger.debug("Access token generated successfully")
        return Token(access_token=access_token, token_type="bearer")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error during login for {login_data.email}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed. Please try again."
        )


@router.post("/otp/verify", response_model=OTPResponse)
async def verify_email(otp_verify: OTPVerify):
    """
    Verify email address with OTP code (for email verification after registration)
    
    Args:
        otp_verify: Email and OTP code
        
    Returns:
        Success message
    """
    user = await AuthService.verify_email_with_otp(
        otp_verify.email, 
        otp_verify.otp
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid OTP code or expired",
        )
    
    return OTPResponse(
        message="Email verified successfully",
        success=True
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    """
    Get current authenticated user information
    
    Args:
        current_user: Current authenticated user (from dependency)
        
    Returns:
        Current user information
    """
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role,
        is_active=current_user.is_active,
        email_verified=current_user.email_verified,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at
    )

