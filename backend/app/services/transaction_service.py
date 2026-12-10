from datetime import datetime, timezone
from math import ceil

from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument

from app.schemas.transaction import TransactionCreate, TransactionListResponse, TransactionOut

MAX_RETRIES = 5


async def create_transaction(db: AsyncIOMotorDatabase, user_id: str, data: TransactionCreate) -> TransactionOut:
    for _ in range(MAX_RETRIES):
        wallet = await db.wallets.find_one({"user_id": user_id})
        if not wallet:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Wallet not found")

        balance = float(wallet["balance"])
        guard: dict = {}
        updates: dict = {}

        if data.type == "deposit":
            total = round(data.amount, 2)
            new_balance = round(balance + total, 2)
            updates = {"balance": new_balance}

        elif data.type == "withdraw":
            total = round(data.amount, 2)
            if balance < total:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient wallet balance")
            new_balance = round(balance - total, 2)
            guard = {"balance": {"$gte": total}}
            updates = {"balance": new_balance}

        else:
            symbol = data.symbol
            qty = round(data.quantity, 6)
            price = round(data.price, 4)
            total = round(qty * price, 2)

            positions = wallet.get("positions") or {}
            pos = positions.get(symbol) or {"quantity": 0.0, "avg_cost": 0.0, "realized_pnl": 0.0}
            held = float(pos["quantity"])
            avg_cost = float(pos["avg_cost"])
            realized = float(pos["realized_pnl"])

            if data.type == "buy":
                if balance < total:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient wallet balance")
                new_balance = round(balance - total, 2)
                new_qty = round(held + qty, 6)
                new_avg = round(((held * avg_cost) + (qty * price)) / new_qty, 6)
                guard = {"balance": {"$gte": total}}
                updates = {
                    "balance": new_balance,
                    f"positions.{symbol}": {"quantity": new_qty, "avg_cost": new_avg, "realized_pnl": round(realized, 2)},
                }

            elif data.type == "sell":
                if held < qty:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Insufficient {symbol} holdings (held: {held})",
                    )
                new_balance = round(balance + total, 2)
                new_qty = round(held - qty, 6)
                trade_pnl = (price - avg_cost) * qty
                guard = {f"positions.{symbol}.quantity": {"$gte": qty}}
                updates = {
                    "balance": new_balance,
                    f"positions.{symbol}": {
                        "quantity": new_qty,
                        "avg_cost": 0.0 if new_qty == 0 else avg_cost,
                        "realized_pnl": round(realized + trade_pnl, 2),
                    },
                }

        now = datetime.now(timezone.utc)
        version = wallet.get("version")
        version_filter = {"version": {"$exists": False}} if version is None else {"version": version}

        updated = await db.wallets.find_one_and_update(
            {"user_id": user_id, **version_filter, **guard},
            {"$set": {**updates, "updated_at": now}, "$inc": {"version": 1}},
            return_document=ReturnDocument.AFTER,
        )
        if updated is None:
            continue

        tx_doc = {
            "user_id": user_id,
            "type": data.type,
            "symbol": data.symbol,
            "amount": round(data.amount, 2) if data.amount is not None else None,
            "quantity": round(data.quantity, 6) if data.quantity is not None else None,
            "price": round(data.price, 4) if data.price is not None else None,
            "total": total,
            "balance_after": new_balance,
            "created_at": now,
        }
        result = await db.transactions.insert_one(tx_doc)
        return TransactionOut(id=str(result.inserted_id), **tx_doc)

    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Concurrent wallet update conflict, please retry")


def _parse_date_filter(value: str, is_end: bool = False) -> datetime:
    cleaned = value.strip()
    try:
        dt = datetime.fromisoformat(cleaned)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid date '{value}'. Use YYYY-MM-DD or ISO datetime.")
    if is_end and len(cleaned) == 10:
        dt = dt.replace(hour=23, minute=59, second=59, microsecond=999999)
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


async def list_transactions(
    db: AsyncIOMotorDatabase,
    user_id: str,
    page: int = 1,
    limit: int = 20,
    tx_type: str | None = None,
    symbol: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> TransactionListResponse:
    query: dict = {"user_id": user_id}
    if tx_type:
        query["type"] = tx_type
    if symbol:
        query["symbol"] = symbol.strip().upper()
    if start_date or end_date:
        query["created_at"] = {
            **({"$gte": _parse_date_filter(start_date)} if start_date else {}),
            **({"$lte": _parse_date_filter(end_date, is_end=True)} if end_date else {}),
        }

    total = await db.transactions.count_documents(query)
    docs = await db.transactions.find(query).sort("created_at", -1).skip((page - 1) * limit).limit(limit).to_list(length=limit)

    return TransactionListResponse(
        items=[TransactionOut(id=str(doc["_id"]), **doc) for doc in docs],
        total=total,
        page=page,
        limit=limit,
        pages=ceil(total / limit) if total else 0,
    )
