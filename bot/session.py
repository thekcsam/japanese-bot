"""Daily lesson flow: start → send items one by one → grade → summary → conversation (chat.py).

Every outgoing message goes through `send()`, which records `last_bot_msg_at`
so the idle checker can pause the bot when the learner is away.
"""

import asyncio
import json
import logging
import os
from datetime import datetime
from html import escape
from zoneinfo import ZoneInfo

from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ChatAction, ParseMode
from telegram.error import BadRequest

from . import chat, db, llm, tts

log = logging.getLogger(__name__)

# One answer / lesson operation at a time (grading takes a few seconds).
lock = asyncio.Lock()

ERROR_LABELS = {
    "grammar_misread": "语法理解",
    "vocab_misread": "词义理解",
    "false_friend": "中日同形异义",
    "nuance": "语气/细微差别",
    "omission": "漏译",
    "idiom": "惯用语",
}


def tz() -> ZoneInfo:
    return ZoneInfo(os.getenv("TZ", "Asia/Kuala_Lumpur"))


def today() -> str:
    return datetime.now(tz()).date().isoformat()


async def send(bot: Bot, chat_id: int, text: str, waiting: bool = False, reply_markup=None) -> None:
    await bot.send_message(chat_id, text, parse_mode=ParseMode.HTML, reply_markup=reply_markup)
    db.mark_bot_message(waiting)


async def start_lesson(bot: Bot, chat_id: int) -> None:
    """Abandon any unfinished lesson and generate a fresh one."""
    old = db.active_session()
    if old:
        db.close_session(old["id"], "abandoned")
    old_chat = db.active_chat()
    if old_chat:
        db.set_chat_status(old_chat["id"], "done")

    level = db.learner()["level"]
    reviews = db.due_reviews(today())
    await bot.send_chat_action(chat_id, ChatAction.TYPING)
    await send(bot, chat_id, "📚 正在准备今天的主题，请稍等…")
    try:
        lesson = await llm.generate_lesson(level, db.weak_points(), db.recent_topics(), db.recent_focus(),
                                           reviews)
    except llm.LLMError:
        log.exception("lesson generation failed")
        await send(bot, chat_id, "⚠️ 生成课程失败，请稍后发送 /today 重试。")
        return

    sid = db.create_session(today(), lesson, level)
    n_review = sum(1 for it in lesson["items"] if it.get("review_item"))
    review_note = f"其中 {n_review} 句（🔁）复习以前学过的单词和句型。\n" if n_review else ""
    await send(
        bot, chat_id,
        f"🗾 <b>今日场景：{escape(lesson['topic_ja'])}</b>（{escape(lesson['topic_zh'])}）· 等级 {level}\n\n"
        f"{escape(lesson['intro_ja'])}\n\n"
        f"请把下面 10 句日语翻译成中文。今天重点练习 3 个单词和 3 个句型，课程结束时会总结。\n"
        f"{review_note}"
        f"不会的可以发 /skip 查看答案。",
    )
    await send_current(bot, chat_id, sid)


# Callback data for the two buttons under ASK_AGAIN.
CHOICE_NEW, CHOICE_CHAT = "today:new", "today:chat"
ASK_AGAIN = "今天的课和会话都完成了。再来一课（会算进等级）？还是用 /chat 继续练今天的词？"


async def resume_or_start(bot: Bot, chat_id: int) -> None:
    """Resume today's unfinished lesson or conversation, otherwise start a new lesson.

    When today's lesson is already completed, ask first: a second lesson counts toward the level.
    """
    c = db.active_chat()
    if c and c["date"] == today():
        await chat.resume(bot, chat_id, c)
        return
    s = db.active_session()
    if s and s["date"] == today():
        await send(bot, chat_id, f"▶️ 继续今天的主题：<b>{escape(s['topic_ja'])}</b>")
        await send_current(bot, chat_id, s["id"])
        return
    done = db.session_for_date(today())
    if done and done["status"] == "completed":
        await ask_again(bot, chat_id)
    else:
        await start_lesson(bot, chat_id)


async def ask_again(bot: Bot, chat_id: int) -> None:
    buttons = InlineKeyboardMarkup([[
        InlineKeyboardButton("再来一课", callback_data=CHOICE_NEW),
        InlineKeyboardButton("用 /chat 继续练", callback_data=CHOICE_CHAT),
    ]])
    await send(bot, chat_id, ASK_AGAIN, reply_markup=buttons)


async def send_current(bot: Bot, chat_id: int, sid: int) -> None:
    item = db.current_item(sid)
    if item is None:
        await finish(bot, chat_id, sid)
        return
    total = db.item_count(sid)
    review = " · 🔁 复习" if item["review_item"] else ""
    head = f"<b>{item['idx'] + 1}/{total}</b>{review}"
    # Listen first: kanji lets a Chinese speaker guess meaning without processing the Japanese.
    try:
        audio = await tts.speak(item["ja"])
        await bot.send_voice(chat_id, audio, caption=f"{head} · 🎧 先听再翻译\n<tg-spoiler>{escape(item['ja'])}</tg-spoiler>",
                             parse_mode=ParseMode.HTML)
    except (tts.TTSError, BadRequest):  # BadRequest: e.g. voice messages turned off in Telegram privacy
        log.exception("voice sentence failed, sending it as text")
        await send(bot, chat_id, f"{head}\n\n{escape(item['ja'])}", waiting=True)
        return
    db.mark_bot_message(waiting=True)


def format_feedback(item, fb: dict) -> str:
    score = fb["score"]
    icon = "✅" if score >= 85 else "🟡" if score >= 60 else "❌"
    lines = [
        f"{icon} <b>{score}/100</b> — {escape(fb['verdict'])}",
        f"🗣 原句：{escape(item['ja'])}",
        f"📖 读音：{escape(item['reading'] or '')}",
        f"🈯 参考：{escape(item['reference_zh'])}",
    ]
    for m in fb.get("missed", []):
        lines.append(f"• 漏掉：{escape(m)}")
    for e in fb.get("errors", []):
        lines.append(f"❗ [{ERROR_LABELS.get(e['type'], e['type'])}] {escape(e['note'])}")
    if fb.get("explanation"):
        lines.append(f"💡 {escape(fb['explanation'])}")
    return "\n".join(lines)


async def handle_answer(bot: Bot, chat_id: int, text: str) -> None:
    s = db.active_session()
    item = db.current_item(s["id"]) if s else None
    if item is None:
        await send(bot, chat_id, "现在没有进行中的练习。发送 /today 开始今天的课程。")
        return

    db.update_learner(waiting_for_answer=0)  # stop the idle timer while grading
    await bot.send_chat_action(chat_id, ChatAction.TYPING)
    try:
        fb = await llm.grade_translation(s["level"], item, text)
    except llm.LLMError:
        log.exception("grading failed")
        await send(bot, chat_id, "⚠️ 批改失败，请再发一次你的翻译。", waiting=True)
        return

    db.save_answer(item["id"], text, fb["score"], fb)
    if item["review_item"]:
        db.grade_review(item["review_item"], fb["score"], today())
    await send(bot, chat_id, format_feedback(item, fb))
    await send_current(bot, chat_id, s["id"])


async def skip(bot: Bot, chat_id: int) -> None:
    s = db.active_session()
    item = db.current_item(s["id"]) if s else None
    if item is None:
        await send(bot, chat_id, "现在没有进行中的练习。发送 /today 开始。")
        return
    db.skip_item(item["id"])
    if item["review_item"]:
        db.grade_review(item["review_item"], 0, today())
    await send(
        bot, chat_id,
        f"⏭ 已跳过（计 0 分）\n📖 读音：{escape(item['reading'] or '')}\n"
        f"🈯 参考：{escape(item['reference_zh'])}\n💡 考点：{escape(item['target_point'] or '')}",
    )
    await send_current(bot, chat_id, s["id"])


# Aim for lessons you mostly get right (~85%): move only after 2 lessons in a row outside this band.
LEVEL_UP_AT, LEVEL_DOWN_BELOW = 90, 75


def adjust_level(level: str, averages: list[float]) -> str:
    """`averages`: the last lessons at `level`, newest first."""
    if len(averages) < 2:
        return level
    i = db.LEVELS.index(level)
    if all(a >= LEVEL_UP_AT for a in averages[:2]):
        i = min(i + 1, len(db.LEVELS) - 1)
    elif all(a < LEVEL_DOWN_BELOW for a in averages[:2]):
        i = max(i - 1, 0)
    return db.LEVELS[i]


async def finish(bot: Bot, chat_id: int, sid: int) -> None:
    avg = db.close_session(sid, "completed")
    db.queue_reviews(sid)
    s = db.get_session(sid)
    learner = db.learner()
    old_level = new_level = learner["level"]
    if learner["level_changed_on"] != today() and s["level"] == old_level:
        new_level = adjust_level(old_level, db.recent_averages(old_level))
    if new_level != old_level:
        db.update_learner(level=new_level, level_changed_on=today())

    lines = [
        f"🎉 <b>完成！</b>今日主题：{escape(s['topic_ja'])}",
        f"平均分：<b>{avg:.0f}</b>" if avg is not None else "平均分：—",
    ]
    if new_level != old_level:
        lines.append(f"等级调整：{old_level} → <b>{new_level}</b>（下一课生效）")
    weak = db.weak_points(top=3)
    if weak:
        lines.append("\n📌 最近最常错的：")
        labels = ERROR_LABELS | chat.CHAT_ERROR_LABELS
        lines += [f"• {labels.get(w['type'], w['type'])} ×{w['count']} — 例：{escape(w['example'])}" for w in weak]
    focus = json.loads(s["focus_json"])
    lines.append("\n📝 今日单词：")
    lines += [f"• {escape(w['ja'])}（{escape(w['reading'])}）— {escape(w['zh'])}" for w in focus["words"]]
    lines.append("\n🧩 今日句型：")
    lines += [f"• <b>{escape(p['pattern'])}</b> — {escape(p['zh'])}\n  例：{escape(p['example'])}"
              for p in focus["patterns"]]
    await send(bot, chat_id, "\n".join(lines))
    await chat.start(bot, chat_id, sid)
