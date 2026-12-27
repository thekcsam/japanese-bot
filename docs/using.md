# Using the bot in detail

The full day, every command, how lessons adapt, and what to do when something looks wrong. Back to the [README](../README.md).

## A day with the bot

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

## Commands

| Send | What happens |
|---|---|
| `/today` | Resume today's lesson or conversation. If none is open, start a new lesson. |
| `/skip` | Translation: skip the sentence (scores 0) and show the answer. Conversation, after a 🔁 hint: show the answer and move on. |
| `/chat` | Resume today's conversation, or start a new one for today's finished lesson (e.g. after `/stop`). |
| `/stop` (or `stop`, `停止`, `结束`) | End the conversation and show the recap. |
| `/stats` | Level, streak, lessons done, 7-day averages (translation and conversation), weak points. |
| `revive` or `/revive` | Unpause, then do the same as `/today`. |
| `/start` | Help. Before setup, it replies with your Telegram user ID. |

## How it adapts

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

## When something looks wrong

| You see | Why | Do this |
|---|---|---|
| No lesson at 08:00 | The bot is paused, the Mac was asleep, or the bot isn't running. | Send `revive`. If nothing answers, see [Running it](running.md). |
| "⏸ 已暂停 — 发送 revive 继续" | You left a translation sentence unanswered for 2 h (`IDLE_TIMEOUT_MIN`). While paused it sends nothing, and daily lessons are skipped. | Send `revive`. You continue at the same sentence. |
| No reply at all while paused | It reminds you only once. | Send `revive`. |
| "⚠️ 生成课程失败" | Claude failed twice (each try waits up to 4 min). | Send `/today` again later. Check `claude` still works in a terminal. |
| "⚠️ 批改失败" | Grading failed. | Send the same answer again. |
| "语音只能用在会话练习里" | Voice outside the conversation. | Translate by text, or send `/chat`. |

**After a finished day:** once today's lesson *and* conversation are done, `/today` (and
`revive`) ask first: **再来一课** starts a second lesson, which counts toward your level;
**用 /chat 继续练** keeps practising today's words in a conversation.

