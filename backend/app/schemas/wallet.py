from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict


class WalletBalanceResponse(BaseModel):
    user_id: str
    balance: float
    updated_at: datetime

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "user_id": "user_id_string",
                    "balance": 10000.0,
                    "updated_at": datetime.now(timezone.utc),
                }
            ]
        }
    )
