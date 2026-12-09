from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.security import get_current_user
from app.db import get_db
from app.schemas.pnl import PriceOut, PriceUpdate
from app.services.pnl_service import list_prices, upsert_price

router = APIRouter(prefix="/prices", tags=["Prices"])


@router.put("/{symbol}", response_model=PriceOut)
async def set_price(
    symbol: str,
    payload: PriceUpdate,
    _: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    return await upsert_price(db, symbol, payload.price)


@router.get("", response_model=list[PriceOut])
async def get_prices(
    _: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    return await list_prices(db)
