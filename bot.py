import logging
from telegram import Update, BotCommand
from telegram.ext import Application, CommandHandler, ContextTypes
from config import BOT_TOKEN

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Hi! Main KURO hoon.\n/help bhejo available commands dekhne ke liye."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "KURO commands:\n"
        "/start - Start the bot\n"
        "/help - Show commands\n"
        "/ping - Check whether KURO is online\n"
        "/id - Show chat and user IDs"
    )


async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Pong! KURO online hai.")


async def show_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id if update.effective_user else "Unknown"
    chat_id = update.effective_chat.id if update.effective_chat else "Unknown"
    await update.message.reply_text(f"User ID: {user_id}\nChat ID: {chat_id}")


async def post_init(application: Application) -> None:
    await application.bot.set_my_commands([
        BotCommand("start", "Start KURO"),
        BotCommand("help", "Show help"),
        BotCommand("ping", "Check bot status"),
        BotCommand("id", "Show chat and user IDs"),
    ])
    me = await application.bot.get_me()
    logger.info("KURO connected as @%s", me.username)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.exception("An error occurred while handling an update:", exc_info=context.error)


def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing. Add it to your environment variables.")
    application = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .build()
    )
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("ping", ping))
    application.add_handler(CommandHandler("id", show_id))
    application.add_error_handler(error_handler)
    application.run_polling()


if __name__ == "__main__":
    main()
