"""Conversation practice survives a Telegram send that fails halfway through a turn."""

import asyncio

import pytest

from bot import chat, db


def test_reply_after_failed_feedback_send_still_works(bot, completed_lesson, fake_llm):
    asyncio.run(chat.start(bot, 1, completed_lesson))
    bot.fail_sends = 1
    with pytest.raises(ConnectionError):
        asyncio.run(chat.handle_reply(bot, 1, "予約しました"))

    bot.sent.clear()
    asyncio.run(chat.handle_reply(bot, 1, "注文したいです"))
    assert "70/100" in bot.sent[0]
    assert bot.sent[1].startswith("💬")


def test_failed_intro_send_leaves_no_active_chat(bot, completed_lesson, fake_llm):
    bot.fail_sends = 1
    with pytest.raises(ConnectionError):
        asyncio.run(chat.start(bot, 1, completed_lesson))
    assert db.active_chat() is None
