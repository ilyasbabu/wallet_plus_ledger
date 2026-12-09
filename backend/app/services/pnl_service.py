from datetime import datetime, timezone

from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.schemas.pnl import PnLResponse, PriceOut, SymbolPnL


async def upsert_price(db: AsyncIOMotorDatabase, symbol: str, price: float) -> PriceOut:
    sym = symbol.strip().upper()
    if not sym:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Symbol cannot be blank")

    now = datetime.now(timezone.utc)
    clean_price = round(price, 4)
    await db.prices.update_one(
        {"symbol": sym},
        {"$set": {"symbol": sym, "price": clean_price, "updated_at": now}},
        upsert=True,
    )
    return PriceOut(symbol=sym, price=clean_price, updated_at=now)


async def list_prices(db: AsyncIOMotorDatabase) -> list[PriceOut]:
    docs = await db.prices.find().sort("symbol", 1).to_list(length=500)
    return [PriceOut(**doc) for doc in docs]


async def get_pnl(db: AsyncIOMotorDatabase, user_id: str) -> PnLResponse:
    wallet = await db.wallets.find_one({"user_id": user_id})
    if not wallet:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Wallet not found")

    positions = wallet.get("positions") or {}
    if not positions:
        return PnLResponse(realized_pnl=0.0, unrealized_pnl=0.0, total_pnl=0.0, symbols=[])

    price_docs = await db.prices.find({"symbol": {"$in": list(positions.keys())}}).to_list(length=len(positions))
    price_map = {doc["symbol"]: float(doc["price"]) for doc in price_docs}

    breakdown: list[SymbolPnL] = []
    for symbol, pos in sorted(positions.items()):
        qty = float(pos["quantity"])
        avg_cost = float(pos["avg_cost"])
        realized = round(float(pos["realized_pnl"]), 2)
        current_price = price_map.get(symbol)
        unrealized = round((current_price - avg_cost) * qty, 2) if (qty > 0 and current_price is not None) else 0.0

        breakdown.append(
            SymbolPnL(
                symbol=symbol,
                quantity_held=qty,
                avg_cost=avg_cost,
                current_price=current_price,
                realized_pnl=realized,
                unrealized_pnl=unrealized,
            )
        )

    total_realized = round(sum(item.realized_pnl for item in breakdown), 2)
    total_unrealized = round(sum(item.unrealized_pnl for item in breakdown), 2)
    return PnLResponse(
        realized_pnl=total_realized,
        unrealized_pnl=total_unrealized,
        total_pnl=round(total_realized + total_unrealized, 2),
        symbols=breakdown,
    )
