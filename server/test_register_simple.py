#!/usr/bin/env python3
"""
Simple test script for registration API - tests password validation and hashing
"""
import sys
import os

# Set minimal environment
os.environ.setdefault("DEBUG", "false")
os.environ.setdefault("ENVIRONMENT", "test")

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

def test_password_length():
    """Test password length calculation"""
    print("="*60)
    print("Testing Password Length Calculation")
    print("="*60)
    
    test_cases = [
        ("password213", 11, 11),
        ("password123", 11, 11),
        ("test@example.com_password", 25, 25),
        ("p" * 72, 72, 72),
        ("p" * 73, 73, 73),
        ("🔐password123", 15, 22),  # Emoji is 4 bytes, rest is 1 byte each
    ]
    
    print(f"\n{'Password':<30} {'Chars':<8} {'Bytes':<8} {'Valid':<8}")
    print("-" * 60)
    
    for password, expected_chars, expected_bytes in test_cases:
        actual_chars = len(password)
        actual_bytes = len(password.encode('utf-8'))
        is_valid = actual_bytes <= 72
        
        status = "✓" if is_valid else "✗"
        print(f"{password[:28]:<30} {actual_chars:<8} {actual_bytes:<8} {status:<8}")
        
        if actual_chars != expected_chars or actual_bytes != expected_bytes:
            print(f"  ⚠️  Expected {expected_chars} chars, {expected_bytes} bytes")


def test_pydantic_validation():
    """Test Pydantic schema validation"""
    print("\n" + "="*60)
    print("Testing Pydantic Schema Validation")
    print("="*60)
    
    try:
        from app.schemas.user_schemas import UserCreate
        
        test_passwords = [
            ("password213", True, "Should pass - 11 bytes"),
            ("p" * 72, True, "Should pass - exactly 72 bytes"),
            ("p" * 73, False, "Should fail - 73 bytes"),
            ("test123", False, "Should fail - only 7 chars"),
        ]
        
        for password, should_pass, description in test_passwords:
            password_bytes = password.encode('utf-8')
            print(f"\nTesting: {password[:30]}{'...' if len(password) > 30 else ''}")
            print(f"  Description: {description}")
            print(f"  Length: {len(password)} chars, {len(password_bytes)} bytes")
            
            try:
                user_data = UserCreate(
                    email="test@example.com",
                    password=password,
                    full_name="Test User"
                )
                if should_pass:
                    print(f"  ✓ Validation PASSED (as expected)")
                else:
                    print(f"  ✗ Validation PASSED (but should have FAILED)")
            except Exception as e:
                if not should_pass:
                    print(f"  ✓ Validation FAILED (as expected): {e}")
                else:
                    print(f"  ✗ Validation FAILED (but should have PASSED): {e}")
                    
    except Exception as e:
        print(f"✗ Failed to import or test schema: {e}")
        import traceback
        traceback.print_exc()


def test_bcrypt_hashing():
    """Test bcrypt hashing directly"""
    print("\n" + "="*60)
    print("Testing Bcrypt Hashing")
    print("="*60)
    
    try:
        from passlib.context import CryptContext
        
        # Try to create context
        try:
            print("Attempting to create CryptContext...")
            context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            print("✓ CryptContext created")
        except Exception as e:
            print(f"✗ CryptContext creation failed: {e}")
            import traceback
            traceback.print_exc()
            return
        
        # Test with valid password
        test_password = "password213"
        password_bytes = test_password.encode('utf-8')
        
        print(f"\nTesting password: '{test_password}'")
        print(f"  Length: {len(test_password)} chars, {len(password_bytes)} bytes")
        
        try:
            hash_result = context.hash(test_password)
            print(f"✓ Hashing successful")
            print(f"  Hash: {hash_result[:60]}...")
            
            # Verify
            is_valid = context.verify(test_password, hash_result)
            print(f"✓ Verification: {'PASSED' if is_valid else 'FAILED'}")
            
        except Exception as e:
            print(f"✗ Hashing failed: {e}")
            import traceback
            traceback.print_exc()
            
    except ImportError as e:
        print(f"✗ Failed to import passlib: {e}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()


def test_security_module():
    """Test our security module"""
    print("\n" + "="*60)
    print("Testing Security Module")
    print("="*60)
    
    try:
        from app.utils.security import hash_password, verify_password
        
        test_password = "password213"
        password_bytes = test_password.encode('utf-8')
        
        print(f"\nTesting password: '{test_password}'")
        print(f"  Length: {len(test_password)} chars, {len(password_bytes)} bytes")
        
        try:
            hash_result = hash_password(test_password)
            print(f"✓ Hashing successful")
            print(f"  Hash: {hash_result[:60]}...")
            
            # Verify
            is_valid = verify_password(test_password, hash_result)
            print(f"✓ Verification: {'PASSED' if is_valid else 'FAILED'}")
            
        except Exception as e:
            print(f"✗ Hashing failed: {e}")
            import traceback
            traceback.print_exc()
            
    except Exception as e:
        print(f"✗ Failed to test security module: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("\n" + "="*60)
    print("REGISTRATION API TEST SUITE")
    print("="*60)
    
    # Test 1: Password length calculation
    test_password_length()
    
    # Test 2: Bcrypt hashing
    test_bcrypt_hashing()
    
    # Test 3: Security module
    test_security_module()
    
    # Test 4: Pydantic validation (if possible)
    try:
        test_pydantic_validation()
    except Exception as e:
        print(f"\n⚠️  Skipped Pydantic validation test: {e}")
    
    print("\n" + "="*60)
    print("TEST SUITE COMPLETE")
    print("="*60)

