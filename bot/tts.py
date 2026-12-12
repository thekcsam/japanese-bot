"""Japanese text-to-speech for listening practice: macOS `say` (Kyoko voice) → ffmpeg → OGG/Opus,
the format Telegram plays as a voice message. Free and offline."""

import asyncio
import tempfile
from pathlib import Path

VOICE = "Kyoko"
TIMEOUT_S = 30  # the caller holds session.lock; a hung say/ffmpeg must not freeze the bot


class TTSError(RuntimeError):
    pass


async def _run(*cmd: str) -> None:
    proc = await asyncio.create_subprocess_exec(
        *cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE)
    try:
        _, err = await asyncio.wait_for(proc.communicate(), TIMEOUT_S)
    except asyncio.TimeoutError:
        proc.kill()
        await proc.wait()
        raise TTSError(f"{cmd[0]} timed out")
    if proc.returncode != 0:
        raise TTSError(f"{cmd[0]} exited {proc.returncode}: {err.decode()[-300:]}")


async def speak(text: str) -> bytes:
    """Return `text` spoken in Japanese as OGG/Opus bytes."""
    with tempfile.TemporaryDirectory() as d:
        aiff, ogg = Path(d) / "s.aiff", Path(d) / "s.ogg"
        try:
            await _run("say", "-v", VOICE, "-o", str(aiff), "--", text)
            await _run("ffmpeg", "-loglevel", "error", "-y", "-i", str(aiff), "-c:a", "libopus", "-b:a", "32k", str(ogg))
        except FileNotFoundError as e:  # say or ffmpeg not installed
            raise TTSError(str(e)) from e
        return ogg.read_bytes()
