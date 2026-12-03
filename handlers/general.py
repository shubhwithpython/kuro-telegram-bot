from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from services.user_service import record_interaction


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await record_interaction(update.effective_user, update.effective_chat)
    if update.effective_message:
        await update.effective_message.reply_text(
            "Hi! Main KURO hoon.\n/help bhejo available commands dekhne ke liye."
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await record_interaction(update.effective_user, update.effective_chat)
    if update.effective_message:
        await update.effective_message.reply_text(
            "KURO commands:\n"
            "/start - Start KURO\n"
            "/help - Show commands\n"
            "/ping - Check bot status\n"
            "/id - Show your Telegram IDs"
        )


async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await record_interaction(update.effective_user, update.effective_chat)
    if update.effective_message:
        await update.effective_message.reply_text("Pong! KURO online hai.")


async def show_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat = update.effective_chat
    await record_interaction(user, chat)

    if not update.effective_message:
        return

    if user is None or chat is None:
        await update.effective_message.reply_text("Telegram user/chat details nahi mil paaye.")
        return

    full_name = user.full_name
    username = f"@{user.username}" if user.username else "Not set"
    chat_type = chat.type.capitalize()

    if chat.type in ("group", "supergroup"):
        response = (
            f"🆔 IDs for {full_name}\n\n"
            f"User ID: `{user.id}`\n"
            f"Username: {username}\n\n"
            f"Group Chat ID: `{chat.id}`\n"
            f"Chat Type: {chat_type}"
        )
    else:
        response = (
            f"🆔 Your Telegram IDs\n\n"
            f"Name: {full_name}\n"
            f"Username: {username}\n"
            f"User ID: `{user.id}`\n"
            f"Private Chat ID: `{chat.id}`"
        )

    await update.effective_message.reply_text(response, parse_mode="Markdown")


def register_general_handlers(app: Application):
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("ping", ping))
    app.add_handler(CommandHandler("id", show_id))
