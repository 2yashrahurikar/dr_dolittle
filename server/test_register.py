"""
Test script for registration API
"""
import asyncio
import sys
import json
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app.schemas.user_schemas import UserCreate
from app.models.role import RoleName
from app.utils.security import hash_password, _get_pwd_context


def test_password_validation():
    """Test password validation"""
    print("="*60)
    print("Testing Password Validation")
    print("="*60)
    
    test_passwords = [
        "password213",  # 11 chars, 11 bytes - should work
        "password123456789012345678901234567890123456789012345678901234567890",  # 73 chars - should fail
        "test123",  # 7 chars - should fail (min 8)
        "password",  # 8 chars, 8 bytes - should work
        "p" * 72,  # 72 chars - should work
        "p" * 73,  # 73 chars - should fail
    ]
    
    for password in test_passwords:
        password_bytes = password.encode('utf-8')
        print(f"\nPassword: {password[:20]}{'...' if len(password) > 20 else ''}")
        print(f"  Length (chars): {len(password)}")
        print(f"  Length (bytes): {len(password_bytes)}")
        
        try:
            # Test schema validation
            user_data = UserCreate(
                email="test@example.com",
                password=password,
                full_name="Test User"
            )
            print(f"  ✓ Schema validation: PASSED")
        except Exception as e:
            print(f"  ✗ Schema validation: FAILED - {e}")
            continue
        
        try:
            # Test byte length check in validator
            if len(password_bytes) > 72:
                raise ValueError(f'Password is too long. Maximum 72 bytes allowed.')
            print(f"  ✓ Byte length check: PASSED")
        except Exception as e:
            print(f"  ✗ Byte length check: FAILED - {e}")
            continue
        
        try:
            # Test hashing
            hash_result = hash_password(password)
            print(f"  ✓ Password hashing: PASSED")
            print(f"    Hash: {hash_result[:50]}...")
        except Exception as e:
            print(f"  ✗ Password hashing: FAILED - {e}")


def test_bcrypt_context():
    """Test bcrypt context initialization"""
    print("\n" + "="*60)
    print("Testing Bcrypt Context Initialization")
    print("="*60)
    
    try:
        context = _get_pwd_context()
        print("✓ Bcrypt context initialized successfully")
        
        # Test with short password
        test_pass = "password123"
        hash_result = context.hash(test_pass)
        print(f"✓ Test hash successful: {hash_result[:50]}...")
        
        # Verify
        is_valid = context.verify(test_pass, hash_result)
        print(f"✓ Test verification: {'PASSED' if is_valid else 'FAILED'}")
        
    except Exception as e:
        print(f"✗ Bcrypt context initialization FAILED: {e}")
        import traceback
        traceback.print_exc()


async def test_registration_flow():
    """Test the full registration flow"""
    print("\n" + "="*60)
    print("Testing Full Registration Flow")
    print("="*60)
    
    from app.services.auth_service import AuthService
    from app.core.database import connect_db
    
    # Connect to database
    try:
        await connect_db()
        print("✓ Database connected")
    except Exception as e:
        print(f"✗ Database connection FAILED: {e}")
        return
    
    # Test user data
    user_data = UserCreate(
        email=f"test_{asyncio.get_event_loop().time()}@example.com",
        password="password213",
        full_name="Test User"
    )
    
    print(f"\nTest user data:")
    print(f"  Email: {user_data.email}")
    print(f"  Password: {user_data.password} ({len(user_data.password)} chars, {len(user_data.password.encode('utf-8'))} bytes)")
    print(f"  Full Name: {user_data.full_name}")
    
    try:
        # Test registration
        user = await AuthService.register_user(user_data)
        print(f"\n✓ Registration successful!")
        print(f"  User ID: {user.id}")
        print(f"  Email: {user.email}")
        print(f"  Email Verified: {user.email_verified}")
        
        # Clean up - delete test user
        from app.core.database import get_database
        db = get_database()
        await db.users.delete_one({"_id": user.id})
        print(f"✓ Test user cleaned up")
        
    except Exception as e:
        print(f"\n✗ Registration FAILED: {e}")
        import traceback
        traceback.print_exc()


def test_api_payload():
    """Test the exact payload being sent"""
    print("\n" + "="*60)
    print("Testing API Payload")
    print("="*60)
    
    payload = {
        "email": "test@example.com",
        "password": "password213",
        "full_name": "Test user"
    }
    
    print(f"\nPayload: {json.dumps(payload, indent=2)}")
    
    password = payload["password"]
    password_bytes = password.encode('utf-8')
    
    print(f"\nPassword analysis:")
    print(f"  String: '{password}'")
    print(f"  Length (chars): {len(password)}")
    print(f"  Length (bytes): {len(password_bytes)}")
    print(f"  UTF-8 bytes: {password_bytes}")
    print(f"  Within 72 bytes: {len(password_bytes) <= 72}")
    
    try:
        user_data = UserCreate(**payload)
        print(f"\n✓ Payload validation: PASSED")
        print(f"  Email: {user_data.email}")
        print(f"  Password: {user_data.password} (validated)")
        print(f"  Full Name: {user_data.full_name}")
        
        # Test hashing
        hash_result = hash_password(user_data.password)
        print(f"✓ Password hashing: PASSED")
        print(f"  Hash: {hash_result[:50]}...")
        
    except Exception as e:
        print(f"\n✗ Payload validation: FAILED - {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("\n" + "="*60)
    print("REGISTRATION API TEST SUITE")
    print("="*60)
    
    # Test 1: Password validation
    test_password_validation()
    
    # Test 2: Bcrypt context
    test_bcrypt_context()
    
    # Test 3: API payload
    test_api_payload()
    
    # Test 4: Full registration flow (async)
    print("\n" + "="*60)
    print("Running async registration test...")
    print("="*60)
    try:
        asyncio.run(test_registration_flow())
    except Exception as e:
        print(f"✗ Async test failed: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*60)
    print("TEST SUITE COMPLETE")
    print("="*60)

