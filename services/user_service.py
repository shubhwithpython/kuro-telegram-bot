import logging
from database import get_pool
logger = logging.getLogger(__name__)

async def record_interaction(user, chat):
    pool = get_pool()
    if pool is None:
        return
    try:
        async with pool.acquire() as conn:
            if user is not None:
                await conn.execute("""
                    INSERT INTO bot_users (telegram_user_id, username, first_name, last_name)
                    VALUES ($1, $2, $3, $4)
                    ON CONFLICT (telegram_user_id) DO UPDATE SET
                    username=EXCLUDED.username, first_name=EXCLUDED.first_name,
                    last_name=EXCLUDED.last_name, last_seen_at=NOW()
                """, user.id, user.username, user.first_name, user.last_name)
            if chat is not None and chat.type in ("group", "supergroup"):
                await conn.execute("""
                    INSERT INTO bot_groups (telegram_chat_id, title, chat_type)
                    VALUES ($1, $2, $3)
                    ON CONFLICT (telegram_chat_id) DO UPDATE SET
                    title=EXCLUDED.title, chat_type=EXCLUDED.chat_type, last_seen_at=NOW()
                """, chat.id, chat.title, chat.type)
    except Exception:
        logger.exception("Could not save interaction; command will continue.")
