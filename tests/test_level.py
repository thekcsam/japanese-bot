import asyncio

from bot import db, llm, session
from bot.session import adjust_level
from tests.conftest import LESSON


def test_level_moves_after_two_lessons_outside_the_band():
    assert adjust_level("N3", [90, 95]) == "N3+"
    assert adjust_level("N3", [74, 50]) == "N3-"


def test_level_stays_inside_the_band_or_on_mixed_results():
    assert adjust_level("N3", [89, 95]) == "N3"
    assert adjust_level("N3", [75, 60]) == "N3"
    assert adjust_level("N3", [95, 50]) == "N3"


def test_one_lesson_is_not_enough():
    assert adjust_level("N3", [100]) == "N3"
    assert adjust_level("N3", []) == "N3"


def test_level_stays_inside_the_range():
    assert adjust_level("N1", [100, 100]) == "N1"
    assert adjust_level("N4", [0, 0]) == "N4"


def finish_lesson(bot, score, monkeypatch):
    async def grade(level, item, answer):
        return {"score": score, "verdict": "", "missed": [], "errors": [], "explanation": ""}

    monkeypatch.setattr(llm, "grade_translation", grade)
    db.create_session(session.today(), LESSON, db.learner()["level"])
    for _ in range(10):
        asyncio.run(session.handle_answer(bot, 1, "答"))


def test_level_changes_at_most_once_a_day(bot, fake_llm, monkeypatch):
    for _ in range(4):
        finish_lesson(bot, 40, monkeypatch)
        db.set_chat_status(db.active_chat()["id"], "done")
    assert db.learner()["level"] == "N2-"  # starts at N2; four bad lessons today, one step down


def test_old_lessons_at_a_level_do_not_count_after_moving_away(bot, fake_llm, monkeypatch):
    def next_day_lesson(score):
        db.update_learner(level_changed_on=None)  # a new day: one change allowed again
        finish_lesson(bot, score, monkeypatch)
        db.set_chat_status(db.active_chat()["id"], "done")

    for score in (95, 95, 60, 60):  # N2 → N2+, then back to N2
        next_day_lesson(score)
    assert db.learner()["level"] == "N2"
    next_day_lesson(92)  # one good lesson back at N2 is not two in a row
    assert db.learner()["level"] == "N2"
