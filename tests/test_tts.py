"""Translation sentences arrive as audio first, with the text behind a spoiler."""

import asyncio
import shutil

import pytest

from bot import db, session, tts
from bot.tts import speak as real_speak  # imported before the autouse fake replaces tts.speak
from tests.conftest import LESSON


def test_sentence_is_sent_as_voice_with_hidden_text(bot):
    sid = db.create_session(session.today(), LESSON, "N3")
    asyncio.run(session.send_current(bot, 1, sid))
    assert bot.sent[-1] == "[voice] <b>1/10</b> · 🎧 先听再翻译\n<tg-spoiler>文0</tg-spoiler>"
    assert db.learner()["waiting_for_answer"]


def test_falls_back_to_text_when_tts_fails(bot, monkeypatch):
    async def broken(text):
        raise tts.TTSError("no say")

    monkeypatch.setattr(tts, "speak", broken)
    sid = db.create_session(session.today(), LESSON, "N3")
    asyncio.run(session.send_current(bot, 1, sid))
    assert bot.sent[-1] == "<b>1/10</b>\n\n文0"
    assert db.learner()["waiting_for_answer"]


@pytest.mark.skipif(not (shutil.which("say") and shutil.which("ffmpeg")), reason="needs macOS say and ffmpeg")
def test_real_speech_is_ogg():
    audio = asyncio.run(real_speak("予約してもいいですか"))
    assert audio[:4] == b"OggS" and len(audio) > 1000


def test_falls_back_to_text_when_telegram_refuses_voice(bot, monkeypatch):
    from telegram.error import BadRequest

    async def refuse(*args, **kwargs):
        raise BadRequest("Voice_messages_forbidden")

    monkeypatch.setattr(bot, "send_voice", refuse)
    sid = db.create_session(session.today(), LESSON, "N3")
    asyncio.run(session.send_current(bot, 1, sid))
    assert bot.sent[-1] == "<b>1/10</b>\n\n文0"


def test_hung_speech_times_out(monkeypatch):
    monkeypatch.setattr(tts, "TIMEOUT_S", 0.2)
    with pytest.raises(tts.TTSError, match="timed out"):
        asyncio.run(tts._run("sleep", "5"))
