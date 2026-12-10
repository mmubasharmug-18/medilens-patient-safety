import json
import os
import re
import threading
import time
import urllib.request

from app.config import MODELS_DIR, OLLAMA_ENABLED, OLLAMA_MODEL, OLLAMA_URL

_lock = threading.Lock()
_state = {"llm": None, "path": None, "error": None, "tried": False, "used": None}
_ollama = {"checked": 0.0, "model": None, "error": None}


def find_model():
    if not MODELS_DIR.exists():
        return None
    files = sorted(MODELS_DIR.glob("*.gguf"))
    if not files:
        return None
    for file in files:
        if "qwen" in file.name.lower():
            return file
    return files[0]


def _load():
    if _state["tried"] and _state["llm"] is None and (_state["error"] or "").startswith("No .gguf") and find_model() is not None:
        _state.update({"path": None, "error": None, "tried": False})
    if _state["tried"]:
        return _state["llm"]
    _state["tried"] = True
    path = find_model()
    if path is None:
        _state["error"] = "No .gguf model file found in the models folder"
        return None
    try:
        from llama_cpp import Llama
    except ImportError:
        _state["error"] = "llama-cpp-python is not installed"
        return None
    try:
        _state["llm"] = Llama(
            model_path=str(path),
            n_ctx=3072,
            n_threads=max(1, os.cpu_count() or 2),
            verbose=False,
        )
        _state["path"] = path.name
    except Exception as error:
        _state["error"] = f"Model could not be loaded: {error}"
    return _state["llm"]


def _ollama_models():
    with urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=2) as reply:
        data = json.loads(reply.read().decode("utf-8"))
    return [item["name"] for item in data.get("models", [])]


def ollama_model(force=False):
    if not OLLAMA_ENABLED:
        return None
    now = time.monotonic()
    if not force and now - _ollama["checked"] < 20:
        return _ollama["model"]
    _ollama["checked"] = now
    try:
        names = _ollama_models()
    except Exception as error:
        _ollama["model"] = None
        _ollama["error"] = f"Ollama is not reachable at {OLLAMA_URL} ({error.__class__.__name__})"
        return None
    chosen = None
    if OLLAMA_MODEL:
        chosen = next((name for name in names if name == OLLAMA_MODEL or name.split(":")[0] == OLLAMA_MODEL), None)
        _ollama["error"] = None if chosen else f"Model {OLLAMA_MODEL} is not installed in Ollama"
    else:
        chosen = next((name for name in names if "qwen" in name.lower()), names[0] if names else None)
        _ollama["error"] = None if chosen else "Ollama has no models installed"
    _ollama["model"] = chosen
    return chosen


def _ollama_chat(model, messages, max_tokens):
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "think": False,
        "keep_alive": "30m",
        "options": {"temperature": 0.2, "num_predict": max_tokens, "num_ctx": 3072},
    }
    request = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=240) as reply:
        data = json.loads(reply.read().decode("utf-8"))
    return data["message"]["content"] or ""


_warm = {"model": None}


def warm_async():
    chosen = ollama_model()
    if not chosen or _warm["model"] == chosen:
        return
    _warm["model"] = chosen

    def load():
        try:
            request = urllib.request.Request(
                f"{OLLAMA_URL}/api/generate",
                data=json.dumps({"model": chosen, "keep_alive": "30m"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            urllib.request.urlopen(request, timeout=240).read()
        except Exception:
            _warm["model"] = None

    threading.Thread(target=load, daemon=True).start()


def status():
    path = find_model()
    chosen = ollama_model()
    return {
        "model_file": path.name if path else None,
        "loaded": _state["llm"] is not None,
        "error": _state["error"],
        "attempted": _state["tried"],
        "ollama_model": chosen,
        "ollama_error": None if chosen or not OLLAMA_ENABLED else _ollama["error"],
        "ollama_url": OLLAMA_URL if OLLAMA_ENABLED else None,
    }


def reset():
    with _lock:
        _state.update({"llm": None, "path": None, "error": None, "tried": False, "used": None})
    _ollama.update({"checked": 0.0, "model": None, "error": None})


def strip_thinking(text):
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    return re.sub(r"</?think>", "", text).strip()


def generate(messages, max_tokens=320):
    with _lock:
        chosen = ollama_model()
        if chosen:
            try:
                text = strip_thinking(_ollama_chat(chosen, messages, max_tokens))
                if text:
                    _state["used"] = f"Ollama {chosen}"
                    return text
            except Exception as error:
                _ollama["error"] = f"Ollama failed while answering: {error}"
                _ollama["checked"] = 0.0
        llm = _load()
        if llm is None:
            return None
        try:
            reply = llm.create_chat_completion(messages=messages, max_tokens=max_tokens, temperature=0.2)
            _state["used"] = _state["path"]
            return strip_thinking(reply["choices"][0]["message"]["content"] or "")
        except Exception as error:
            _state["error"] = f"Model failed while answering: {error}"
            return None


def model_name():
    if _state["used"]:
        return _state["used"]
    chosen = ollama_model()
    if chosen:
        return f"Ollama {chosen}"
    return _state["path"] or (find_model().name if find_model() else None)
