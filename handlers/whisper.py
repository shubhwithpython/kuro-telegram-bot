"""KURO inline whispers. Usage: @KuroManagementBot @username secret text"""
import logging
from html import escape

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQueryResultArticle,
    InputTextMessageContent,
    Update,
)
from telegram.constants import ChatType, ParseMode
from telegram.error import Forbidden, TelegramError
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    InlineQueryHandler,
    ContextTypes,
)

from services.whisper_service import create_whisper, find_user_by_username, get_whisper

logger = logging.getLogger(__name__)
CALLBACK_PREFIX = "kuro_whisper:"


async def inline_whisper(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.inline_query
    if query is None:
        return

    raw = (query.query or "").strip()
    parts = raw.split(maxsplit=1)

    # Never log the secret text itself.
    logger.info(
        "KURO whisper inline query received: query_id=%s chat_type=%s has_text=%s",
        query.id,
        query.chat_type,
        len(parts) >= 2,
    )

    if len(parts) < 2 or not parts[0].startswith("@"):
        logger.info("KURO whisper stopped: expected @username followed by message")
        await query.answer([], cache_time=1, is_personal=True)
        return

    if query.chat_type is not None and query.chat_type not in (
        ChatType.GROUP,
        ChatType.SUPERGROUP,
    ):
        logger.info("KURO whisper stopped: unsupported chat_type=%s", query.chat_type)
        await query.answer([], cache_time=1, is_personal=True)
        return

    username = parts[0][1:].strip()
    secret_text = parts[1].strip()

    if not username or not secret_text or len(secret_text) > 3500:
        logger.info(
            "KURO whisper stopped: invalid input username_present=%s text_present=%s text_length=%s",
            bool(username),
            bool(secret_text),
            len(secret_text),
        )
        await query.answer([], cache_time=1, is_personal=True)
        return

    sender = query.from_user

    try:
        recipient = await find_user_by_username(username)
    except Exception:
        logger.exception("KURO whisper failed during recipient lookup for username=%s", username)
        await query.answer([], cache_time=1, is_personal=True)
        return

    if recipient is None:
        logger.warning(
            "KURO whisper stopped: recipient username=%s not found in bot_users",
            username,
        )
        await query.answer([], cache_time=1, is_personal=True)
        return

    if recipient["telegram_user_id"] == sender.id:
        logger.info("KURO whisper stopped: sender tried to whisper themselves")
        await query.answer([], cache_time=1, is_personal=True)
        return

    try:
        token = await create_whisper(
            chat_id=0,
            sender_id=sender.id,
            sender_name=sender.full_name,
            recipient_id=recipient["telegram_user_id"],
            recipient_name=(recipient.get("first_name") or username),
            message_text=secret_text,
        )
    except Exception:
        logger.exception("KURO whisper failed while saving whisper for username=%s", username)
        await query.answer([], cache_time=1, is_personal=True)
        return

    if token is None:
        logger.error(
            "KURO whisper stopped: create_whisper returned None for username=%s",
            username,
        )
        await query.answer([], cache_time=1, is_personal=True)
        return

    recipient_label = "@" + escape(username)
    wrapper = (
        f"🔒 <b>Whisper for {recipient_label}</b>\n"
        f"<i>Only they can read the content.</i>\n\n"
        f"Sent by {escape(sender.full_name)} via KURO\n"
        "This whisper expires in 7 days."
    )
    keyboard = InlineKeyboardMarkup(
        [[InlineKeyboardButton("👁️ Read content", callback_data=CALLBACK_PREFIX + token)]]
    )
    result = InlineQueryResultArticle(
        id=token,
        title=f"🔒 Whisper for @{username}",
        description="Only the intended recipient can read the content",
        input_message_content=InputTextMessageContent(
            wrapper,
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True,
        ),
        reply_markup=keyboard,
    )

    try:
        await query.answer([result], cache_time=0, is_personal=True)
        logger.info("KURO whisper inline result sent successfully for username=%s", username)
    except TelegramError:
        logger.exception("KURO whisper failed while answering inline query")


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
        await query.answer(
            "Ye whisper expire ho chuka hai ya available nahi hai.",
            show_alert=True,
        )
        return

    if query.from_user.id != whisper["recipient_id"]:
        await query.answer("Not for you silly 🙃", show_alert=True)
        return

    sender_line = f"Sent by {whisper['sender_name']} via KURO"
    popup_text = f"{sender_line}\n\n{whisper['message_text']}"
    if len(popup_text) <= 190:
        await query.answer(popup_text, show_alert=True)
        return

    try:
        await context.bot.send_message(
            chat_id=query.from_user.id,
            text=f"🔐 KURO Whisper\n{sender_line}\n\n{whisper['message_text']}",
        )
        await query.answer(
            "Whisper aapke private chat mein bhej diya hai.",
            show_alert=True,
        )
    except Forbidden:
        me = await context.bot.get_me()
        await query.answer(
            f"Long whisper ke liye pehle bot ko private mein Start karo: "
            f"https://t.me/{me.username}?start=whisper",
            show_alert=True,
        )
    except TelegramError:
        logger.exception("Could not deliver whisper privately")
        await query.answer(
            "Private message deliver nahi hua. Bot ko DM mein Start karke dobara try karo.",
            show_alert=True,
        )


def register_whisper_handlers(app: Application):
    app.add_handler(InlineQueryHandler(inline_whisper))
    app.add_handler(
        CallbackQueryHandler(read_whisper, pattern=r"^kuro_whisper:")
    )
