import logging
import asyncpg
from config import DATABASE_URL

logger = logging.getLogger(__name__)
_pool = None


async def create_tables(conn):
    """Create the database tables required by KURO."""
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS bot_users (
            telegram_user_id BIGINT PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            last_name TEXT,
            first_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            last_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS bot_groups (
            telegram_chat_id BIGINT PRIMARY KEY,
            title TEXT,
            chat_type TEXT NOT NULL,
            first_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            last_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)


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
            dsn=dsn,
            min_size=1,
            max_size=5,
            command_timeout=20,
            ssl="require" if "localhost" not in dsn and "127.0.0.1" not in dsn else None,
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
