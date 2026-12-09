import httpx
import pytest
from mongomock_motor import AsyncMongoMockClient

from app.db import get_db
from app.main import app


@pytest.fixture
async def client():
    mock_db = AsyncMongoMockClient()["test_wallet_ledger"]
    app.dependency_overrides[get_db] = lambda: mock_db

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac

    app.dependency_overrides.clear()


async def auth_headers(
    client: httpx.AsyncClient,
    name: str = "Trader User",
    email: str = "user@example.com",
    password: str = "password",
) -> dict[str, str]:
    reg = await client.post("/auth/register", json={"name": name, "email": email, "password": password})
    assert reg.status_code == 201
    login = await client.post("/auth/login", json={"email": email, "password": password})
    assert login.status_code == 200
    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
