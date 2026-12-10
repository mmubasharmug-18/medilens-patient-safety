import pytest

from app.services import llm


@pytest.fixture(autouse=True)
def clean():
    llm.reset()
    yield
    llm.reset()


def test_ollama_model_is_picked_and_used(monkeypatch):
    monkeypatch.setattr(llm, "_ollama_models", lambda: ["llama3:8b", "qwen3.5:4b"])
    monkeypatch.setattr(llm, "_ollama_chat", lambda model, messages, max_tokens: f"<think>x</think>Answer from {model}")
    assert llm.ollama_model(force=True) == "qwen3.5:4b"
    assert llm.generate([{"role": "user", "content": "hi"}]) == "Answer from qwen3.5:4b"
    assert llm.model_name() == "Ollama qwen3.5:4b"
    assert llm.status()["ollama_model"] == "qwen3.5:4b"


def test_unreachable_ollama_falls_back_quietly(monkeypatch):
    def down():
        raise OSError("no route")

    monkeypatch.setattr(llm, "_ollama_models", down)
    assert llm.ollama_model(force=True) is None
    assert "not reachable" in llm.status()["ollama_error"]
    assert llm.generate([{"role": "user", "content": "hi"}]) is None


def test_ollama_failure_during_answer_returns_none_without_crashing(monkeypatch):
    monkeypatch.setattr(llm, "_ollama_models", lambda: ["qwen3.5:4b"])

    def boom(model, messages, max_tokens):
        raise TimeoutError("slow")

    monkeypatch.setattr(llm, "_ollama_chat", boom)
    assert llm.generate([{"role": "user", "content": "hi"}]) is None
    assert llm.status()["ollama_model"] == "qwen3.5:4b"
