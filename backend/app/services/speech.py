import io
import shutil
import subprocess

from app import config

MAX_CHARS = 1500


class SpeechUnavailable(Exception):
    pass


def _online(text, language):
    from gtts import gTTS

    buffer = io.BytesIO()
    gTTS(text=text, lang=language).write_to_fp(buffer)
    return buffer.getvalue(), "audio/mpeg"


def _offline(text, language):
    binary = shutil.which("espeak-ng") or shutil.which("espeak")
    if binary is None:
        raise SpeechUnavailable("No speech engine is installed")
    done = subprocess.run([binary, "-v", language, "-s", "145", "--stdout"], input=text.encode("utf-8"), capture_output=True, timeout=40)
    if done.returncode != 0 or len(done.stdout) < 100:
        raise SpeechUnavailable("The offline speech engine could not read this text")
    return done.stdout, "audio/wav"


def synthesize(text, language="ur"):
    text = " ".join(text.split())[:MAX_CHARS]
    if not text:
        raise SpeechUnavailable("Nothing to read")
    if config.TTS_ONLINE:
        try:
            return _online(text, language)
        except Exception:
            pass
    return _offline(text, language)
