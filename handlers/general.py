from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from services.user_service import record_interaction

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await record_interaction(update.effective_user, update.effective_chat)
    if update.effective_message:
        await update.effective_message.reply_text("Hi! Main KURO hoon.\n/help bhejo available commands dekhne ke liye.")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await record_interaction(update.effective_user, update.effective_chat)
    if update.effective_message:
        await update.effective_message.reply_text(
            "KURO commands:\n/start - Start KURO\n/help - Show commands\n"
            "/ping - Check bot status\n/id - Show Telegram IDs"
        )

async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await record_interaction(update.effective_user, update.effective_chat)
    if update.effective_message:
        await update.effective_message.reply_text("Pong! KURO online hai.")

async def show_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await record_interaction(update.effective_user, update.effective_chat)
    uid = update.effective_user.id if update.effective_user else "Unknown"
    cid = update.effective_chat.id if update.effective_chat else "Unknown"
    if update.effective_message:
        await update.effective_message.reply_text(f"User ID: {uid}\nChat ID: {cid}")

def register_general_handlers(app: Application):
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("ping", ping))
    app.add_handler(CommandHandler("id", show_id))
