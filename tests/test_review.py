"""Focus items come back after 1, 3, 7 and 21 days; a miss sends them back to tomorrow."""

import asyncio
import copy

from bot import db, llm, session
from tests.conftest import LESSON


def due_on(date):
    return [r["item"] for r in db.due_reviews(date, n=10)]


def test_finished_lesson_is_due_the_next_day(completed_lesson):
    db.queue_reviews(completed_lesson)
    today = db.get_session(completed_lesson)["date"]
    assert due_on(today) == []
    assert sorted(due_on(db._date_plus(today, 1))) == sorted(["予約", "注文", "会計", "〜てもいい", "〜ので", "〜たい"])


def test_passes_move_through_the_gaps_then_graduate(completed_lesson):
    db.queue_reviews(completed_lesson)
    day = db._date_plus(db.get_session(completed_lesson)["date"], 1)
    for gap in (3, 7, 21):
        db.grade_review("予約", 90, day)
        assert "予約" not in due_on(db._date_plus(day, gap - 1))
        day = db._date_plus(day, gap)
        assert "予約" in due_on(day)
    db.grade_review("予約", 90, day)
    assert "予約" not in due_on("2099-01-01")


def test_a_miss_is_due_again_tomorrow(completed_lesson):
    db.queue_reviews(completed_lesson)
    day = db._date_plus(db.get_session(completed_lesson)["date"], 1)
    db.grade_review("予約", 90, day)  # next due in 3 days
    db.grade_review("予約", 40, day)
    assert "予約" in due_on(db._date_plus(day, 1))


def test_old_lessons_are_queued_once_on_startup(completed_lesson):
    db.init()
    day = db._date_plus(db.get_session(completed_lesson)["date"], 1)
    assert "予約" in due_on(day)
    for _ in range(4):
        db.grade_review("予約", 90, day)  # graduate
    db.init()  # restart must not bring it back
    assert "予約" not in due_on("2099-01-01")


def test_lesson_includes_due_reviews_and_grades_them(bot, monkeypatch):
    sid0 = db.create_session("2026-01-01", LESSON, "N3")
    db.close_session(sid0, "completed")
    db.queue_reviews(sid0)  # all six items overdue today
    asked = {}

    async def generate_lesson(level, weak, topics, focus, reviews):
        asked["reviews"] = [r["item"] for r in reviews]
        lesson = copy.deepcopy(LESSON)
        lesson["items"][0]["review_item"] = reviews[0]["item"]
        return lesson

    async def grade(level, item, answer):
        return {"score": 95, "verdict": "", "missed": [], "errors": [], "explanation": ""}

    monkeypatch.setattr(llm, "generate_lesson", generate_lesson)
    monkeypatch.setattr(llm, "grade_translation", grade)
    asyncio.run(session.start_lesson(bot, 1))
    assert len(asked["reviews"]) == 3
    assert "🔁 复习" in bot.sent[-1]
    reviewed = asked["reviews"][0]

    asyncio.run(session.handle_answer(bot, 1, "答"))
    assert reviewed not in due_on(db._date_plus(session.today(), 2))
    assert reviewed in due_on(db._date_plus(session.today(), 3))


def test_review_item_tagged_twice_is_graded_once():
    lesson = copy.deepcopy(LESSON)
    lesson["items"][0]["review_item"] = lesson["items"][5]["review_item"] = "予約"
    sid = db.create_session("2026-01-01", lesson, "N3")
    with db.connect() as c:
        tagged = [r[0] for r in c.execute("SELECT review_item FROM items WHERE session_id = ? ORDER BY idx", (sid,))]
    assert tagged.count("予約") == 1 and tagged[0] == "予約"
