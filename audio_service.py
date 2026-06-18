import os
import tempfile
from config import OPENAI_API_KEY

_openai_available = bool(OPENAI_API_KEY)


async def transcribe_voice(file_bytes: bytes, file_ext: str = "ogg") -> str | None:
    """
    Transcribe voice message bytes using OpenAI Whisper API.
    Returns transcribed text or None if unavailable.
    """
    if not _openai_available:
        return None

    try:
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key=OPENAI_API_KEY)

        with tempfile.NamedTemporaryFile(suffix=f".{file_ext}", delete=False) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name

        try:
            with open(tmp_path, "rb") as audio_file:
                transcript = await client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language="en",
                )
            return transcript.text
        finally:
            os.unlink(tmp_path)

    except Exception as e:
        print(f"[audio_service] Whisper error: {e}")
        return None


def is_audio_available() -> bool:
    return _openai_available
