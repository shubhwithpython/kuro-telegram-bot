# KURO

Modular Python Telegram bot with PostgreSQL-backed user tracking and secure inline whispers.

## Whisper

In a group, type `@KuroManagementBot @username secret message` and select the KURO result. The recipient must previously have interacted with KURO so their username and Telegram ID are in the database. Only that recipient can open the button. Whispers expire after 7 days.

Long whispers are delivered by private message, so the recipient must have started KURO in a private chat.

## Railway

Keep the existing `BOT_TOKEN` and `DATABASE_URL` variables unchanged. Do not commit secrets or `.env`.
