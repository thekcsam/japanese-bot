# Japanese practice bot (Telegram)

A personal Telegram bot for practising Japanese every day.

Each morning it picks an everyday situation, 3 words and 3 sentence patterns. You listen to
10 Japanese sentences and translate them into Chinese. Claude grades each answer and explains
what you missed. Then the bot chats with you in Japanese so you use the new words yourself.
The next lesson is built around your weak points.

It runs on your Mac and uses your Claude subscription, so there is no server and no API bill.

## A day with the bot

1. **08:00:** the lesson arrives. You can also send `/today` any time.
2. **Translate 10 sentences:** each one comes as a voice message 🎧. Listen, tap the hidden
   text if you need it, and reply with your Chinese translation. You get a score and the
   correct answer. Send `/skip` if you don't know (it scores 0).
3. **Summary:** your average score and today's words and patterns.
4. **Conversation:** the bot asks questions in Japanese. Reply by text or voice. If you make
   a mistake you get a hint 🔁 and one more try.
5. **Done:** the chat ends by itself after 6 replies. Send `/chat` to keep practising.

## Commands

| Send | What it does |
|---|---|
| `/today` | Continue today's lesson or chat, or start today's lesson. |
| `/skip` | Show the answer and move on. |
| `/chat` | Continue today's conversation, or start one for today's finished lesson. |
| `/stop` | End the conversation. |
| `/stats` | Your level, streak and weak points. |
| `revive` | Wake the bot after it paused. |

## If something looks wrong

| You see | Do this |
|---|---|
| No lesson at 08:00 | Send `revive`. If nothing answers, the bot isn't running: see [Start and stop](#start-and-stop). |
| "⏸ 已暂停 — 发送 revive 继续" | You were away from a sentence for 2 hours, so the bot paused. Send `revive` to continue. |
| "⚠️ 生成课程失败" | Claude couldn't make the lesson. Send `/today` again later. |
| "⚠️ 批改失败" | Grading failed. Send the same answer again. |
| "语音只能用在会话练习里" | Voice only works in the conversation. Translate by text. |

**Note:** after today's lesson *and* conversation are finished, `/today` starts a **second**
lesson, which can change your level. Use `/chat` to keep practising instead.

## Start and stop

In Terminal, in this folder:

```sh
tmux new -s jpbot                          # first time; later: tmux attach -t jpbot
caffeinate -is uv run python -m bot.main   # start the bot
```

Stop it with `Ctrl-c`. Leave it running with `Ctrl-b d`. Restart it after you update the code.

First time? Follow [First-time setup](docs/running.md#first-time-setup).

## More

- [Using the bot in detail](docs/using.md): the full day, all commands, how levels and reviews work.
- [Running the bot](docs/running.md): setup, settings in `.env`, your data and backups.
- [Changing the bot](docs/changing.md): which file does what, tests, workflow.
- [Decisions and roadmap](docs/decisions.md): why it works this way, and what's next.
- [Learning research](docs/learning-research.md): the studies the design is based on.
