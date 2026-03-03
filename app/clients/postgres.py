from contextlib import asynccontextmanager
from typing import AsyncGenerator

import asyncpg

from app.config import settings


@asynccontextmanager
async def get_pg_connection() -> AsyncGenerator[asyncpg.Connection, None]:
    connection: asyncpg.Connection = await asyncpg.connect(
        user=settings.postgres_user,
        password=settings.postgres_password,
        database=settings.postgres_db,
        host=settings.postgres_host,
        port=settings.postgres_port,
    )

    try:
        yield connection
    finally:
        await connection.close()
