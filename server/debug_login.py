#!/usr/bin/env python3
"""
Debug script to check password verification for existing user
"""
import asyncio
import os
import sys

# Set environment
os.environ.setdefault("DEBUG", "false")
os.environ.setdefault("ENVIRONMENT", "test")

sys.path.insert(0, os.path.dirname(__file__))


async def debug_password():
    """Debug password verification for test@example.com"""
    from app.core.database import connect_db, get_database
    import bcrypt
    
    await connect_db()
    db = get_database()
    
    email = "test@example.com"
    password = "password213"
    
    print("="*60)
    print("Password Verification Debug")
    print("="*60)
    
    # Get user
    user_doc = await db.users.find_one({"email": email})
    if not user_doc:
        print(f"\n✗ User not found: {email}")
        return
    
    stored_hash = user_doc.get("password_hash")
    if not stored_hash:
        print(f"\n✗ No password hash found")
        return
    
    print(f"\nUser found: {email}")
    print(f"Stored hash: {stored_hash}")
    print(f"Hash length: {len(stored_hash)} chars")
    print(f"Hash prefix: {stored_hash[:20]}")
    
    # Test verification
    print(f"\nTesting password: '{password}'")
    print(f"Password bytes: {len(password.encode('utf-8'))}")
    
    # Method 1: Direct bcrypt
    print(f"\nMethod 1: Direct bcrypt.checkpw")
    try:
        password_bytes = password.encode('utf-8')
        hash_bytes = stored_hash.encode('utf-8')
        result = bcrypt.checkpw(password_bytes, hash_bytes)
        print(f"  Result: {result}")
        if not result:
            print(f"  ✗ Verification failed")
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    # Method 2: Try with our verify function
    print(f"\nMethod 2: Using verify_password function")
    try:
        from app.utils.security import verify_password
        result = verify_password(password, stored_hash)
        print(f"  Result: {result}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
    
    # Method 3: Create new hash and compare
    print(f"\nMethod 3: Creating new hash")
    try:
        salt = bcrypt.gensalt(rounds=12)
        password_bytes = password.encode('utf-8')
        new_hash_bytes = bcrypt.hashpw(password_bytes, salt)
        new_hash_str = new_hash_bytes.decode('utf-8')
        print(f"  New hash: {new_hash_str[:60]}...")
        print(f"  Old hash prefix: {stored_hash[:30]}")
        print(f"  New hash prefix: {new_hash_str[:30]}")
        print(f"  Note: Hashes should be different (different salts)")
        
        # Verify with new hash
        result = bcrypt.checkpw(password_bytes, new_hash_bytes)
        print(f"  Verification with new hash: {result}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    try:
        asyncio.run(debug_password())
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

