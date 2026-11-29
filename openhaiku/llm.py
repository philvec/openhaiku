"""LLM backend for the three-stage pipeline (ROADMAP #10, Filip 2026-11-29).

Single place that talks to the local llama.cpp server (default
http://llama-cpp-classifier:8080, OpenAI-compatible endpoint). Stage 1
(candidate generation) and stage 3 (judge) go through ``complete()``; the rule
filter in between (stage 2) never touches this module — no LLM in that layer.

The transport is a function attribute (``complete``), so tests monkeypatch it
without network access:

    from openhaiku import llm
    llm.complete = lambda prompt, **kw: "..."
"""

import json
import re
import urllib.request

BASE_URL = "http://llama-cpp-classifier:8080"
DEFAULT_TIMEOUT = 60.0


def _chatml(prompt):
    """Wrap a plain prompt into a ChatML user turn (Qwen3.5 server template).

    The bare ``/completion`` endpoint receives raw text; without the ChatML
    markers a chat-tuned model rambles instead of following instructions. If
    the caller already supplied ChatML markers, pass it through untouched.
    """
    if "<" + "|im_start|>" in prompt:
        return prompt
    return ("<|im_start|>user\n" + prompt +
            "<|im_end|>\n<|im_start|>assistant\n")


def complete(prompt, seed=None, temperature=0.9, n_predict=400,
             base_url=None, timeout=None):
    """Send ``prompt`` to the llama.cpp completion endpoint, return text.

    The prompt is wrapped in ChatML (see ``_chatml``) and generation stops at
    ```` so a follow-up turn never leaks into the result.
    Deterministic when ``seed`` is given (llama.cpp: any int, 0 = random).
    Raises RuntimeError on transport/HTTP errors — callers decide fallbacks.
    """
    payload = {
        "prompt": _chatml(prompt),
        "n_predict": n_predict,
        "temperature": temperature,
        "seed": seed if seed is not None else 0,
        "stop": ["</endoftext>", "EOS", ""],
    }
    url = (base_url or BASE_URL).rstrip("/") + "/completion"
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout or DEFAULT_TIMEOUT) as r:
            body = json.loads(r.read().decode("utf-8"))
    except Exception as e:  # transport / HTTP / JSON errors
        raise RuntimeError(f"LLM request failed: {e}") from e
    return body.get("content", "")
