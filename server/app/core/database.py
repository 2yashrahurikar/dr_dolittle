"""
MongoDB database connection and setup
"""
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
from typing import Optional


class Database:
    """Database connection manager"""
    client: Optional[AsyncIOMotorClient] = None


# Global database instance
database = Database()


async def connect_db():
    """Create and test database connection"""
    database.client = AsyncIOMotorClient(settings.MONGODB_URL)
    # Test connection
    try:
        await database.client.admin.command('ping')
        print("✓ Connected to MongoDB")
    except Exception as e:
        print(f"✗ MongoDB connection failed: {e}")
        raise


async def close_db():
    """Close database connection"""
    if database.client:
        database.client.close()
        print("✓ Disconnected from MongoDB")


def get_database():
    """Get database instance"""
    return database.client[settings.MONGODB_DB_NAME]

