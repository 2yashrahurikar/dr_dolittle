"""
Email service using Brevo (Sendinblue) API
"""
import httpx
from app.core.config import settings
from typing import Optional


class EmailService:
    """Service for sending emails via Brevo API"""
    
    BASE_URL = "https://api.brevo.com/v3"
    
    @staticmethod
    async def send_email(
        to_email: str,
        subject: str,
        html_content: str,
        text_content: Optional[str] = None
    ) -> bool:
        """
        Send email using Brevo API
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            html_content: HTML email content
            text_content: Plain text email content (optional)
            
        Returns:
            True if email sent successfully, False otherwise
        """
        if not settings.BREVO_API_KEY:
            print("Warning: BREVO_API_KEY not configured. Email not sent.")
            # In development, log the OTP instead
            if settings.ENVIRONMENT == "development":
                print(f"[DEV] OTP Email would be sent to {to_email}")
                print(f"[DEV] Subject: {subject}")
                print(f"[DEV] Content: {text_content or html_content}")
                return True
            return False
        
        try:
            async with httpx.AsyncClient() as client:
                payload = {
                    "sender": {
                        "name": settings.BREVO_SENDER_NAME,
                        "email": settings.BREVO_SENDER_EMAIL
                    },
                    "to": [{"email": to_email}],
                    "subject": subject,
                    "htmlContent": html_content,
                }
                
                if text_content:
                    payload["textContent"] = text_content
                
                response = await client.post(
                    f"{EmailService.BASE_URL}/smtp/email",
                    json=payload,
                    headers={
                        "api-key": settings.BREVO_API_KEY,
                        "accept": "application/json",
                        "content-type": "application/json"
                    },
                    timeout=10.0
                )
                
                if response.status_code == 201:
                    return True
                else:
                    print(f"Brevo API error: {response.status_code} - {response.text}")
                    return False
        except Exception as e:
            print(f"Error sending email via Brevo: {e}")
            # In development, still return True if API key is missing
            if settings.ENVIRONMENT == "development" and not settings.BREVO_API_KEY:
                return True
            return False

