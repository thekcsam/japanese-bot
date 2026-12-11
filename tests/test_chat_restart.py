"""/chat again after /stop: the reply is graded against the question the bot just asked."""

import asyncio
import itertools

from bot import chat, llm


def test_reply_after_restart_is_graded_against_the_new_question(bot, completed_lesson, monkeypatch):
    n = itertools.count()
    graded = []

    async def chat_turn(level, topic, focus, history, unused, answer, voice=False):
        q = {"question_ja": f"質問{next(n)}", "question_zh": "问题", "target": "予約"}
        if answer is None:
            return q
        graded.append(history[-1]["q"])
        return {"score": 70, "comment": "ok", "natural_ja": answer, "errors": [], "used_focus": [], "next": q}

    monkeypatch.setattr(llm, "chat_turn", chat_turn)
    asyncio.run(chat.start(bot, 1, completed_lesson))  # asks 質問0
    asyncio.run(chat.stop(bot, 1))                      # 質問0 left unanswered
    asyncio.run(chat.start_or_resume(bot, 1))           # asks 質問1
    asyncio.run(chat.handle_reply(bot, 1, "予約しました"))
    assert graded == ["質問1"]
