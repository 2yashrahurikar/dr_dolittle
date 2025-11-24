#!/usr/bin/env python3
"""
Test script for login API - check if password verification works
"""
import os
import sys
import asyncio

# Set minimal environment
os.environ.setdefault("DEBUG", "false")
os.environ.setdefault("ENVIRONMENT", "test")

sys.path.insert(0, os.path.dirname(__file__))


async def test_login():
    """Test login flow"""
    from app.core.database import connect_db
    from app.services.auth_service import AuthService
    from app.schemas.user_schemas import UserLogin
    from app.utils.security import verify_password, hash_password
    
    # Connect to database
    await connect_db()
    
    email = "test@example.com"
    password = "password213"
    
    print("="*60)
    print("Testing Login Flow")
    print("="*60)
    print(f"\nEmail: {email}")
    print(f"Password: {password}")
    print(f"Password bytes: {len(password.encode('utf-8'))}")
    
    # Check if user exists
    from app.core.database import get_database
    db = get_database()
    user_doc = await db.users.find_one({"email": email})
    
    if not user_doc:
        print(f"\n✗ User not found: {email}")
        print("   Please register this user first")
        return
    
    print(f"\n✓ User found in database")
    print(f"  User ID: {user_doc.get('_id')}")
    print(f"  Full Name: {user_doc.get('full_name')}")
    print(f"  Email Verified: {user_doc.get('email_verified', False)}")
    print(f"  Is Active: {user_doc.get('is_active', True)}")
    
    stored_hash = user_doc.get("password_hash")
    if not stored_hash:
        print(f"\n✗ No password hash found for user")
        return
    
    print(f"\nPassword Hash Analysis:")
    print(f"  Stored hash: {stored_hash[:50]}...")
    print(f"  Hash format: {'Valid bcrypt ($2b$)' if stored_hash.startswith('$2b$') else 'Invalid format'}")
    
    # Test password verification
    print(f"\nTesting Password Verification:")
    try:
        from app.utils.security import verify_password
        is_valid = verify_password(password, stored_hash)
        
        if is_valid:
            print(f"  ✓ Password verification: PASSED")
        else:
            print(f"  ✗ Password verification: FAILED")
            
            # Try to debug
            print(f"\n  Debugging:")
            print(f"    Provided password: {password}")
            print(f"    Provided password bytes: {len(password.encode('utf-8'))}")
            print(f"    Stored hash: {stored_hash}")
            
            # Try creating new hash
            try:
                new_hash = hash_password(password)
                print(f"    New hash for this password: {new_hash[:50]}...")
                print(f"    Hashes match: {stored_hash == new_hash}")
                print(f"    Note: Hashes should be different (different salts)")
            except Exception as e:
                print(f"    Could not create new hash: {e}")
                
    except Exception as e:
        print(f"  ✗ Password verification error: {e}")
        import traceback
        traceback.print_exc()
    
    # Test full authentication
    print(f"\nTesting Full Authentication:")
    try:
        login_data = UserLogin(email=email, password=password)
        user = await AuthService.authenticate_user(login_data)
        
        if user:
            print(f"  ✓ Authentication: PASSED")
            print(f"    User ID: {user.id}")
            print(f"    Email: {user.email}")
        else:
            print(f"  ✗ Authentication: FAILED")
    except Exception as e:
        print(f"  ✗ Authentication error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*60)


if __name__ == "__main__":
    try:
        asyncio.run(test_login())
    except Exception as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()

