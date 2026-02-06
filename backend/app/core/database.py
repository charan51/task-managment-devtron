"""MongoDB database connection using Motor and Beanie ODM."""
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from typing import List, Type
from beanie import Document

from app.core.config import settings

client: AsyncIOMotorClient | None = None


async def init_db(document_models: List[Type[Document]] | None = None):
    """
    Initialize database connection and Beanie ODM.
    
    Args:
        document_models: List of Beanie Document classes to initialize.
                        If None, imports default models.
    """
    global client
    
    print(f"[DATABASE] Connecting to MongoDB: {settings.MONGODB_URL}")
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    
    if document_models is None:
        # Import default document models
        from app.auth.models import User
        document_models = [User]
    
    await init_beanie(
        database=client[settings.DATABASE_NAME],
        document_models=document_models,
    )
    
    print(f"[DATABASE] Connected to database: {settings.DATABASE_NAME}")
    print(f"[DATABASE] Initialized {len(document_models)} document models")


async def close_db():
    """Close database connection."""
    global client
    if client:
        client.close()
        print("[DATABASE] Connection closed")


def get_database():
    """Get database instance."""
    global client
    if client:
        return client[settings.DATABASE_NAME]
    raise RuntimeError("Database not initialized. Call init_db() first.")
