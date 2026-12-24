import asyncio

from alembic import context

from src.app.core.database import Base, engine
from src.app.modules.attendance import models as _attendance  # noqa: F401
from src.app.modules.devices import models as _devices  # noqa: F401
from src.app.modules.employees import models as _employees  # noqa: F401


def skip_empty(_context, _revision, directives):
    options = context.config.cmd_opts
    if getattr(options, "autogenerate", False) and directives[0].upgrade_ops.is_empty():
        directives.clear()
        print("No model changes found, so no migration was created.")


def run(connection):
    context.configure(connection=connection, target_metadata=Base.metadata,
                      process_revision_directives=skip_empty)
    with context.begin_transaction():
        context.run_migrations()


async def main():
    async with engine.connect() as connection:
        await connection.run_sync(run)
    await engine.dispose()


asyncio.run(main())