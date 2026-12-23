import os

TEST_DB = os.getenv(
    "TEST_DATABASE_URL", "postgresql+asyncpg://adms:adms@localhost:5433/adms_test"
)
# Set before the app is imported
os.environ["DATABASE_URL"] = TEST_DB
os.environ["ADMIN_API_KEY"] = "test-admin-key-0123456789abcdef0123"
os.environ["DEVICE_ALLOWED_NETWORKS"] = "127.0.0.0/8"
os.environ["MAX_BODY_BYTES"] = "20000"

import httpx  # noqa: E402
import pytest  # noqa: E402
import pytest_asyncio  # noqa: E402

from src.app.core.database import Base, engine  # noqa: E402
from src.app.main import create_app  # noqa: E402


@pytest_asyncio.fixture
async def client():
    assert engine.url.database.endswith("_test"), "Refusing to wipe a non-test database"
    app = create_app()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    transport = httpx.ASGITransport(app=app, client=("127.0.0.1", 5000))
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
    await engine.dispose()


@pytest.fixture
def admin_headers():
    return {"X-API-Key": os.environ["ADMIN_API_KEY"]}


@pytest_asyncio.fixture
async def device(client, admin_headers):
    r = await client.post("/api/v1/devices", headers=admin_headers,
                          json={"serial_number": "CQZ7000001", "name": "Main gate"})
    assert r.status_code == 201, r.text
    return r.json()