"""Offline test setup: a temp SQLite DB and a fake Telegram bot. No Claude, no network."""

import asyncio

import pytest

from bot import db, session


class FakeBot:
    def __init__(self):
        self.sent: list[str] = []
        self.markups: list = []  # reply_markup of each sent message (None if none)
        self.fail_sends = 0  # the next N send_message calls raise, like a network error

    async def send_message(self, chat_id, text, parse_mode=None, reply_markup=None):
        if self.fail_sends:
            self.fail_sends -= 1
            raise ConnectionError("telegram unreachable")
        self.sent.append(text)
        self.markups.append(reply_markup)

    async def send_voice(self, chat_id, voice, caption=None, parse_mode=None):
        await self.send_message(chat_id, f"[voice] {caption}")

    async def send_chat_action(self, chat_id, action):
        pass


@pytest.fixture(autouse=True)
def tmp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "bot.db")
    monkeypatch.setattr(session, "lock", asyncio.Lock())  # each asyncio.run has its own loop
    monkeypatch.setenv("IDLE_TIMEOUT_MIN", "120")  # bot.main's load_dotenv may have loaded the real .env
    db.init()


@pytest.fixture(autouse=True)
def no_tts(monkeypatch):
    """Tests don't run `say`; test_tts.py checks the real thing."""
    from bot import tts

    async def speak(text):
        return b"OggS"

    monkeypatch.setattr(tts, "speak", speak)


@pytest.fixture
def bot():
    return FakeBot()


LESSON = {
    "topic_ja": "レストランで", "topic_zh": "在餐厅", "intro_ja": "今日はレストラン。",
    "focus_words": [{"ja": w, "reading": w, "zh": w} for w in ("予約", "注文", "会計")],
    "focus_patterns": [{"pattern": p, "zh": p, "example": p} for p in ("〜てもいい", "〜ので", "〜たい")],
    "items": [{"ja": f"文{i}", "reading": "ぶん", "reference_zh": f"句{i}", "target_point": "予約"}
              for i in range(10)],
}


@pytest.fixture
def completed_lesson():
    """Today's lesson, all 10 sentences answered, status completed. Returns the session id."""
    sid = db.create_session(session.today(), LESSON, "N3")
    for _ in range(10):
        db.save_answer(db.current_item(sid)["id"], "答", 80, {"errors": []})
    db.close_session(sid, "completed")
    return sid


@pytest.fixture
def fake_llm(monkeypatch):
    """chat_turn returns a question, or feedback plus the next question when given an answer."""
    from bot import llm

    async def chat_turn(level, topic, focus, history, unused, answer, voice=False):
        q = {"question_ja": f"質問{len(history)}", "question_zh": "问题", "target": "予約"}
        if answer is None:
            return q
        return {"score": 70, "comment": "ok", "natural_ja": answer, "errors": [],
                "used_focus": ["予約"], "retry_hint": "", "next": q}

    monkeypatch.setattr(llm, "chat_turn", chat_turn)
