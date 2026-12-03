import asyncio
import logging
from telegram import BotCommand
from telegram.ext import Application
from config import BOT_TOKEN
from db import init_db, close_db
from handlers import register_all_handlers
from services.whisper_service import delete_expired_whispers

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)
_cleanup_task = None
_cleanup_stop = None


async def whisper_cleanup_loop():
    """Purge expired whisper rows every five minutes."""
    while not _cleanup_stop.is_set():
        try:
            await delete_expired_whispers()
        except Exception:
            logger.exception("Whisper expiry cleanup failed")
        try:
            await asyncio.wait_for(_cleanup_stop.wait(), timeout=300)
        except asyncio.TimeoutError:
            pass


async def post_init(app: Application):
    global _cleanup_task, _cleanup_stop
    await init_db()
    _cleanup_stop = asyncio.Event()
    _cleanup_task = asyncio.create_task(whisper_cleanup_loop())
    await app.bot.set_my_commands([
        BotCommand("start", "Start KURO"),
        BotCommand("help", "Show commands"),
        BotCommand("ping", "Check bot status"),
        BotCommand("id", "Show Telegram IDs"),
        BotCommand("whisper", "Send a private group whisper"),
    ])
    me = await app.bot.get_me()
    logger.info("KURO connected as @%s", me.username)


async def post_shutdown(app: Application):
    global _cleanup_task, _cleanup_stop
    if _cleanup_stop is not None:
        _cleanup_stop.set()
    if _cleanup_task is not None:
        await _cleanup_task
        _cleanup_task = None
    await close_db()


async def error_handler(update, context):
    logger.error("Unhandled update error", exc_info=context.error)


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN missing. Add it in Railway Variables.")
    app = (Application.builder().token(BOT_TOKEN).post_init(post_init)
           .post_shutdown(post_shutdown).build())
    register_all_handlers(app)
    app.add_error_handler(error_handler)
    app.run_polling()


if __name__ == "__main__":
    main()
