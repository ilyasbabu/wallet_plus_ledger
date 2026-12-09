from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.security import get_current_user
from app.db import get_db
from app.schemas.pnl import PnLResponse
from app.services.pnl_service import get_pnl

router = APIRouter(prefix="/pnl", tags=["P&L"])


@router.get("", response_model=PnLResponse)
async def read_pnl(
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    return await get_pnl(db, str(current_user["_id"]))
