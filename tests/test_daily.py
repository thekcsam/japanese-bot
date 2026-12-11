"""The 08:00 job must not replace a lesson that /today is still generating."""

import asyncio
from types import SimpleNamespace

from bot import db, handlers, session
from tests.conftest import LESSON


def test_daily_job_waits_for_today_in_progress(bot, monkeypatch):
    started = []

    async def start_lesson(b, chat_id):
        started.append(chat_id)

    monkeypatch.setattr(session, "start_lesson", start_lesson)

    async def scenario():
        async with session.lock:  # /today is generating
            job = asyncio.create_task(handlers.job_daily(SimpleNamespace(bot=bot)))
            await asyncio.sleep(0)  # job runs up to the lock
            db.create_session(session.today(), LESSON, "N3")  # /today finishes
        await job

    asyncio.run(scenario())
    assert started == []
