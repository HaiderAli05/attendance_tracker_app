import asyncio

from alembic import context

from src.app.core.database import Base, engine
from src.app.modules.attendance import models as _attendance  # noqa: F401
from src.app.modules.devices import models as _devices  # noqa: F401


def run(connection):
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()


async def main():
    async with engine.connect() as connection:
        await connection.run_sync(run)
    await engine.dispose()


asyncio.run(main())