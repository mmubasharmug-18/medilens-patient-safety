import pytest

from app.services import speech


def test_offline_engine_is_used_by_default(monkeypatch):
    def online(text, language):
        raise AssertionError("online engine must not be used")

    monkeypatch.setattr(speech.config, "TTS_ONLINE", False)
    monkeypatch.setattr(speech, "_online", online)
    monkeypatch.setattr(speech, "_offline", lambda text, language: (b"wav-bytes", "audio/wav"))
    assert speech.synthesize("ہیلو", "ur")[1] == "audio/wav"


def test_online_engine_is_used_first_when_switched_on(monkeypatch):
    monkeypatch.setattr(speech.config, "TTS_ONLINE", True)
    monkeypatch.setattr(speech, "_online", lambda text, language: (b"mp3-bytes", "audio/mpeg"))
    assert speech.synthesize("ہیلو", "ur") == (b"mp3-bytes", "audio/mpeg")


def test_offline_engine_is_the_fallback(monkeypatch):
    def broken(text, language):
        raise RuntimeError("no internet")

    monkeypatch.setattr(speech.config, "TTS_ONLINE", True)
    monkeypatch.setattr(speech, "_online", broken)
    monkeypatch.setattr(speech, "_offline", lambda text, language: (b"wav-bytes", "audio/wav"))
    assert speech.synthesize("ہیلو", "ur")[1] == "audio/wav"


def test_no_engine_raises(monkeypatch):
    def broken(text, language):
        raise RuntimeError("no internet")

    monkeypatch.setattr(speech.config, "TTS_ONLINE", True)
    monkeypatch.setattr(speech, "_online", broken)
    monkeypatch.setattr(speech.shutil, "which", lambda name: None)
    with pytest.raises(speech.SpeechUnavailable):
        speech.synthesize("ہیلو", "ur")


def test_empty_text_raises():
    with pytest.raises(speech.SpeechUnavailable):
        speech.synthesize("   ", "ur")
