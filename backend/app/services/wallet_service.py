from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.schemas.wallet import WalletBalanceResponse


async def get_wallet_balance(db: AsyncIOMotorDatabase, user_id: str) -> WalletBalanceResponse:
    wallet = await db.wallets.find_one({"user_id": user_id})
    if not wallet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found",
        )

    return WalletBalanceResponse(
        user_id=wallet["user_id"],
        balance=round(wallet["balance"], 2),
        updated_at=wallet["updated_at"],
    )
