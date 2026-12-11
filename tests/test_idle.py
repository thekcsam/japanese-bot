"""The bot pauses when a translation sentence goes unanswered, not when a chat question does."""

import asyncio
from datetime import datetime, timedelta, timezone

from bot import chat, db, handlers, session
from tests.conftest import LESSON


def three_hours_pass():
    db.update_learner(last_bot_msg_at=(datetime.now(timezone.utc) - timedelta(hours=3)).isoformat())
    asyncio.run(handlers.job_idle_check(None))


def test_unanswered_chat_question_does_not_pause(bot, completed_lesson, fake_llm):
    asyncio.run(chat.start(bot, 1, completed_lesson))
    three_hours_pass()
    assert not db.learner()["paused"]


def test_unanswered_sentence_pauses(bot):
    sid = db.create_session(session.today(), LESSON, "N3")
    asyncio.run(session.send_current(bot, 1, sid))
    three_hours_pass()
    assert db.learner()["paused"]
