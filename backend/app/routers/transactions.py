from fastapi import APIRouter, Depends, Query, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.security import get_current_user
from app.db import get_db
from app.schemas.transaction import (
    TransactionCreate,
    TransactionListResponse,
    TransactionOut,
    TransactionType,
)
from app.services.transaction_service import create_transaction, list_transactions

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.post("", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
async def add_transaction(
    payload: TransactionCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    return await create_transaction(db, str(current_user["_id"]), payload)


@router.get("", response_model=TransactionListResponse)
async def get_transactions(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    type: TransactionType | None = Query(default=None),
    symbol: str | None = Query(default=None),
    start_date: str | None = Query(default=None),
    end_date: str | None = Query(default=None),
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    return await list_transactions(
        db=db,
        user_id=str(current_user["_id"]),
        page=page,
        limit=limit,
        tx_type=type,
        symbol=symbol,
        start_date=start_date,
        end_date=end_date,
    )
