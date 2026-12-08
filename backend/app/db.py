from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config import settings

client: AsyncIOMotorClient | None = None
db: AsyncIOMotorDatabase | None = None


async def connect_db() -> None:
    global client, db
    client = AsyncIOMotorClient(settings.mongodb_uri)
    db = client[settings.mongodb_db_name]
    await db.users.create_index("email", unique=True)
    await db.wallets.create_index("user_id", unique=True)
    await db.prices.create_index("symbol", unique=True)


async def close_db() -> None:
    global client, db
    if client is not None:
        client.close()
        client = None
        db = None


def get_db() -> AsyncIOMotorDatabase:
    if db is None:
        raise RuntimeError("Database not initialized")
    return db
