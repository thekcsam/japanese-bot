"""Which handler a message from the learner reaches, using the app main() builds."""

from datetime import datetime, timezone

import pytest
from telegram import Chat, Message, Update, User
from telegram.ext import Application

from bot import handlers, main as bot_main

UID = 42


@pytest.fixture
def app(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "123:fake")
    monkeypatch.setenv("ALLOWED_USER_ID", str(UID))
    built = {}
    monkeypatch.setattr(Application, "run_polling", lambda self: built.setdefault("app", self))
    bot_main.main()
    return built["app"]


def route(app, text):
    msg = Message(1, datetime.now(timezone.utc), Chat(UID, "private"),
                  from_user=User(UID, "me", False), text=text)
    upd = Update(1, message=msg)
    for h in app.handlers[0]:
        if h.check_update(upd):
            return h.callback


@pytest.mark.parametrize("text", ["revive", " Revive "])
def test_revive_text_unpauses(app, text):
    assert route(app, text) is handlers.cmd_revive


def test_other_text_is_an_answer(app):
    assert route(app, "revive me") is handlers.on_text


def test_today_buttons_reach_the_choice_handler(app):
    from telegram import CallbackQuery

    for data in ("today:new", "today:chat"):
        q = CallbackQuery("1", User(UID, "me", False), chat_instance="1", data=data)
        upd = Update(2, callback_query=q)
        assert [h.callback for h in app.handlers[0] if h.check_update(upd)] == [handlers.on_today_choice]
