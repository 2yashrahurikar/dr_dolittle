"""
OTP generation and verification service with Brevo email integration
Stores OTP directly in user document in MongoDB
"""
import random
import logging
from datetime import datetime, timedelta
from typing import Optional
from app.core.config import settings
from app.core.database import get_database
from app.services.email_service import EmailService

logger = logging.getLogger(__name__)


class OTPService:
    """Service for OTP generation, sending, and verification"""
    
    @staticmethod
    def generate_otp() -> str:
        """
        Generate a random OTP
        
        Returns:
            6-digit OTP string
        """
        return ''.join([str(random.randint(0, 9)) for _ in range(settings.OTP_LENGTH)])
    
    @staticmethod
    async def send_otp_email(email: str, otp: str) -> bool:
        """
        Send OTP via email using Brevo
        
        Args:
            email: Recipient email address
            otp: OTP code to send
            
        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            subject = "Your Medical Prep Platform Email Verification Code"
            html_content = f"""
            <html>
                <body style="font-family: Arial, sans-serif; padding: 20px;">
                    <h2>Your Email Verification Code</h2>
                    <p>Your OTP code for Medical Prep Platform is:</p>
                    <h1 style="color: #2563eb; font-size: 32px; letter-spacing: 5px; margin: 20px 0;">
                        {otp}
                    </h1>
                    <p>This code will expire in {settings.OTP_EXPIRY_MINUTES} minutes.</p>
                    <p>If you didn't request this code, please ignore this email.</p>
                </body>
            </html>
            """
            text_content = f"""
            Your Email Verification Code
            
            Your OTP code for Medical Prep Platform is: {otp}
            
            This code will expire in {settings.OTP_EXPIRY_MINUTES} minutes.
            
            If you didn't request this code, please ignore this email.
            """
            
            return await EmailService.send_email(
                to_email=email,
                subject=subject,
                html_content=html_content,
                text_content=text_content
            )
        except Exception as e:
            print(f"Error sending OTP email: {e}")
            return False
    
    @staticmethod
    async def store_otp(email: str, otp: str) -> bool:
        """
        Store OTP in user document in MongoDB with expiry
        
        Args:
            email: User email
            otp: OTP code
            
        Returns:
            True if stored successfully
        """
        try:
            db = get_database()
            
            # First verify user exists
            user_doc = await db.users.find_one({"email": email})
            if not user_doc:
                logger.error(f"User not found when trying to store OTP: {email}")
                return False
            
            # Calculate expiry time
            expires_at = datetime.utcnow() + timedelta(minutes=settings.OTP_EXPIRY_MINUTES)
            
            logger.info(f"Storing OTP for {email} (expires at {expires_at})")
            logger.debug(f"OTP: {otp}, User ID: {user_doc.get('_id')}")
            
            # Update user document with OTP
            result = await db.users.update_one(
                {"email": email},
                {
                    "$set": {
                        "otp": otp,
                        "otp_expires_at": expires_at,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            logger.debug(f"MongoDB update result: matched={result.matched_count}, modified={result.modified_count}")
            
            if result.matched_count == 0:
                logger.error(f"User not found for update: {email}")
                return False
            
            # Immediately verify OTP was stored by reading it back
            updated_user = await db.users.find_one({"email": email})
            if updated_user:
                stored_otp = updated_user.get("otp")
                stored_expires = updated_user.get("otp_expires_at")
                if stored_otp == otp:
                    logger.info(f"OTP stored successfully for {email}")
                    logger.debug(f"OTP in DB: {stored_otp}, Expires at: {stored_expires}")
                    return True
                else:
                    logger.error(f"OTP mismatch! Expected: {otp}, Found: {stored_otp}")
                    return False
            else:
                logger.error(f"Could not read back user after update: {email}")
                return False
                
        except Exception as e:
            logger.error(f"Error storing OTP for {email}: {e}", exc_info=True)
            return False
    
    @staticmethod
    async def verify_otp(email: str, otp: str) -> bool:
        """
        Verify OTP code stored in user document
        
        Args:
            email: User email
            otp: OTP code to verify
            
        Returns:
            True if OTP is valid, False otherwise
        """
        try:
            db = get_database()
            now = datetime.utcnow()
            
            # Find user with matching OTP
            user_doc = await db.users.find_one({
                "email": email,
                "otp": otp
            })
            
            if not user_doc:
                print(f"❌ OTP not found for {email}")
                return False
            
            # Check if OTP has expired
            expires_at = user_doc.get("otp_expires_at")
            if not expires_at:
                print(f"❌ No expiry time found for OTP")
                return False
            
            # Handle both datetime objects and string representations
            if isinstance(expires_at, str):
                try:
                    from dateutil import parser
                    expires_at = parser.parse(expires_at)
                except ImportError:
                    # Fallback to basic datetime parsing
                    expires_at = datetime.fromisoformat(expires_at.replace('Z', '+00:00'))
            elif not isinstance(expires_at, datetime):
                print(f"❌ Invalid expiry time format: {type(expires_at)}")
                return False
            
            if expires_at <= now:
                print(f"❌ OTP expired for {email} (expired at {expires_at}, now is {now})")
                return False
            
            # Clear OTP from user document (one-time use)
            await db.users.update_one(
                {"email": email},
                {
                    "$unset": {"otp": "", "otp_expires_at": ""},
                    "$set": {"updated_at": datetime.utcnow()}
                }
            )
            
            logger.info(f"OTP verified and cleared from user document for {email}")
            return True
        except Exception as e:
            logger.error(f"Error verifying OTP for {email}: {e}", exc_info=True)
            return False
    
    @staticmethod
    async def request_otp(email: str) -> bool:
        """
        Generate and send OTP to user email
        
        Args:
            email: User email address
            
        Returns:
            True if OTP sent successfully, False otherwise
        """
        # Generate OTP
        otp = OTPService.generate_otp()
        
        # ALWAYS log OTP for development
        print("\n" + "="*60)
        print(f"🔐 OTP GENERATED FOR: {email}")
        print(f"📧 OTP CODE: {otp}")
        print(f"⏰ Expires in: {settings.OTP_EXPIRY_MINUTES} minutes")
        print("="*60 + "\n")
        
        # Store OTP in MongoDB
        stored = await OTPService.store_otp(email, otp)
        if not stored:
            print(f"⚠️  WARNING: OTP was generated but NOT stored in MongoDB!")
            print(f"📝 Use this OTP for verification: {otp}")
            return False
        
        # Send OTP via email
        sent = await OTPService.send_otp_email(email, otp)
        return sent
    
    @staticmethod
    async def check_otp_attempts(email: str) -> bool:
        """
        Check if user has exceeded OTP request attempts (rate limiting)
        Simple check: if user has active OTP, limit new requests
        
        Args:
            email: User email
            
        Returns:
            True if within limits, False if exceeded
        """
        try:
            db = get_database()
            
            # Get user document
            user_doc = await db.users.find_one({"email": email})
            
            if not user_doc:
                return True  # User doesn't exist yet, allow
            
            # If user has an active (non-expired) OTP, limit requests
            if user_doc.get("otp_expires_at"):
                expires_at = user_doc["otp_expires_at"]
                if isinstance(expires_at, datetime):
                    # If OTP hasn't expired yet, don't allow new requests
                    if expires_at > datetime.utcnow():
                        logger.warning(f"Active OTP exists for {email}, please wait before requesting new OTP")
                        return False
            
            return True
        except Exception as e:
            logger.error(f"Error checking OTP attempts for {email}: {e}", exc_info=True)
            return True  # Allow on error to not block legitimate users

