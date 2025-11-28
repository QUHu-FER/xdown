# XDown Telegram Bot

Telegram bot that enforces channel subscriptions and lets users download media from X (Twitter). Built with `python-telegram-bot` v20 and `yt-dlp`/custom scraping for reliable media downloads.

## Features

- ✅ Multi-channel subscription enforcement with live membership checks.
- 📥 Download videos, photos, and GIFs from X/Twitter posts.
- 🔄 Auto-reload on code changes (watchdog) and auto-restart on crash.
- 🔐 Admin-only commands (`/din`) protected by username + password.
- 📣 Admin tools: add/remove promo channels, broadcast messages, list promotions.
- 🗂 User tracking (persisted in `users.txt`).

## Requirements

- Python 3.10+
- Dependencies listed in `requirements.txt`:
  ```bash
  pip install -r requirements.txt
  ```

## Configuration

Update `config.py` with your bot token and admin settings:
```python
BOT_TOKEN = "<telegram-bot-token>"
ADMIN_USERNAME = "Quhufs"
ADMIN_PASSWORD = "dinero2591"
DEFAULT_CHANNEL = "dinero_555"
DEFAULT_CHANNEL_URL = "t.me/dinero_555"
```

## Running the Bot

```powershell
cd "d:\bot tele ku"
python main.py
```

The bot will print status logs, automatically restart on errors, and reload when Python files change.

## Admin Workflow

1. `/din` → enter password to unlock admin menu.
2. `/promosi` → add new mandatory channel/group (link format `https://t.me/<channel>`).
3. `/listpromosi` → view enforced channel list.
4. `/delpromosi <index>` → remove a channel from the list.
5. `/broadcast` (optionally reply to a media message) → send broadcast to all tracked users.

## User Flow

1. User hits `/start` → sees subscription buttons with status icons.
2. User subscribes to all listed channels (required + newly promoted ones).
3. User sends any valid X/Twitter link → bot verifies membership in real time.
4. If all channels are subscribed → bot downloads and returns the media.

## Project Structure

```
main.py
config.py
database.py
handlers/
  start.py
  download.py
  admin.py
utils/
  subscription.py
  downloader.py
requirements.txt
users.txt
```

## Notes

- Downloaded media are stored in temporary files and deleted after sending.
- `data.json` persists channel list and admin authentication flags.
- Ensure the bot has permission to read channel members (it must be added as admin if the channel hides member lists).

## Deployment

To run as a service, consider using `pm2` (Node), `systemd` (Linux), or Windows Task Scheduler.

For Docker deployment, wrap `main.py` in a container and mount the working directory for persistence.
