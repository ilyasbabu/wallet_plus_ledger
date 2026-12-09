from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PriceUpdate(BaseModel):
    price: float = Field(..., gt=0)

    model_config = ConfigDict(
        json_schema_extra={"examples": [{"price": 192.5}]}
    )


class PriceOut(BaseModel):
    symbol: str
    price: float
    updated_at: datetime


class SymbolPnL(BaseModel):
    symbol: str
    quantity_held: float
    avg_cost: float
    current_price: float | None = None
    realized_pnl: float
    unrealized_pnl: float


class PnLResponse(BaseModel):
    realized_pnl: float
    unrealized_pnl: float
    total_pnl: float
    symbols: list[SymbolPnL]

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "realized_pnl": 120.0,
                    "unrealized_pnl": 70.0,
                    "total_pnl": 190.0,
                    "symbols": [
                        {
                            "symbol": "AAPL",
                            "quantity_held": 10.0,
                            "avg_cost": 185.5,
                            "current_price": 192.5,
                            "realized_pnl": 120.0,
                            "unrealized_pnl": 70.0,
                        }
                    ],
                }
            ]
        }
    )
