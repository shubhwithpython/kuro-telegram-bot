"""Group whispers: reply to a user's message with /whisper <secret text>."""
import logging
from html import escape

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ChatType
from telegram.error import Forbidden, TelegramError
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

from services.whisper_service import create_whisper, get_whisper

logger = logging.getLogger(__name__)
CALLBACK_PREFIX = "kuro_whisper:"


async def whisper_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message
    sender = update.effective_user
    chat = update.effective_chat

    if message is None or sender is None or chat is None:
        return
    if chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
        await message.reply_text("Whisper sirf groups mein use kar sakte ho.")
        return
    if message.reply_to_message is None or message.reply_to_message.from_user is None:
        await message.reply_text(
            "Pehle jis user ko whisper bhejna hai uske message par Reply karo, "
            "phir bhejo: /whisper your secret message"
        )
        return

    recipient = message.reply_to_message.from_user
    if recipient.is_bot:
        await message.reply_text("Bots ko Whisper nahi bhej sakte.")
        return
    if recipient.id == sender.id:
        await message.reply_text("Khud ko Whisper bhejne ki zaroorat nahi 🙂")
        return
    if not context.args:
        await message.reply_text("Message missing hai. Use: /whisper your secret message")
        return

    secret_text = " ".join(context.args).strip()
    if not secret_text:
        await message.reply_text("Secret message empty nahi ho sakta.")
        return
    if len(secret_text) > 3500:
        await message.reply_text("Whisper 3500 characters se chhota rakho.")
        return

    # The command itself contains the secret. Delete it before creating any
    # public group message. KURO must be an admin with Delete messages rights.
    try:
        await context.bot.delete_message(chat_id=chat.id, message_id=message.message_id)
    except TelegramError:
        logger.warning("Could not delete /whisper command from chat %s", chat.id)
        await context.bot.send_message(
            chat_id=chat.id,
            text=(
                "🔒 Whisper send nahi hua. KURO command delete nahi kar paaya, "
                "isliye secret group mein visible ho sakta hai. Admin se KURO ko "
                "Delete messages permission dilwao, aur apna command manually delete karo."
            ),
        )
        return

    token = await create_whisper(
        chat_id=chat.id,
        sender_id=sender.id,
        sender_name=sender.full_name,
        recipient_id=recipient.id,
        recipient_name=recipient.full_name,
        message_text=secret_text,
    )
    if token is None:
        await context.bot.send_message(
            chat_id=chat.id,
            text="Whisper database abhi available nahi hai. Secret command delete ho gaya, lekin message save nahi hua.",
        )
        return

    target_label = (
        f"@{escape(recipient.username)}" if recipient.username
        else escape(recipient.full_name)
    )
    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton("👁️ Read Message", callback_data=CALLBACK_PREFIX + token)
    ]])
    try:
        await context.bot.send_message(
            chat_id=chat.id,
            text=(
                f"🔒 This message is for {target_label}\n"
                f"Sent by {escape(sender.full_name)} via KURO\n\n"
                "Only the intended recipient can read this whisper. It expires in 7 days."
            ),
            reply_markup=keyboard,
            parse_mode="HTML",
        )
    except TelegramError:
        logger.exception("Whisper saved but group wrapper could not be posted")
        await context.bot.send_message(
            chat_id=chat.id,
            text="Whisper save ho gaya, lekin group message post nahi ho paaya. Admin se KURO ki permissions check karwao.",
        )


async def read_whisper(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query is None or query.from_user is None:
        return

    data = query.data or ""
    if not data.startswith(CALLBACK_PREFIX):
        return

    token = data[len(CALLBACK_PREFIX):]
    whisper = await get_whisper(token)
    if whisper is None:
        await query.answer("Ye whisper expire ho chuka hai ya available nahi hai.", show_alert=True)
        return

    # A copied/forwarded button cannot be used from another chat.
    origin_chat = query.message.chat.id if query.message else None
    if origin_chat != whisper["chat_id"]:
        await query.answer("Ye whisper original group mein hi open hoga.", show_alert=True)
        return

    if query.from_user.id != whisper["recipient_id"]:
        await query.answer("Not for you silly 🙃", show_alert=True)
        return

    sender_line = f"Sent by {whisper['sender_name']} via KURO"
    secret = whisper["message_text"]
    popup_text = f"{sender_line}\n\n{secret}"

    # Telegram callback alerts support at most 200 characters. Longer secrets
    # are sent only to the intended recipient's private chat.
    if len(popup_text) <= 190:
        await query.answer(popup_text, show_alert=True)
        return

    try:
        await context.bot.send_message(
            chat_id=query.from_user.id,
            text=f"🔐 KURO Whisper\n{sender_line}\n\n{secret}",
        )
        await query.answer("Whisper aapke private chat mein bhej diya hai.", show_alert=True)
    except Forbidden:
        bot_info = await context.bot.get_me()
        start_link = f"https://t.me/{bot_info.username}?start=whisper"
        await query.answer(
            f"Long whisper ke liye pehle bot ko private mein Start karo: {start_link}",
            show_alert=True,
        )
    except TelegramError:
        logger.exception("Could not deliver whisper privately")
        await query.answer(
            "Private message deliver nahi hua. Bot ko DM mein Start karke dobara button dabao.",
            show_alert=True,
        )


def register_whisper_handlers(app: Application):
    app.add_handler(CommandHandler("whisper", whisper_command))
    app.add_handler(CallbackQueryHandler(read_whisper, pattern=r"^kuro_whisper:"))
