import asyncio

from app.db import close_db, connect_db, get_db
from app.schemas.auth import RegisterRequest
from app.schemas.transaction import TransactionCreate
from app.services.auth_service import register_user
from app.services.pnl_service import upsert_price
from app.services.transaction_service import create_transaction

EMAIL = "user@example.com"
PASSWORD = "password123"
NAME = "User Name"


async def seed() -> None:
    await connect_db()
    try:
        db = get_db()
        existing = await db.users.find_one({"email": EMAIL})
        if existing:
            print(f"User already exists: {EMAIL} / {PASSWORD}")
            return

        user = await register_user(
            db,
            RegisterRequest(name=NAME, email=EMAIL, password=PASSWORD),
        )
        print(f"Account created: {EMAIL} / {PASSWORD}")

        sample_txs = [
            TransactionCreate(type="deposit", amount=10000.0),
            TransactionCreate(type="buy", symbol="AAPL", quantity=10, price=150.0),
            TransactionCreate(type="buy", symbol="AAPL", quantity=5, price=180.0),
            TransactionCreate(type="sell", symbol="AAPL", quantity=3, price=175.0),
            TransactionCreate(type="buy", symbol="NVDA", quantity=4, price=120.0),
            TransactionCreate(type="buy", symbol="TSLA", quantity=2, price=250.0),
        ]
        for tx in sample_txs:
            await create_transaction(db, user.id, tx)
            print(f"Transaction created: {tx.type} {tx.symbol} {tx.quantity} {tx.price}")

        sample_prices = {"AAPL": 190.0, "NVDA": 135.0, "TSLA": 220.0}
        for symbol, price in sample_prices.items():
            await upsert_price(db, symbol, price)
            print(f"Price updated: {symbol} {price}")

        
    finally:
        await close_db()


if __name__ == "__main__":
    asyncio.run(seed())
