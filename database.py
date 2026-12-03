import logging
import asyncpg
from config import DATABASE_URL
from database.schema import create_tables

logger = logging.getLogger(__name__)
_pool = None

def get_pool():
    return _pool

async def init_db():
    global _pool
    if not DATABASE_URL:
        logger.warning("DATABASE_URL missing; DB features disabled.")
        return
    if _pool is not None:
        return
    dsn = DATABASE_URL
    if dsn.startswith("postgres://"):
        dsn = "postgresql://" + dsn[len("postgres://"):]
    try:
        _pool = await asyncpg.create_pool(
            dsn=dsn, min_size=1, max_size=5, command_timeout=20,
            ssl="require" if "localhost" not in dsn and "127.0.0.1" not in dsn else None
        )
        async with _pool.acquire() as conn:
            await create_tables(conn)
        logger.info("PostgreSQL initialized.")
    except Exception:
        logger.exception("DB unavailable; KURO will continue without DB.")
        if _pool is not None:
            await _pool.close()
            _pool = None

async def close_db():
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None
