async def create_tables(conn):
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS bot_users (
            telegram_user_id BIGINT PRIMARY KEY, username TEXT, first_name TEXT,
            last_name TEXT, first_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            last_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS bot_groups (
            telegram_chat_id BIGINT PRIMARY KEY, title TEXT, chat_type TEXT NOT NULL,
            first_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            last_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
