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
            "/id - Show Telegram User ID and Chat ID\n"
            "/whisper - Send a private group whisper (reply to a user first)"
        )


async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await record_interaction(update.effective_user, update.effective_chat)
    if update.effective_message:
        await update.effective_message.reply_text("Pong! KURO online hai.")


async def show_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Record the person who actually invoked the command, not the replied-to user.
    await record_interaction(update.effective_user, update.effective_chat)

    message = update.effective_message
    chat = update.effective_chat
    if message is None or chat is None:
        return

    # If /id is sent as a reply, show the replied user's permanent Telegram ID.
    replied_message = message.reply_to_message
    if replied_message and replied_message.from_user:
        target_user = replied_message.from_user
        target_label = target_user.full_name
        target_username = f"@{target_user.username}" if target_user.username else "Not set"
        target_user_id = target_user.id
        heading = f"🆔 Telegram ID for {target_label}"
    else:
        target_user = update.effective_user
        if target_user is None:
            await message.reply_text("Telegram user details nahi mil paaye.")
            return
        target_username = f"@{target_user.username}" if target_user.username else "Not set"
        target_user_id = target_user.id
        heading = "🆔 Your Telegram ID"

    chat_type = str(chat.type).capitalize()
    if chat.type in ("group", "supergroup"):
        chat_label = "Group Chat ID"
    elif chat.type == "channel":
        chat_label = "Channel Chat ID"
    else:
        chat_label = "Private Chat ID"

    response = (
        f"{heading}\n\n"
        f"User ID: `{target_user_id}`\n"
        f"Username: {target_username}\n\n"
        f"{chat_label}: `{chat.id}`\n"
        f"Chat Type: {chat_type}"
    )
    await message.reply_text(response, parse_mode="Markdown")


def register_general_handlers(app: Application):
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("ping", ping))
    app.add_handler(CommandHandler("id", show_id))
