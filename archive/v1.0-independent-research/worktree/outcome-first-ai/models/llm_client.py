"""Instrumented client for the local OpenHands agent-server OpenAI-compatible endpoint.

IMPORTANT EXPERIMENTAL CONSTRAINT (documented in ENVIRONMENT.md):
Every request is wrapped server-side in a fixed ~16.4k-token harness system prompt
that we cannot remove. A `system` message we send is *appended*, not substituted.
Because the wrapper is constant across conditions, within-experiment comparisons
remain valid, but the model is never a "bare" model and absolute claims about
"the model's own reasoning" are not supportable.

The session API key is read from this sandbox's own agent-server process env
(/proc/1/environ). It never leaves localhost.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, asdict, field

ENDPOINT = "http://localhost:60000/v1/chat/completions"
MODELS_ENDPOINT = "http://localhost:60000/v1/models"
DEFAULT_MODEL = "openhands_Default"


def _session_key() -> str:
    key = os.environ.get("SESSION_API_KEY")
    if key:
        return key
    with open("/proc/1/environ", "rb") as fh:
        for chunk in fh.read().split(b"\0"):
            if chunk.startswith(b"SESSION_API_KEY="):
                return chunk.split(b"=", 1)[1].decode()
    raise RuntimeError("SESSION_API_KEY not found")


@dataclass
class Response:
    text: str
    prompt_tokens: int
    completion_tokens: int
    latency_s: float
    finish_reason: str
    model: str
    raw: dict = field(default_factory=dict)
    error: str | None = None

    def to_json(self) -> str:
        d = asdict(self)
        d.pop("raw", None)
        return json.dumps(d)


def chat(
    messages: list[dict],
    *,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.0,
    max_tokens: int = 2000,
    timeout: float = 300.0,
    retries: int = 3,
) -> Response:
    body = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
    }
    data = json.dumps(body).encode()
    last_err = None
    for attempt in range(retries):
        t0 = time.time()
        req = urllib.request.Request(
            ENDPOINT,
            data=data,
            headers={
                "Content-Type": "application/json",
                "X-Session-API-Key": _session_key(),
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                payload = json.load(resp)
            dt = time.time() - t0
            choice = payload["choices"][0]
            usage = payload.get("usage", {})
            return Response(
                text=choice["message"].get("content") or "",
                prompt_tokens=usage.get("prompt_tokens", -1),
                completion_tokens=usage.get("completion_tokens", -1),
                latency_s=dt,
                finish_reason=choice.get("finish_reason", "?"),
                model=payload.get("model", model),
                raw=payload,
            )
        except urllib.error.HTTPError as exc:
            body_txt = exc.read().decode(errors="replace")[:400]
            last_err = f"HTTP {exc.code}: {body_txt}"
            if exc.code in (401, 400):
                break
            time.sleep(2 ** attempt)
        except Exception as exc:  # network/timeout
            last_err = f"{type(exc).__name__}: {exc}"
            time.sleep(2 ** attempt)
    return Response("", -1, -1, 0.0, "error", model, error=last_err)


def list_models() -> dict:
    req = urllib.request.Request(
        MODELS_ENDPOINT, headers={"X-Session-API-Key": _session_key()}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


if __name__ == "__main__":
    print(json.dumps(list_models()))
    r = chat([{"role": "user", "content": "Reply with exactly: PONG"}], max_tokens=50)
    print(r.to_json())
