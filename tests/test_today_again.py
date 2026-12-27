"""/today after a finished day asks before starting a second lesson (issue #17)."""

import asyncio
from types import SimpleNamespace

from bot import chat, db, handlers, session

UID = 42


def test_finished_day_asks_instead_of_starting(bot, completed_lesson, monkeypatch):
    started = []
    monkeypatch.setattr(session, "start_lesson", lambda b, c: started.append(c))
    db.set_chat_status(completed_lesson, "done")

    asyncio.run(session.resume_or_start(bot, 1))

    assert started == []
    assert bot.sent[-1] == session.ASK_AGAIN
    data = [b.callback_data for b in bot.markups[-1].inline_keyboard[0]]
    assert data == [session.CHOICE_NEW, session.CHOICE_CHAT]


def test_no_lesson_today_still_starts_one(bot, monkeypatch):
    started = []

    async def start_lesson(b, c):
        started.append(c)

    monkeypatch.setattr(session, "start_lesson", start_lesson)
    asyncio.run(session.resume_or_start(bot, 1))
    assert started == [1]


class FakeQuery:
    def __init__(self, data):
        self.data = data
        self.answered = self.cleared = False

    async def answer(self):
        self.answered = True

    async def edit_message_reply_markup(self, markup):
        self.cleared = markup is None


def press(bot, data, monkeypatch, uid=UID):
    monkeypatch.setenv("ALLOWED_USER_ID", str(UID))
    q = FakeQuery(data)
    upd = SimpleNamespace(callback_query=q, effective_user=SimpleNamespace(id=uid),
                          effective_chat=SimpleNamespace(id=1), effective_message=None)
    asyncio.run(handlers.on_today_choice(upd, SimpleNamespace(bot=bot)))
    return q


def test_yes_starts_a_second_lesson(bot, completed_lesson, monkeypatch):
    started = []

    async def start_lesson(b, c):
        started.append(c)

    monkeypatch.setattr(session, "start_lesson", start_lesson)
    q = press(bot, session.CHOICE_NEW, monkeypatch)
    assert started == [1]
    assert q.answered and q.cleared


def test_chat_choice_goes_to_chat(bot, completed_lesson, monkeypatch):
    calls = []

    async def start_or_resume(b, c):
        calls.append(c)

    monkeypatch.setattr(chat, "start_or_resume", start_or_resume)
    monkeypatch.setattr(session, "start_lesson", lambda b, c: calls.append("lesson"))
    press(bot, session.CHOICE_CHAT, monkeypatch)
    assert calls == [1]


def test_other_users_button_press_is_ignored(bot, completed_lesson, monkeypatch):
    started = []
    monkeypatch.setattr(session, "start_lesson", lambda b, c: started.append(c))
    q = press(bot, session.CHOICE_NEW, monkeypatch, uid=7)
    assert started == [] and not q.answered
