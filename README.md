# KURO Telegram Bot

A starter Telegram bot written in Python using `python-telegram-bot`.

## Requirements
- Python 3.11 or newer
- A Telegram bot token from BotFather

## Run locally on Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env`, put your BotFather token after `BOT_TOKEN=`, then run:

```powershell
python bot.py
```

Never upload `.env` or share your bot token. The `.gitignore` file excludes `.env`.

## Deploy on Railway

1. Push these project files to your GitHub repository.
2. In Railway, create a project using that GitHub repository.
3. In the Railway service Variables, add `BOT_TOKEN` with your BotFather token as its value.
4. Set the Start Command to `python bot.py` if Railway does not detect it automatically.
5. Deploy and check the deployment logs for `KURO connected as @...`.

Run only one polling instance for this bot token at a time. Stop your local bot before running the Railway deployment.
