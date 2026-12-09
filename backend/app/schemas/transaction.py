from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

TransactionType = Literal["deposit", "withdraw", "buy", "sell"]


class TransactionCreate(BaseModel):
    type: TransactionType
    amount: float | None = Field(default=None, gt=0)
    symbol: str | None = Field(default=None, min_length=1, max_length=12)
    quantity: float | None = Field(default=None, gt=0)
    price: float | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def validate_fields_by_type(self) -> "TransactionCreate":
        if self.type in ("deposit", "withdraw"):
            if self.amount is None:
                raise ValueError(f"amount is required for {self.type}")
            if any(v is not None for v in (self.symbol, self.quantity, self.price)):
                raise ValueError(f"symbol, quantity, and price are not valid for {self.type}")
            return self

        if not self.symbol or self.quantity is None or self.price is None:
            raise ValueError(f"symbol, quantity, and price are required for {self.type}")
        if self.amount is not None:
            raise ValueError(f"amount is not valid for {self.type}; use quantity and price")

        self.symbol = self.symbol.strip().upper()
        if not self.symbol:
            raise ValueError("symbol cannot be blank")
        return self

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {"type": "deposit", "amount": 5000.0},
                {"type": "buy", "symbol": "AAPL", "quantity": 10, "price": 185.5},
            ]
        }
    )


class TransactionOut(BaseModel):
    id: str
    type: TransactionType
    symbol: str | None = None
    amount: float | None = None
    quantity: float | None = None
    price: float | None = None
    total: float
    balance_after: float
    created_at: datetime


class TransactionListResponse(BaseModel):
    items: list[TransactionOut]
    total: int
    page: int
    limit: int
    pages: int
