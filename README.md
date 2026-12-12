# Japanese practice bot (Telegram)

A personal Telegram bot for daily Japanese practice. Each day it picks one everyday
situation and 3 words and 3 sentence patterns to learn. It sends 10 spoken-style Japanese
sentences that use them, and you translate each one into Chinese. Claude grades your
understanding and explains what you missed. Then the bot chats with you in Japanese so you
use the new words yourself. The next lesson adapts to your weak points.

**Status:** Phase 1 (translation) and Phase 2a (conversation, text or voice replies) are built.
Phase 2b (pronunciation feedback) is planned.

This README has three parts, one for each job:

- [Using it](#using-it): a day with the bot, commands, what to do when something looks wrong.
- [Running it](#running-it): start, stop, update, config, where the data lives.
- [Changing it](#changing-it): which file does what, tests, how state moves.

---

## Using it

### A day with the bot

1. **08:00:** the lesson arrives (or send `/today` any time). It shows the situation, then
   sentence 1 of 10.
2. **Listen and translate:** each sentence arrives as a voice message (🎧). Listen first,
   then tap the spoiler if you need the text, and translate into Chinese. You get a score
   (0–100), the sentence, its reading, a reference translation and what you missed. The next sentence comes only after you
   answer or send `/skip` (which scores 0).
3. **Summary:** your average, any level change, recent weak points, and today's 3 words and
   3 patterns with examples.
4. **Conversation:** it starts right away. Each question is in Japanese. The 💡 hint (the
   word or pattern to use) and the Chinese translation are behind spoilers, so try to
   recall the word first. Answer by text or Telegram voice message. If a reply has
   mistakes, you first get a hint (🔁: where to look, not the answer) and one more try;
   `/skip` shows the answer instead. Then you get a score, a more natural version and
   typed mistakes.
5. **Finish:** the conversation ends by itself after 6 replies, or as soon as you've used all
   6 focus items, with a recap (✅/⬜ for each item). `/stop` ends it earlier; walking away is
   fine too and doesn't pause the bot. `/chat` afterwards keeps practising with no limit.

### Commands

| Send | What happens |
|---|---|
| `/today` | Resume today's lesson or conversation. If none is open, start a new lesson. |
| `/skip` | Translation: skip the sentence (scores 0) and show the answer. Conversation, after a 🔁 hint: show the answer and move on. |
| `/chat` | Resume today's conversation, or start a new one for today's finished lesson (e.g. after `/stop`). |
| `/stop` (or `stop`, `停止`, `结束`) | End the conversation and show the recap. |
| `/stats` | Level, streak, lessons done, 7-day averages (translation and conversation), weak points. |
| `revive` or `/revive` | Unpause, then do the same as `/today`. |
| `/start` | Help. Before setup, it replies with your Telegram user ID. |

### How it adapts

| Rule | Detail |
|---|---|
| Level | 10 small steps: N4, N4+, N3-, N3, N3+, N2-, N2, N2+, N1-, N1. Starts at N2. Target: lesson averages of 75–90 (you get most of it right). Two lessons in a row at your level ≥90 → one step up; two in a row <75 → one step down. At most one change per day; applies from the next lesson. |
| What counts | Only translation scores move your level. Skipped sentences count as 0. Conversation scores don't move it. |
| Weak points | The top 5 error types from the last 7 days (translation and conversation) go into the next lesson's prompt. |
| Review | Up to 3 of the 10 sentences (marked 🔁) bring back words and patterns from earlier lessons: first the day after, then 3, 7 and 21 days after each pass (score ≥75). A miss or `/skip` brings it back the next day. After 4 passes it graduates. |
| No repeats | The last 30 topics, and the words and patterns from the last 14 lessons, are not picked as *new* focus items (they come back as 🔁 reviews instead). |
| Same level all lesson | All 10 sentences are at your level; no easy → hard ramp. Every sentence uses a focus item, and each item appears at least twice. |
| Conversation targets | Questions aim at focus items you haven't used correctly yet, then review the ones you found hardest. |
| Voice | Transcribed on the Mac with Whisper, echoed back as 🎤 so you see what was heard, then graded like text. Punctuation and likely recognition slips aren't counted. Voice only works in the conversation. |

Error types: translation `grammar_misread`, `vocab_misread`, `false_friend` (same kanji,
different meaning), `nuance`, `omission`, `idiom`; conversation `particle`, `conjugation`,
`grammar`, `word_choice`, `unnatural`. Feedback is in Simplified Chinese: one main point per
answer, the wrong part quoted in 【】, and the Chinese trap named when a kanji word misled you.
The lesson summary lists your 3 most frequent mistake types, each with an example.

### When something looks wrong

| You see | Why | Do this |
|---|---|---|
| No lesson at 08:00 | The bot is paused, the Mac was asleep, or the bot isn't running. | Send `revive`. If nothing answers, see [Running it](#running-it). |
| "⏸ 已暂停 — 发送 revive 继续" | You left a translation sentence unanswered for 2 h (`IDLE_TIMEOUT_MIN`). While paused it sends nothing, and daily lessons are skipped. | Send `revive`. You continue at the same sentence. |
| No reply at all while paused | It reminds you only once. | Send `revive`. |
| "⚠️ 生成课程失败" | Claude failed twice (each try waits up to 4 min). | Send `/today` again later. Check `claude` still works in a terminal. |
| "⚠️ 批改失败" | Grading failed. | Send the same answer again. |
| "语音只能用在会话练习里" | Voice outside the conversation. | Translate by text, or send `/chat`. |

**Gotcha:** after today's lesson *and* conversation are finished, `/today` (and `revive`)
start a **second** lesson for today, which can change your level again. Use `/chat` to keep
practising today's lesson instead.

---

## Running it

The bot runs on this Mac: it polls Telegram, calls the local `claude` CLI, and stores
everything in `data/bot.db`. There is no server.

### Start, stop, update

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

### First-time setup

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

### Configuration (`.env`)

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

### Your data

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

---

## Changing it

### Where things live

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

### How state moves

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

### Tests

| Command | What it checks | Cost |
|---|---|---|
| `uv run pytest` | Lesson and conversation flow, routing, idle pause, daily job, level steps | Offline, ~1 s |
| `uv run python -m scripts.smoke_test` | Real Claude: a lesson has 10 items and 3+3 focus items; conversation turns; a 手紙 false-friend mistake is caught | Uses Claude; 4 calls, a minute or two |

The offline tests use a temp database and a fake bot (`tests/conftest.py`). `FakeBot` can
make sends fail, and `fake_llm` replaces Claude. Add a test there for any change to the flow.
Run the smoke test after changing `prompts.py`.

### Workflow

Branch from `main`, run `uv run pytest`, open a PR, merge, then restart the bot.

---

## Decisions log

| Date | Decision | Why |
|---|---|---|
| 2026-11-19 | Separate bot from the "control Claude Code from phone" Telegram bot | Different purpose. This one needs its own memory, schedule and (later) voice; the other drives a coding session. They don't depend on each other. |
| 2026-11-19 | LLM via local `claude -p`, not the Claude API | $0 extra: uses the existing Claude subscription. The paid API is billed separately. DeepSeek was considered: cheap but not free, text-only. |
| 2026-11-19 | Translation direction JP → Mandarin | Tests comprehension of nuance and false friends; the learner's Chinese is native, so errors show Japanese misunderstanding, not output weakness. |
| 2026-11-19 | Don't use rare kanji for difficulty | Learner reads kanji well (Chinese speaker); difficulty comes from grammar, nuance, idioms, colloquial speech, keigo. |
| 2026-11-19 | Phased delivery: text translation first, voice later | Get the core loop solid before adding speech. |
| 2026-11-19 | Idle → silent pause, resume with `revive` | Don't spam when the learner is away. Daily lessons are also skipped while paused. |
| 2026-11-19 | Skipped sentences score 0 and count in the average | Keeps level adjustment honest. |
| 2026-11-19 | Starting `/today` with an old unfinished lesson marks it `abandoned` | Each day gets a fresh topic; old partial lessons don't block. |
| 2026-11-19 | SQLite, single learner | One user; zero setup. |
| 2026-11-19 | Runs on the Mac (tmux + caffeinate) | Free. Trade-off: no lessons while the Mac sleeps; the daily job fires only when awake. |
| 2026-11-19 | Everyday situations, common spoken Japanese | First topic (behind-the-scenes of konbini culture) was too far from daily conversation. |
| 2026-11-19 | 3 focus words + 3 focus patterns per lesson, all 10 sentences at one level | Fewer things to learn, seen repeatedly. A difficulty ramp inside a lesson made the last sentences much harder than the learner's level. |
| 2026-11-19 | 10 half-step levels (N4 … N2- N2 N2+ … N1) instead of 4 | One full JLPT level per day was too big a jump. |
| 2026-11-19 | Conversation after translation: open-ended until `/stop`, feedback after every reply, hint + spoiler translation, scores don't affect level | Practise producing the focus items, not just reading them. Level stays tied to one consistent measure (translation). |
| 2026-11-19 | One LLM call per conversation turn (grade reply + next question) | Halves the wait between replies. |
| 2026-11-19 | `handle_reply()` takes text | Voice only needs to transcribe and call it. |
| 2026-11-19 | Questions are text; replies text or voice | Learner's choice. Listening practice (TTS) can come later. |
| 2026-11-19 | Voice transcription with local mlx-whisper (large-v3-turbo) | Free, offline, no account, ~1–2 s per reply on M4. Fine for words/grammar; it smooths over pronunciation, so pronunciation feedback still needs Azure (Phase 2b). |
| 2026-11-19 | Python ≥3.12 via `uv` | System Python is 3.9; uv manages the interpreter and lockfile. |
| 2026-12-11 | Unanswered conversation questions don't pause the bot | The chat is open-ended, so walking away is how it normally ends; pausing then skipped the next day's lesson. |
| 2026-12-11 | Offline pytest suite with a fake bot and fake Claude | The flow bugs fixed that day (stuck chat, stale question, daily-job race) had no test that could catch them. |
| 2026-12-12 | Level band 75–90, two lessons in a row, at most one change a day | The old rule (≥85 up, <60 down, every lesson) dropped N2 → N4+ in four lessons on two days. Learning is fastest at ~85% success ([research](docs/learning-research.md)). |
| 2026-12-12 | Conversation ends after 6 replies or once all focus items are used; hint behind a spoiler | Open-ended chats ran 9–13 replies with no finish line. A hidden hint makes you recall the word before seeing it. |
| 2026-12-12 | A conversation reply with mistakes gets a hint and one retry before the answer | Classroom studies find prompting the learner to fix an error beats giving the correct form (Lyster & Saito 2010). The first grading is stored, so `/skip` shows it with no extra Claude call. |
| 2026-12-12 | Review queue: 3 of 10 sentences re-use past focus items after 1, 3, 7, 21 days | Items were taught once and then banned for 14 lessons. Spaced retrieval is the strongest finding in [the research](docs/learning-research.md); a fixed 3 per lesson means missed days never pile up. |
| 2026-12-12 | Translation sentences arrive as audio first (macOS `say`, Kyoko), text behind a spoiler | Chinese speakers read Japanese kanji well but listen poorly; written sentences let kanji meaning stand in for Japanese. Local TTS is free and needs no account. Comes before pronunciation feedback (Phase 2b). |
| 2026-12-12 | Feedback: one main point, error quoted in 【】, Chinese trap named; questions that need the target | Contrast with the first language beats abstract rules for a Chinese speaker; a long list of every issue buries the one that matters. |

## Roadmap

### Phase 2b — pronunciation (not started)
- Optional: conversation questions also sent by voice (TTS) for listening practice.
- Pronunciation feedback per word/sound (long vowels, っ, ん, ら行).
- Planned: Azure Speech free tier (F0, ja-JP) for speech-to-text + pronunciation assessment,
  ffmpeg for Telegram OGG → WAV. To decide before building: TTS voice, and log it here.
- Plain Whisper speech-to-text is not enough: it auto-corrects, hiding pronunciation mistakes.

### Ideas
- launchd plist for auto-start on login.
- Spaced review of past mistakes.
- `/today` after a finished day: ask before starting a second lesson (see the gotcha above).
