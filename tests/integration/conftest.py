import httpx
import pytest_asyncio

from src.app.core.database import Base, engine
from src.app.main import create_app

ADMIN = {"X-API-Key": "test-admin-key-0123456789abcdef0123"}
SN = "CQZ7000001"


@pytest_asyncio.fixture
async def client():
    assert engine.url.database.endswith("_test"), "Refusing to wipe a non-test database"
    app = create_app()  # fresh app = fresh rate limiter
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    transport = httpx.ASGITransport(app=app, client=("127.0.0.1", 5000))
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
    await engine.dispose()


@pytest_asyncio.fixture
async def device(client):
    r = await client.post("/api/v1/devices", headers=ADMIN,
                          json={"serial_number": SN, "name": "Main gate"})
    assert r.status_code == 201, r.text
    return r.json()