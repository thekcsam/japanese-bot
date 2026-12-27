# Changing the bot

Which file does what, how state moves, and tests. Back to the [README](../README.md).

## Where things live

| To change… | Edit |
|---|---|
| Lesson content, grading rules, conversation style, feedback language | `bot/prompts.py` (prompts and JSON schemas) |
| Commands, which message goes where, daily and idle jobs | `bot/handlers.py`, `bot/main.py` (handler order matters) |
| Lesson flow: sentences, feedback text, summary, level steps | `bot/session.py` |
| Conversation flow: questions, feedback text, `/stop` recap | `bot/chat.py` |
| Stored data, stats, weak points, the level list, review gaps (`REVIEW_GAPS_DAYS`) | `bot/db.py` |
| How Claude is called (timeout, retries, models) | `bot/llm.py` |
| Voice transcription | `bot/voice.py` |
| Sentence audio (macOS `say`, voice `Kyoko`) | `bot/tts.py` |

```
Telegram ⇄ python-telegram-bot (long polling, on this Mac)
              │
              ├─ main.py       wires commands and messages to handlers, schedules jobs
              ├─ handlers.py   commands, text and voice, jobs (daily lesson, idle check every 60 s)
              ├─ session.py    lesson: start → sentence → grade → next → summary → chat.start
              ├─ chat.py       conversation: question → reply → feedback + next question … /stop
              ├─ voice.py      voice reply → mlx-whisper (local) → text → chat.handle_reply
              ├─ tts.py        sentence → macOS say (Kyoko) → ffmpeg → OGG voice message
              ├─ llm.py ──────► `claude -p --json-schema …` (Claude Code CLI, subscription)
              ├─ prompts.py    learner profile, prompts, JSON schemas
              └─ db.py ───────► data/bot.db (SQLite: learner, sessions, items, chat_turns)
```

## How state moves

- **Message routing:** while a conversation is active, text and voice go to `chat.py`.
  Otherwise text is a translation answer for `session.py`.
- **Lesson** (`sessions.status`): `active` → `completed` after sentence 10, or `abandoned`
  when a new lesson starts first.
- **Conversation** (`sessions.chat_status`): empty → `active` once the first question is
  saved → `done` on `/stop` or when the next lesson starts. The open question is the newest
  `chat_turns` row with no answer.
- **Review** (`review_items`): one row per past focus item with its `stage` and `due` date.
  A lesson's items are queued when it completes (older lessons once at startup); a graded 🔁
  sentence moves its item on or back. Graduated rows keep `due` empty and stay in the table.
- **Pause** (`learner`): every message the bot sends records the time. Translation sentences
  also set `waiting_for_answer`. The idle job pauses when that has been set for longer than
  `IDLE_TIMEOUT_MIN`.
- **One thing at a time:** `session.lock` lets one lesson or grading step run at once.
  Database writes happen before Telegram sends, so a failed send never leaves a half-done
  state.
- **Claude calls** run from `data/` with `--tools ""` and a custom system prompt, so they
  don't load project context. `--json-schema` returns validated JSON in `structured_output`.

## Tests

| Command | What it checks | Cost |
|---|---|---|
| `uv run pytest` | Lesson and conversation flow, routing, idle pause, daily job, level steps | Offline, ~1 s |
| `uv run python -m scripts.smoke_test` | Real Claude: a lesson has 10 items and 3+3 focus items; conversation turns; a 手紙 false-friend mistake is caught | Uses Claude; 4 calls, a minute or two |

The offline tests use a temp database and a fake bot (`tests/conftest.py`). `FakeBot` can
make sends fail, and `fake_llm` replaces Claude. Add a test there for any change to the flow.
Run the smoke test after changing `prompts.py`.

## Workflow

Branch from `main`, run `uv run pytest`, open a PR, merge, then restart the bot.
