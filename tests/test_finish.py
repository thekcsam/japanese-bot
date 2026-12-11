"""Answering the last sentence sends the summary with today's focus, then starts the chat."""

import asyncio

from bot import db, llm, session
from tests.conftest import LESSON


def test_last_answer_sends_summary_and_starts_chat(bot, fake_llm, monkeypatch):
    async def grade(level, item, answer):
        return {"score": 90, "verdict": "好", "missed": [], "errors": [], "explanation": ""}

    monkeypatch.setattr(llm, "grade_translation", grade)
    sid = db.create_session(session.today(), LESSON, "N3")
    for _ in range(10):
        asyncio.run(session.handle_answer(bot, 1, "答"))

    summary = next(m for m in bot.sent if m.startswith("🎉"))
    assert "予約" in summary and "〜てもいい" in summary
    assert "N2 → <b>N2+</b>" in summary
    assert db.get_session(sid)["status"] == "completed"
    assert db.active_chat()["id"] == sid
