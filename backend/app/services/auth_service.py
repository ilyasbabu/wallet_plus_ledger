from datetime import datetime, timezone

from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo.errors import DuplicateKeyError

from app.core.security import create_access_token, hash_password, verify_password
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserOut


async def register_user(db: AsyncIOMotorDatabase, data: RegisterRequest) -> UserOut:
    email = data.email.strip().lower()
    now = datetime.now(timezone.utc)

    if await db.users.find_one({"email": email}):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered",
        )

    user_doc = {
        "name": data.name.strip(),
        "email": email,
        "password_hash": hash_password(data.password),
        "created_at": now,
    }
    try:
        result = await db.users.insert_one(user_doc)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered",
        )

    user_id = str(result.inserted_id)
    await db.wallets.insert_one(
        {
            "user_id": user_id,
            "balance": 0.0,
            "positions": {},
            "version": 0,
            "created_at": now,
            "updated_at": now,
        }
    )

    return UserOut(
        id=user_id,
        name=user_doc["name"],
        email=user_doc["email"],
        created_at=now,
    )


async def authenticate_user(db: AsyncIOMotorDatabase, data: LoginRequest) -> TokenResponse:
    email = data.email.strip().lower()
    user = await db.users.find_one({"email": email})
    if not user or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    user_id = str(user["_id"])
    token = create_access_token(user_id=user_id, email=user["email"])
    return TokenResponse(
        access_token=token,
        user=UserOut(
            id=user_id,
            name=user["name"],
            email=user["email"],
            created_at=user["created_at"],
        ),
    )
