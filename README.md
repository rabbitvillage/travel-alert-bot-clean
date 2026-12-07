# travel-alert-bot

A small Telegram bot that watches the official US and Canadian travel advisories for Taiwan and
pushes a message when the advisory level changes. It also answers `/status` (or `/目前狀態`) with a
live report.

> Archived project (2026-12). Published as a cleaned, standalone copy.

## How it works

```
travel.state.gov ─┐
                  ├─ main.py ── auto_check() every CHECK_INTERVAL s ──> Telegram sendMessage
travel.gc.ca ─────┘     │
                        └─ handle_commands() long-polls getUpdates for /status
status.txt  <── last seen level per country (local, git-ignored)
```

- `auto_check()` fetches both pages, extracts the advisory level and compares it with `status.txt`.
  A change triggers a notification.
- `handle_commands()` polls Telegram every 2 s; only the user whose ID equals `TELEGRAM_CHAT_ID`
  may run `/status`.

## Installation

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install requests beautifulsoup4
cp .env.example .env   # then fill in the values
```

## Environment variables

| Name | Required | Description |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | yes* | Telegram bot token (`BOT_TOKEN` is also accepted) |
| `TELEGRAM_BOT_TOKEN_FILE` | no | File containing the token; defaults to `.telegram_bot_token` next to `main.py` (*used when the token variable is empty) |
| `TELEGRAM_CHAT_ID` | yes | Chat / user ID that receives alerts and may run `/status` |
| `CHECK_INTERVAL` | no | Seconds between automatic checks (default `3600`) |
| `APP_DIR` | no | Docker Compose only: host directory mounted as `/app` (default: current directory) |

## Run

Directly:

```bash
set -a; . ./.env; set +a
python main.py
```

With Docker Compose (reads `.env`):

```bash
docker compose up -d
```

## License

MIT, see [LICENSE](LICENSE).

---

## 繁體中文說明

這是一個 Telegram 旅遊警示機器人：定期抓取美國國務院與加拿大政府對台灣的旅遊警示等級，等級改變時推播通知；
也可以用 `/status` 或 `/目前狀態` 查詢即時狀態（只有 `TELEGRAM_CHAT_ID` 本人可以查）。

安裝：`pip install requests beautifulsoup4`，複製 `.env.example` 為 `.env` 填入 Bot token 與 chat id，
執行 `python main.py`，或用 `docker compose up -d`。上次看到的等級存在本機 `status.txt`（不進版控）。

授權：MIT。
