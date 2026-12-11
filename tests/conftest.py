"""Offline test setup: a temp SQLite DB and a fake Telegram bot. No Claude, no network."""

import pytest

from bot import db


class FakeBot:
    def __init__(self):
        self.sent: list[str] = []
        self.fail_sends = 0  # the next N send_message calls raise, like a network error

    async def send_message(self, chat_id, text, parse_mode=None):
        if self.fail_sends:
            self.fail_sends -= 1
            raise ConnectionError("telegram unreachable")
        self.sent.append(text)

    async def send_chat_action(self, chat_id, action):
        pass


@pytest.fixture(autouse=True)
def tmp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "bot.db")
    db.init()


@pytest.fixture
def bot():
    return FakeBot()
