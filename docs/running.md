# Running the bot

Setup, configuration and your data. Back to the [README](../README.md).

The bot runs on this Mac: it polls Telegram, calls the local `claude` CLI, and stores
everything in `data/bot.db`. There is no server.

## Start, stop, update

```sh
tmux new -s jpbot                          # first time; later: tmux attach -t jpbot
caffeinate -is uv run python -m bot.main   # start (caffeinate keeps the Mac awake on power)
```

- **Stop:** `Ctrl-c` in the tmux window. **Leave it running:** detach with `Ctrl-b d`.
- **After pulling or merging code:** stop and start again. The running bot keeps the old code.
- **Is it running?** `pgrep -fl bot.main`
- **Sleep:** with the lid closed the Mac sleeps anyway, unless it has power and an external
  display (or `sudo pmset -a disablesleep 1`, undo with `0`). A sleeping Mac sends no
  lessons; the 08:00 job doesn't catch up later, so send `/today`.

## First-time setup

1. **Create the bot:** in Telegram, message [@BotFather](https://t.me/BotFather) → `/newbot`
   → copy the token.
2. **Configure:** `cp .env.example .env` and set `TELEGRAM_BOT_TOKEN`.
3. **Install:** `uv sync` (needs `uv`: `brew install uv`).
4. **Voice:** needs `ffmpeg` (`brew install ffmpeg`) and an Apple Silicon Mac. The Whisper
   model (~1.6 GB) downloads on the first voice reply. Sentence audio uses the built-in
   Japanese voice Kyoko; without `say` or `ffmpeg` the bot sends sentences as text.
5. **Claude CLI:** `claude` must be installed and logged in. It uses your Claude
   subscription, not a paid API key.
6. **Find your user ID:** start the bot, send `/start`, put the ID it replies with in `.env`
   as `ALLOWED_USER_ID`, and restart. Until then only `/start` works. Everyone except
   this ID is ignored.

## Configuration (`.env`)

| Variable | Default | Meaning |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | — | From @BotFather |
| `ALLOWED_USER_ID` | — | Your numeric Telegram ID |
| `DAILY_TIME` | `08:00` | Daily lesson time (24 h) |
| `TZ` | `Asia/Kuala_Lumpur` | Time zone for `DAILY_TIME` and "today" |
| `IDLE_TIMEOUT_MIN` | `120` | Minutes without a translation answer before pausing |
| `CLAUDE_MODEL_LESSON` | `sonnet` | Model for lesson generation (~20–30 s) |
| `CLAUDE_MODEL_GRADE` | `sonnet` | Model for grading and conversation (`haiku` is faster) |
| `WHISPER_MODEL` | `mlx-community/whisper-large-v3-turbo` | Speech-to-text model for voice replies |

Restart the bot after changing `.env`.

## Your data

Everything is in one SQLite file, `data/bot.db` (not in git). **Back up** by copying it
while the bot is stopped.

```sh
# Level and pause state
sqlite3 -header -column data/bot.db "SELECT level, paused FROM learner"
# Last 10 lessons
sqlite3 -header -column data/bot.db \
  "SELECT id, date, topic_zh, level, status, chat_status, round(avg_score) AS avg
   FROM sessions ORDER BY id DESC LIMIT 10"
# Set your level by hand (stop the bot first)
sqlite3 data/bot.db "UPDATE learner SET level = 'N3'"
```
