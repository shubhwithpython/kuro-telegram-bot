async def create_tables(conn):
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
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS whispers (
            token TEXT PRIMARY KEY,
            chat_id BIGINT NOT NULL,
            sender_id BIGINT NOT NULL,
            sender_name TEXT NOT NULL,
            recipient_id BIGINT NOT NULL,
            recipient_name TEXT NOT NULL,
            message_text TEXT NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            expires_at TIMESTAMPTZ NOT NULL
        )
    """)
    await conn.execute("CREATE INDEX IF NOT EXISTS idx_whispers_expiry ON whispers (expires_at)")
