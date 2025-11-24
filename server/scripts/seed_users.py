#!/usr/bin/env python3
"""
Seed script for creating test users (admin and regular user)
"""
import asyncio
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import connect_db, get_database, close_db
from app.models.user import User
from app.models.role import RoleName
from app.utils.security import hash_password
from datetime import datetime
from bson import ObjectId


async def get_or_create_admin_user() -> User:
    """
    Get or create admin user
    
    Returns:
        User instance
    """
    db = get_database()
    
    # Try to find existing admin user
    admin_user = await db.users.find_one({"email": "admin@example.com"})
    if admin_user:
        print(f"✓ Admin user already exists: {admin_user.get('email')}")
        return User.from_dict(admin_user)
    
    # Create admin user
    print("Creating admin user...")
    admin = User(
        email="admin@example.com",
        password_hash=hash_password("admin123"),
        full_name="Admin User",
        role=RoleName.ADMIN,
        is_active=True,
        email_verified=True,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    user_dict = admin.to_dict()
    result = await db.users.insert_one(user_dict)
    admin.id = str(result.inserted_id)
    
    print(f"✓ Created admin user: {admin.email} (ID: {admin.id})")
    print(f"  Email: {admin.email}")
    print(f"  Password: admin123")
    print(f"  Role: {admin.role.value}")
    
    return admin


async def get_or_create_test_user() -> User:
    """
    Get or create regular test user
    
    Returns:
        User instance
    """
    db = get_database()
    
    # Try to find existing test user
    test_user = await db.users.find_one({"email": "testuser@example.com"})
    if test_user:
        print(f"✓ Test user already exists: {test_user.get('email')}")
        return User.from_dict(test_user)
    
    # Create test user
    print("Creating test user...")
    user = User(
        email="testuser@example.com",
        password_hash=hash_password("testuser123"),
        full_name="Test User",
        role=RoleName.USER,
        is_active=True,
        email_verified=True,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    user_dict = user.to_dict()
    result = await db.users.insert_one(user_dict)
    user.id = str(result.inserted_id)
    
    print(f"✓ Created test user: {user.email} (ID: {user.id})")
    print(f"  Email: {user.email}")
    print(f"  Password: testuser123")
    print(f"  Role: {user.role.value}")
    
    return user


async def seed_users():
    """Main seeding function"""
    print("="*60)
    print("Test Users Seeding Script")
    print("="*60)
    
    try:
        # Connect to database
        await connect_db()
        print("\n✓ Database connected")
        
        # Create admin user
        admin = await get_or_create_admin_user()
        
        # Create test user
        test_user = await get_or_create_test_user()
        
        print("\n" + "="*60)
        print("Seeding Complete!")
        print("="*60)
        print(f"\nTest Users Created:")
        print(f"\n  Admin User:")
        print(f"    Email: {admin.email}")
        print(f"    Password: admin123")
        print(f"    Role: {admin.role.value}")
        print(f"\n  Test User:")
        print(f"    Email: {test_user.email}")
        print(f"    Password: testuser123")
        print(f"    Role: {test_user.role.value}")
        print("\nYou can now login with these credentials.")
        
    except Exception as e:
        print(f"\n✗ Error during seeding: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        await close_db()


if __name__ == "__main__":
    asyncio.run(seed_users())

