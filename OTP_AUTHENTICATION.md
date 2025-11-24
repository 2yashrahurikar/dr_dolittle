# OTP-Based Authentication Implementation

## Overview

The platform now uses **OTP (One-Time Password) based authentication** instead of traditional password-based login. Users receive a 6-digit OTP via email using the Brevo API.

## Authentication Flow

### 1. Login Flow

```
User visits /login
    ↓
Step 1: Enter Email
    ↓
Click "Send OTP"
    ↓
Backend: Generate 6-digit OTP
    ↓
Backend: Store OTP in Redis (10 min expiry)
    ↓
Backend: Send OTP email via Brevo
    ↓
Frontend: Show OTP input form
    ↓
Step 2: Enter 6-digit OTP
    ↓
Click "Verify OTP"
    ↓
Backend: Verify OTP from Redis
    ↓
Backend: Create/Get user (auto-creates if doesn't exist)
    ↓
Backend: Generate JWT token
    ↓
Frontend: Store token & redirect to /medical-prep
```

### 2. Registration Flow

```
User visits /register
    ↓
Enter: Full Name + Email (no password)
    ↓
Click "Register"
    ↓
Backend: Create user account
    ↓
Frontend: Redirect to /login?email=<email>
    ↓
Automatically request OTP
    ↓
Continue with login flow above
```

## API Endpoints

### Request OTP
```http
POST /api/v1/auth/otp/request
Content-Type: application/json

{
  "email": "user@example.com"
}

Response:
{
  "message": "OTP sent to your email",
  "success": true
}
```

### Verify OTP
```http
POST /api/v1/auth/otp/verify
Content-Type: application/json

{
  "email": "user@example.com",
  "otp": "123456"
}

Response:
{
  "access_token": "jwt-token-here",
  "token_type": "bearer"
}
```

### Register User
```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "full_name": "John Doe"
}

Response:
{
  "id": "user-id",
  "email": "user@example.com",
  "full_name": "John Doe",
  "role": "user",
  ...
}
```

## Configuration

### Backend (.env)

Add these variables:
```env
# Brevo API Configuration
BREVO_API_KEY=your-brevo-api-key
BREVO_SENDER_EMAIL=noreply@yourdomain.com
BREVO_SENDER_NAME=Medical Prep Platform

# OTP Configuration
OTP_EXPIRY_MINUTES=10
OTP_LENGTH=6
```

### Brevo API Setup

1. **Sign up for Brevo** (formerly Sendinblue): https://www.brevo.com/
2. **Get API Key**:
   - Go to Settings → API Keys
   - Create a new API key
   - Copy the key to `BREVO_API_KEY` in `.env`
3. **Verify Sender Email**:
   - Go to Senders & IP → Senders
   - Verify your sender email
   - Update `BREVO_SENDER_EMAIL` in `.env`

## Features

### ✅ Implemented

- [x] OTP generation (6-digit random)
- [x] OTP storage in Redis (10-minute expiry)
- [x] Email sending via Brevo API
- [x] OTP verification
- [x] Auto-user creation on first OTP verification
- [x] Rate limiting (5 OTP requests per hour per email)
- [x] One-time use OTPs (deleted after verification)
- [x] Frontend two-step flow (email → OTP)
- [x] Resend OTP with countdown
- [x] Registration without password
- [x] Auto-OTP request from registration

### 🔒 Security Features

- **OTP Expiry**: 10 minutes
- **One-Time Use**: OTP deleted after successful verification
- **Rate Limiting**: Max 5 OTP requests per hour per email
- **Redis Storage**: Secure, temporary storage
- **No Password Storage**: Passwordless authentication

## User Experience

### Login Page (/login)

1. **Email Step**:
   - User enters email
   - Clicks "Send OTP"
   - Sees "OTP sent successfully" message

2. **OTP Step**:
   - Large, centered OTP input (6 digits)
   - "Resend OTP" button (with 60s countdown)
   - "Change email" link to go back
   - Click "Verify OTP" to login

### Registration Page (/register)

- Only requires: Full Name + Email
- No password field
- After registration, redirects to login with email pre-filled
- OTP is automatically requested

## Development Mode

If `BREVO_API_KEY` is not set:
- OTP is still generated and stored
- Email content is logged to console instead of sending
- Perfect for local development/testing

Look for console output like:
```
[DEV] OTP Email would be sent to user@example.com
[DEV] Subject: Your Medical Prep Platform Login Code
[DEV] Content: Your OTP code is: 123456
```

## Testing

### Test OTP Flow

1. Start backend and frontend
2. Visit http://localhost:3001/login
3. Enter your email
4. Click "Send OTP"
5. Check console for OTP (in dev mode) or email (with Brevo)
6. Enter OTP
7. Verify login works

### Test Registration Flow

1. Visit http://localhost:3001/register
2. Enter name and email
3. Register
4. Should auto-redirect to login with OTP step

## Files Modified

### Backend
- `server/app/services/otp_service.py` - OTP generation and management
- `server/app/services/email_service.py` - Brevo email integration
- `server/app/services/auth_service.py` - Updated for OTP authentication
- `server/app/api/routes/auth.py` - New OTP endpoints
- `server/app/schemas/user_schemas.py` - OTP request/verify schemas
- `server/app/core/config.py` - Brevo and OTP configuration

### Frontend
- `client/app/page.tsx` - Redirects to /login
- `client/app/(auth)/login/page.tsx` - Two-step OTP login UI
- `client/app/(auth)/register/page.tsx` - Passwordless registration
- `client/lib/api/auth.ts` - OTP API methods
- `client/types/user.ts` - Removed password from UserCreate

## Next Steps

1. **Set up Brevo API key** in `.env`
2. **Verify sender email** in Brevo dashboard
3. **Test the flow** end-to-end
4. **Customize email template** if needed (in `otp_service.py`)

The OTP-based authentication is now fully implemented! 🎉

