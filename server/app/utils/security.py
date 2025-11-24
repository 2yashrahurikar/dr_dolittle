"""
Security utilities: password hashing, JWT tokens
"""
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings

logger = logging.getLogger(__name__)

# Password hashing context - lazy initialization
_pwd_context = None


def _get_pwd_context():
    """Get or create password hashing context with error handling"""
    global _pwd_context
    if _pwd_context is None:
        try:
            # Create context without triggering bug detection
            # We'll use bcrypt directly to avoid passlib's bug detection that uses long passwords
            import bcrypt
            
            # Create a simple wrapper that uses bcrypt directly
            class BcryptWrapper:
                def hash(self, password: str) -> str:
                    # Ensure password is within 72 bytes
                    password_bytes = password.encode('utf-8')
                    if len(password_bytes) > 72:
                        raise ValueError(f'Password cannot exceed 72 bytes. Got {len(password_bytes)} bytes.')
                    # Generate salt and hash
                    salt = bcrypt.gensalt(rounds=12)
                    hash_bytes = bcrypt.hashpw(password_bytes, salt)
                    # Return as string (bcrypt format: $2b$...)
                    return hash_bytes.decode('utf-8')
                
                def verify(self, password: str, hash_str: str) -> bool:
                    """Verify password using bcrypt directly"""
                    try:
                        password_bytes = password.encode('utf-8')
                        
                        # Handle both string and bytes hash
                        if isinstance(hash_str, str):
                            hash_bytes = hash_str.encode('utf-8')
                        else:
                            hash_bytes = hash_str
                        
                        # Debug logging
                        logger.debug(f"Verifying password: {len(password)} chars, {len(password_bytes)} bytes")
                        logger.debug(f"Hash format: {hash_bytes[:10] if len(hash_bytes) > 10 else hash_bytes}")
                        
                        # Use bcrypt.checkpw directly
                        result = bcrypt.checkpw(password_bytes, hash_bytes)
                        logger.debug(f"Bcrypt checkpw result: {result}")
                        return result
                    except Exception as e:
                        logger.error(f"Error in bcrypt verify: {e}", exc_info=True)
                        import traceback
                        traceback.print_exc()
                        return False
            
            # Use our wrapper instead of passlib to avoid bug detection
            _pwd_context = BcryptWrapper()
            logger.info("Password hashing context initialized with direct bcrypt")
            
        except ImportError:
            logger.warning("bcrypt not available, falling back to passlib")
            # Fallback to passlib if bcrypt not available
            try:
                _pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
                # Try hashing a short password - if this fails due to bug detection, catch it
                try:
                    _pwd_context.hash("test")
                except ValueError as e:
                    if "72 bytes" in str(e):
                        # Bug detection failed, but context is created - just log warning
                        logger.warning(f"Passlib bug detection triggered 72-byte limit, but context created: {e}")
                logger.info("Password hashing context initialized with passlib (with warnings)")
            except Exception as e:
                logger.error(f"Failed to initialize password hashing context: {e}", exc_info=True)
                raise
        except Exception as e:
            logger.error(f"Failed to initialize password hashing context: {e}", exc_info=True)
            raise
    return _pwd_context


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt
    
    Args:
        password: Plain text password (max 72 bytes)
        
    Returns:
        Hashed password
        
    Raises:
        ValueError: If password exceeds 72 bytes
    """
    try:
        # Check byte length (bcrypt limit is 72 bytes)
        password_bytes = password.encode('utf-8')
        if len(password_bytes) > 72:
            logger.error(f"Password exceeds 72 bytes: {len(password_bytes)} bytes")
            raise ValueError(
                f'Password cannot exceed 72 bytes. '
                f'Your password is {len(password_bytes)} bytes. '
                f'Please use a shorter password.'
            )
        
        logger.debug(f"Hashing password (length: {len(password)} chars, {len(password_bytes)} bytes)")
        pwd_ctx = _get_pwd_context()
        hash_result = pwd_ctx.hash(password)
        logger.debug("Password hashed successfully")
        return hash_result
    except ValueError:
        raise
    except Exception as e:
        logger.error(f"Error hashing password: {e}", exc_info=True)
        raise ValueError(f"Failed to hash password: {str(e)}") from e


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash
    
    Args:
        plain_password: Plain text password
        hashed_password: Hashed password (bcrypt format)
        
    Returns:
        True if password matches, False otherwise
    """
    try:
        # Use bcrypt directly for verification (more reliable)
        import bcrypt
        
        password_bytes = plain_password.encode('utf-8')
        
        # Handle hash - ensure it's bytes
        if isinstance(hashed_password, str):
            hash_bytes = hashed_password.encode('utf-8')
        else:
            hash_bytes = hashed_password
        
        logger.debug(f"Verifying password: '{plain_password}' ({len(plain_password)} chars, {len(password_bytes)} bytes)")
        logger.debug(f"Hash (first 30 chars): {hashed_password[:30]}")
        logger.debug(f"Hash bytes length: {len(hash_bytes)}")
        
        # Ensure hash_bytes is valid bcrypt format
        if not hash_bytes.startswith(b'$2'):
            logger.error(f"Invalid bcrypt hash format: {hash_bytes[:20]}")
            return False
        
        # Use bcrypt.checkpw directly (most reliable)
        result = bcrypt.checkpw(password_bytes, hash_bytes)
        logger.debug(f"bcrypt.checkpw result: {result}")
        
        if not result:
            logger.warning(f"Password verification failed!")
            logger.warning(f"  Password: '{plain_password}' (len={len(plain_password)}, bytes={len(password_bytes)})")
            logger.warning(f"  Hash prefix: {hashed_password[:30]}")
            # Try to see if password might have whitespace issues
            trimmed_password = plain_password.strip()
            if trimmed_password != plain_password:
                logger.warning(f"  Note: Password has leading/trailing whitespace!")
            trimmed_result = bcrypt.checkpw(trimmed_password.encode('utf-8'), hash_bytes)
            logger.debug(f"  Verification with trimmed password: {trimmed_result}")
        
        return result
        
    except Exception as e:
        logger.error(f"Error verifying password: {e}", exc_info=True)
        # Try fallback with wrapper
        try:
            pwd_ctx = _get_pwd_context()
            result = pwd_ctx.verify(plain_password, hashed_password)
            logger.debug(f"Fallback wrapper verification result: {result}")
            return result
        except Exception as e2:
            logger.error(f"Fallback password verification also failed: {e2}")
            return False


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """
    Create JWT access token
    
    Args:
        data: Data to encode in token (typically {"sub": user_id})
        expires_delta: Optional expiration time delta
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Verify and decode JWT token
    
    Returns:
        Decoded token payload if valid, None otherwise
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None

