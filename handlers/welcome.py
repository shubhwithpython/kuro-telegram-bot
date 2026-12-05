
from html import escape

from telegram import Update
from telegram.ext import (
    Application,
    ContextTypes,
    MessageHandler,
    filters,
)


async def welcome_or_goodbye(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    message = update.effective_message
    chat = update.effective_chat

    if message is None or chat is None:
        return

    # Welcome new members
    if message.new_chat_members:
        for user in message.new_chat_members:
            if user.is_bot:
                continue

            mention = user.mention_html()
            group_name = escape(chat.title or "this group")

            text = (
                f"👋 Welcome {mention}!\n\n"
                f"Welcome to <b>{group_name}</b>!\n"
                "We are glad to have you here. 🎉"
            )

            await message.reply_text(
                text,
                parse_mode="HTML",
            )

    # Goodbye when a member leaves
    elif message.left_chat_member:
        user = message.left_chat_member

        if user.is_bot:
            return

        name = escape(user.full_name)
        group_name = escape(chat.title or "this group")

        text = (
            f"👋 <b>{name}</b> has left <b>{group_name}</b>.\n"
            "We hope to see you again!"
        )

        await message.reply_text(
            text,
            parse_mode="HTML",
        )


def register_welcome_handlers(app: Application):
    app.add_handler(
        MessageHandler(
            filters.StatusUpdate.NEW_CHAT_MEMBERS
            | filters.StatusUpdate.LEFT_CHAT_MEMBER,
            welcome_or_goodbye,
        )
    )
