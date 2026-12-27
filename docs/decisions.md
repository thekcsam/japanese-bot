# Decisions and roadmap

Why the bot works the way it does, and what's next. Back to the [README](../README.md).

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
| 2026-12-12 | Level band 75–90, two lessons in a row, at most one change a day | The old rule (≥85 up, <60 down, every lesson) dropped N2 → N4+ in four lessons on two days. Learning is fastest at ~85% success ([research](learning-research.md)). |
| 2026-12-12 | Conversation ends after 6 replies or once all focus items are used; hint behind a spoiler | Open-ended chats ran 9–13 replies with no finish line. A hidden hint makes you recall the word before seeing it. |
| 2026-12-12 | A conversation reply with mistakes gets a hint and one retry before the answer | Classroom studies find prompting the learner to fix an error beats giving the correct form (Lyster & Saito 2010). The first grading is stored, so `/skip` shows it with no extra Claude call. |
| 2026-12-12 | Review queue: 3 of 10 sentences re-use past focus items after 1, 3, 7, 21 days | Items were taught once and then banned for 14 lessons. Spaced retrieval is the strongest finding in [the research](learning-research.md); a fixed 3 per lesson means missed days never pile up. |
| 2026-12-12 | Translation sentences arrive as audio first (macOS `say`, Kyoko), text behind a spoiler | Chinese speakers read Japanese kanji well but listen poorly; written sentences let kanji meaning stand in for Japanese. Local TTS is free and needs no account. Comes before pronunciation feedback (Phase 2b). |
| 2026-12-12 | Feedback: one main point, error quoted in 【】, Chinese trap named; questions that need the target | Contrast with the first language beats abstract rules for a Chinese speaker; a long list of every issue buries the one that matters. |

## Roadmap

**Status:** Phase 1 (translation) and Phase 2a (conversation, text or voice replies) are built.
Phase 2b (pronunciation feedback) is planned.

### Phase 2b — pronunciation (not started)
- Optional: conversation questions also sent by voice (TTS) for listening practice.
- Pronunciation feedback per word/sound (long vowels, っ, ん, ら行).
- Planned: Azure Speech free tier (F0, ja-JP) for speech-to-text + pronunciation assessment,
  ffmpeg for Telegram OGG → WAV. To decide before building: TTS voice, and log it here.
- Plain Whisper speech-to-text is not enough: it auto-corrects, hiding pronunciation mistakes.

### Ideas
- launchd plist for auto-start on login.
- Spaced review of past mistakes.
- `/today` after a finished day: ask before starting a second lesson (see "If something looks wrong" in the README).
