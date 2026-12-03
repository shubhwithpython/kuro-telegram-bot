import logging
from telegram import BotCommand
from telegram.ext import Application
from config import BOT_TOKEN
from database import init_db, close_db
from handlers import register_all_handlers

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

async def post_init(app: Application):
    await init_db()
    await app.bot.set_my_commands([
        BotCommand("start", "Start KURO"), BotCommand("help", "Show commands"),
        BotCommand("ping", "Check bot status"), BotCommand("id", "Show Telegram IDs")
    ])
    me = await app.bot.get_me()
    logger.info("KURO connected as @%s", me.username)

async def post_shutdown(app: Application):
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
