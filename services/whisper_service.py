"""PostgreSQL storage for private KURO whispers."""
import secrets
from datetime import timedelta

from db import get_pool

WHISPER_TTL = timedelta(days=7)


async def create_whisper(chat_id, sender_id, sender_name, recipient_id,
                         recipient_name, message_text):
    pool = get_pool()
    if pool is None:
        return None

    token = secrets.token_urlsafe(18)
    async with pool.acquire() as conn:
        await conn.execute("DELETE FROM whispers WHERE expires_at <= NOW()")
        await conn.execute("""
            INSERT INTO whispers (
                token, chat_id, sender_id, sender_name,
                recipient_id, recipient_name, message_text, expires_at
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, NOW() + INTERVAL '7 days')
        """, token, chat_id, sender_id, sender_name,
             recipient_id, recipient_name, message_text)
    return token


async def get_whisper(token):
    pool = get_pool()
    if pool is None:
        return None
    async with pool.acquire() as conn:
        row = await conn.fetchrow("""
            SELECT token, chat_id, sender_id, sender_name, recipient_id,
                   recipient_name, message_text, expires_at
            FROM whispers
            WHERE token = $1 AND expires_at > NOW()
        """, token)
        await conn.execute(
            "DELETE FROM whispers WHERE token = $1 AND expires_at <= NOW()", token
        )
    return dict(row) if row else None


async def delete_expired_whispers():
    pool = get_pool()
    if pool is None:
        return 0
    async with pool.acquire() as conn:
        result = await conn.execute("DELETE FROM whispers WHERE expires_at <= NOW()")
    try:
        return int(result.rsplit(" ", 1)[-1])
    except (ValueError, IndexError):
        return 0


async def find_user_by_username(username):
    """Find a previously recorded KURO user by Telegram username."""
    pool = get_pool()
    if pool is None:
        return None
    clean = username.lstrip("@").strip()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT telegram_user_id, username, first_name, last_name "
            "FROM bot_users WHERE LOWER(username) = LOWER($1) "
            "ORDER BY last_seen_at DESC LIMIT 1",
            clean,
        )
    return dict(row) if row else None
