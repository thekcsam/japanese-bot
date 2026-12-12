"""A reply with mistakes gets one retry with a hint; /skip shows the answer."""

import asyncio

import pytest

from bot import chat, db, llm


@pytest.fixture
def grader(monkeypatch):
    """Every reply is graded as having a particle mistake, scoring 50."""
    async def chat_turn(level, topic, focus, history, unused, answer, voice=False):
        q = {"question_ja": f"質問{len(history)}", "question_zh": "问题", "target": "予約"}
        if answer is None:
            return q
        return {"score": 50, "comment": "ok", "natural_ja": "予約をしました", "used_focus": [],
                "errors": [{"type": "particle", "note": "を"}], "retry_hint": "看看助词", "next": q}

    monkeypatch.setattr(llm, "chat_turn", chat_turn)


def run(coro):
    asyncio.run(coro)


def open_turn(sid):
    return db.current_chat_turn(sid)


def test_mistake_gets_a_hint_first_then_feedback(bot, completed_lesson, grader):
    run(chat.start(bot, 1, completed_lesson))
    run(chat.handle_reply(bot, 1, "予約がしました"))
    assert bot.sent[-1].startswith("🔁 看看助词")
    assert open_turn(completed_lesson)["question_ja"] == "質問0"  # same question still open

    run(chat.handle_reply(bot, 1, "予約にしました"))  # wrong again: no second retry
    assert "50/100" in bot.sent[-2]
    assert bot.sent[-1].startswith("💬 質問1")


def test_skip_during_retry_shows_first_feedback(bot, completed_lesson, grader):
    run(chat.start(bot, 1, completed_lesson))
    run(chat.handle_reply(bot, 1, "予約がしました"))
    run(chat.reveal(bot, 1))
    assert "予約をしました" in bot.sent[-2]
    answered = [t for t in db.chat_turns(completed_lesson) if t["answer"]]
    assert [t["answer"] for t in answered] == ["予約がしました"]


def test_skip_before_answering_only_nudges(bot, completed_lesson, grader):
    run(chat.start(bot, 1, completed_lesson))
    run(chat.reveal(bot, 1))
    assert bot.sent[-1].startswith("先用日语回答一下吧")
    assert open_turn(completed_lesson)["question_ja"] == "質問0"


def test_good_reply_gets_feedback_right_away(bot, completed_lesson, fake_llm):
    run(chat.start(bot, 1, completed_lesson))
    run(chat.handle_reply(bot, 1, "予約しました"))
    assert "70/100" in bot.sent[-2]


def test_skip_command_in_chat_reveals_instead_of_skipping_a_sentence(bot, completed_lesson, grader):
    from types import SimpleNamespace
    from bot import handlers
    run(chat.start(bot, 1, completed_lesson))
    run(chat.handle_reply(bot, 1, "予約がしました"))
    update = SimpleNamespace(effective_chat=SimpleNamespace(id=1), message=None)
    run(handlers.cmd_skip(update, SimpleNamespace(bot=bot)))
    assert bot.sent[-1].startswith("💬 質問1")
