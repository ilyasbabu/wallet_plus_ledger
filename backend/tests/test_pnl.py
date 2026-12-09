from tests.conftest import auth_headers


async def test_weighted_average_cost_and_pnl(client):
    headers = await auth_headers(client)
    await client.post("/transactions", json={"type": "deposit", "amount": 5000}, headers=headers)

    # Buy 10 @ 100, then 10 @ 200 -> avg_cost = 150
    await client.post(
        "/transactions",
        json={"type": "buy", "symbol": "AAPL", "quantity": 10, "price": 100},
        headers=headers,
    )
    await client.post(
        "/transactions",
        json={"type": "buy", "symbol": "AAPL", "quantity": 10, "price": 200},
        headers=headers,
    )
    # Sell 5 @ 180 -> realized = (180 - 150) * 5 = 150, remaining = 15
    await client.post(
        "/transactions",
        json={"type": "sell", "symbol": "AAPL", "quantity": 5, "price": 180},
        headers=headers,
    )
    # Current price 210 -> unrealized = (210 - 150) * 15 = 900
    price_res = await client.put("/prices/aapl", json={"price": 210}, headers=headers)
    assert price_res.status_code == 200
    assert price_res.json()["symbol"] == "AAPL"

    pnl_res = await client.get("/pnl", headers=headers)
    assert pnl_res.status_code == 200
    data = pnl_res.json()
    assert data["realized_pnl"] == 150.0
    assert data["unrealized_pnl"] == 900.0
    assert data["total_pnl"] == 1050.0
    assert len(data["symbols"]) == 1
    assert data["symbols"][0]["avg_cost"] == 150.0
    assert data["symbols"][0]["quantity_held"] == 15.0


async def test_full_exit_resets_avg_cost_keeps_realized_pnl(client):
    headers = await auth_headers(client)
    await client.post("/transactions", json={"type": "deposit", "amount": 2000}, headers=headers)
    await client.post(
        "/transactions",
        json={"type": "buy", "symbol": "TSLA", "quantity": 4, "price": 250},
        headers=headers,
    )
    await client.post(
        "/transactions",
        json={"type": "sell", "symbol": "TSLA", "quantity": 4, "price": 200},
        headers=headers,
    )
    await client.put("/prices/TSLA", json={"price": 300}, headers=headers)

    data = (await client.get("/pnl", headers=headers)).json()
    assert data["realized_pnl"] == -200.0
    assert data["unrealized_pnl"] == 0.0
    assert data["total_pnl"] == -200.0
    assert data["symbols"][0]["quantity_held"] == 0.0
    assert data["symbols"][0]["avg_cost"] == 0.0


async def test_pnl_without_price_and_tx_filters(client):
    headers = await auth_headers(client)
    await client.post("/transactions", json={"type": "deposit", "amount": 3000}, headers=headers)
    await client.post(
        "/transactions",
        json={"type": "buy", "symbol": "NVDA", "quantity": 2, "price": 500},
        headers=headers,
    )
    await client.post(
        "/transactions",
        json={"type": "buy", "symbol": "AAPL", "quantity": 5, "price": 100},
        headers=headers,
    )

    pnl = (await client.get("/pnl", headers=headers)).json()
    assert pnl["unrealized_pnl"] == 0.0
    assert all(item["current_price"] is None for item in pnl["symbols"])

    filtered = (await client.get("/transactions?type=buy&symbol=nvda&page=1&limit=5", headers=headers)).json()
    assert filtered["total"] == 1
    assert filtered["items"][0]["symbol"] == "NVDA"

    paginated = (await client.get("/transactions?page=1&limit=2", headers=headers)).json()
    assert paginated["total"] == 3
    assert paginated["pages"] == 2
    assert len(paginated["items"]) == 2
