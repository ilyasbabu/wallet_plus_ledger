import asyncio

from tests.conftest import auth_headers


async def test_auth_required_and_auto_wallet(client):
    assert (await client.get("/wallet/balance")).status_code == 401
    assert (await client.post("/transactions", json={"type": "deposit", "amount": 100})).status_code == 401
    assert (await client.get("/pnl")).status_code == 401
    assert (await client.put("/prices/AAPL", json={"price": 150})).status_code == 401

    headers = await auth_headers(client)
    res = await client.get("/wallet/balance", headers=headers)
    assert res.status_code == 200
    assert res.json()["balance"] == 0.0


async def test_insufficient_balance_withdraw_and_buy(client):
    headers = await auth_headers(client)
    await client.post("/transactions", json={"type": "deposit", "amount": 500}, headers=headers)

    withdraw_fail = await client.post("/transactions", json={"type": "withdraw", "amount": 600}, headers=headers)
    assert withdraw_fail.status_code == 400

    buy_fail = await client.post(
        "/transactions",
        json={"type": "buy", "symbol": "AAPL", "quantity": 4, "price": 150},
        headers=headers,
    )
    assert buy_fail.status_code == 400

    balance = await client.get("/wallet/balance", headers=headers)
    assert balance.json()["balance"] == 500.0


async def test_cannot_sell_more_than_held(client):
    headers = await auth_headers(client)
    await client.post("/transactions", json={"type": "deposit", "amount": 1000}, headers=headers)

    # Selling unheld symbol
    res_unheld = await client.post(
        "/transactions",
        json={"type": "sell", "symbol": "MSFT", "quantity": 1, "price": 300},
        headers=headers,
    )
    assert res_unheld.status_code == 400

    await client.post(
        "/transactions",
        json={"type": "buy", "symbol": "AAPL", "quantity": 5, "price": 100},
        headers=headers,
    )
    res_excess = await client.post(
        "/transactions",
        json={"type": "sell", "symbol": "AAPL", "quantity": 6, "price": 110},
        headers=headers,
    )
    assert res_excess.status_code == 400
    assert (await client.get("/wallet/balance", headers=headers)).json()["balance"] == 500.0


async def test_concurrent_withdrawals_do_not_overdraw(client):
    headers = await auth_headers(client)
    await client.post("/transactions", json={"type": "deposit", "amount": 500}, headers=headers)

    r1, r2 = await asyncio.gather(
        client.post("/transactions", json={"type": "withdraw", "amount": 400}, headers=headers),
        client.post("/transactions", json={"type": "withdraw", "amount": 400}, headers=headers),
    )
    assert sorted([r1.status_code, r2.status_code]) == [201, 400]
    assert (await client.get("/wallet/balance", headers=headers)).json()["balance"] == 100.0
