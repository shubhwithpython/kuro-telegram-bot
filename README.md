# KURO
Modular Python Telegram bot foundation.

- `bot.py`: startup/shutdown and central registration
- `config.py`: environment variables
- `database.py`, `database/schema.py`: PostgreSQL connection and schema
- `handlers/`: one module per Telegram feature
- `services/`: reusable business logic and database operations

Currently active: `/start`, `/help`, `/ping`, `/id`, plus PostgreSQL user/group
tracking when the database is available.

Admin, moderation, welcome, Whisper and utility files are prepared as separate
entry points, but those features are not implemented or enabled yet.

## Railway
Upload this folder's contents to the existing GitHub KURO repository.
Keep the existing Railway `BOT_TOKEN` and `DATABASE_URL` variables unchanged.
Do not commit secrets or `.env`.
