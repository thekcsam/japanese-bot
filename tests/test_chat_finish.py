"""The day's conversation ends by itself; /chat afterwards keeps going."""

import asyncio

from bot import chat, db, llm


def reply(bot, text="予約しました"):
    asyncio.run(chat.handle_reply(bot, 1, text))


def test_chat_ends_after_six_replies(bot, completed_lesson, fake_llm):
    asyncio.run(chat.start(bot, 1, completed_lesson))
    for _ in range(5):
        reply(bot)
    assert db.active_chat() is not None
    reply(bot)
    assert db.active_chat() is None
    assert bot.sent[-1].startswith("✅ <b>今天就到这里！</b>")


def test_chat_ends_once_every_item_is_used(bot, completed_lesson, fake_llm, monkeypatch):
    real = llm.chat_turn

    async def uses_everything(*args, **kwargs):
        fb = await real(*args, **kwargs)
        if "used_focus" in fb:
            fb["used_focus"] = llm.focus_items(args[2])
        return fb

    monkeypatch.setattr(llm, "chat_turn", uses_everything)
    asyncio.run(chat.start(bot, 1, completed_lesson))
    reply(bot)
    assert db.active_chat() is None
    assert "全部用上了" in bot.sent[-1]


def test_chat_again_after_the_finish_is_open_ended(bot, completed_lesson, fake_llm):
    asyncio.run(chat.start(bot, 1, completed_lesson))
    for _ in range(6):
        reply(bot)
    asyncio.run(chat.start_or_resume(bot, 1))
    reply(bot)  # 7th reply
    assert db.active_chat() is not None
    assert bot.sent[-1].startswith("💬")


def test_hint_is_hidden(bot, completed_lesson, fake_llm):
    asyncio.run(chat.start(bot, 1, completed_lesson))
    assert "💡 试着用：<tg-spoiler>予約</tg-spoiler>" in bot.sent[-1]
