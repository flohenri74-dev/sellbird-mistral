"""Mistral provider: API-key preflight, chat-completions calls, retries,
usage tracking and the absence of a subscription quota gauge.

No network: every Mistral HTTP call goes through an httpx.MockTransport.
"""

import asyncio
import os
import tempfile

import httpx
import pytest
import pytest_asyncio

import sellbird.brain as brain_mod
from sellbird.brain import Brain
from sellbird.config import BrainConfig
from sellbird.state import StateManager

TEST_KEY = "test-mistral-key"


@pytest_asyncio.fixture
async def state():
    with tempfile.TemporaryDirectory() as tmpdir:
        sm = StateManager(os.path.join(tmpdir, "test.db"))
        await sm.init_db()
        yield sm


@pytest.fixture
def mistral_key(monkeypatch):
    monkeypatch.setenv("MISTRAL_API_KEY", TEST_KEY)
    yield
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)


def _patch_http(monkeypatch, handler):
    """Route the Brain's Mistral calls through an httpx.MockTransport."""
    transport = httpx.MockTransport(handler)
    real_client = httpx.AsyncClient

    def fake_client(*args, **kwargs):
        kwargs["transport"] = transport
        return real_client(*args, **kwargs)

    monkeypatch.setattr(httpx, "AsyncClient", fake_client)


def _completion(text, *, prompt_tokens=10, completion_tokens=5, model="mistral-large-latest"):
    return {
        "id": "cmpl-test",
        "model": model,
        "choices": [{"message": {"role": "assistant", "content": text}}],
        "usage": {"prompt_tokens": prompt_tokens, "completion_tokens": completion_tokens},
    }


def _mistral_brain(state):
    return Brain(state, BrainConfig(provider="mistral"))


# ── preflight ──


@pytest.mark.asyncio
async def test_mistral_preflight_missing_key(state, monkeypatch):
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    reason = await _mistral_brain(state).preflight()
    assert "MISTRAL_API_KEY is missing" in reason


@pytest.mark.asyncio
async def test_mistral_preflight_with_key_sends_no_request(state, mistral_key, monkeypatch):
    def no_http(request):
        raise AssertionError("preflight must not call the Mistral API")

    _patch_http(monkeypatch, no_http)
    assert await _mistral_brain(state).preflight() == ""


# ── think ──


@pytest.mark.asyncio
async def test_mistral_think_success(state, mistral_key, monkeypatch):
    requests = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=_completion("Hello from Mistral"))

    _patch_http(monkeypatch, handler)
    brain = _mistral_brain(state)
    assert await brain.think("hi") == "Hello from Mistral"

    request = requests[0]
    assert request.url == "https://api.mistral.ai/v1/chat/completions"
    assert request.headers["Authorization"] == f"Bearer {TEST_KEY}"
    import json
    payload = json.loads(request.content)
    assert payload["model"] == "mistral-large-latest"
    assert payload["messages"] == [{"role": "user", "content": "hi"}]

    assert await state.get_usage_today("mistral") == 1
    rows = await state.usage_by_provider(days=1)
    assert [r["provider"] for r in rows] == ["mistral"]
    assert rows[0]["input_tokens"] == 10 and rows[0]["output_tokens"] == 5
    by_model = await state.usage_by_model(days=1)
    assert by_model[0]["model"] == "mistral-large-latest"


@pytest.mark.asyncio
async def test_mistral_think_missing_key_returns_empty(state, monkeypatch):
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    brain = _mistral_brain(state)
    assert await brain.think("hi") == ""
    assert "MISTRAL_API_KEY is missing" in brain.paused_reason
    assert await state.get_usage_today("mistral") == 0


@pytest.mark.asyncio
async def test_mistral_think_auth_failure_pauses(state, mistral_key, monkeypatch):
    _patch_http(monkeypatch, lambda request: httpx.Response(401, json={"message": "unauthorized"}))
    brain = _mistral_brain(state)
    assert await brain.think("hi") == ""
    assert "authentication failed" in brain.paused_reason
    # A paused brain skips further calls.
    assert await brain.think("hi again") == ""


@pytest.mark.asyncio
async def test_mistral_think_retries_on_rate_limit(state, mistral_key, monkeypatch):
    monkeypatch.setattr(brain_mod, "RETRY_BASE_DELAY", 0)
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        if len(calls) < 3:
            return httpx.Response(429, json={"message": "rate limited"})
        return httpx.Response(200, json=_completion("after retries"))

    _patch_http(monkeypatch, handler)
    brain = _mistral_brain(state)
    assert await brain.think("hi", max_retries=2) == "after retries"
    assert len(calls) == 3


@pytest.mark.asyncio
async def test_mistral_think_retries_exhausted_returns_empty(state, mistral_key, monkeypatch):
    monkeypatch.setattr(brain_mod, "RETRY_BASE_DELAY", 0)
    _patch_http(monkeypatch, lambda request: httpx.Response(500, json={"message": "server error"}))
    brain = _mistral_brain(state)
    assert await brain.think("hi", max_retries=1) == ""
    assert await state.get_usage_today("mistral") == 0


@pytest.mark.asyncio
async def test_mistral_think_json(state, mistral_key, monkeypatch):
    _patch_http(monkeypatch, lambda request: httpx.Response(
        200, json=_completion('```json\n{"intent": "interested"}\n```')))
    brain = _mistral_brain(state)
    assert await brain.think_json("classify") == {"intent": "interested"}


@pytest.mark.asyncio
async def test_mistral_content_list_parts(state, mistral_key, monkeypatch):
    body = _completion("")
    body["choices"][0]["message"]["content"] = [
        {"type": "text", "text": "Hello "},
        {"type": "text", "text": "world"},
    ]
    _patch_http(monkeypatch, lambda request: httpx.Response(200, json=body))
    assert await _mistral_brain(state).think("hi") == "Hello world"


@pytest.mark.asyncio
async def test_mistral_custom_model_is_sent(state, mistral_key, monkeypatch):
    requests = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=_completion("ok", model="mistral-medium-latest"))

    _patch_http(monkeypatch, handler)
    brain = Brain(state, BrainConfig(provider="mistral", model="mistral-medium-latest"))
    assert await brain.think("hi") == "ok"
    import json
    assert json.loads(requests[0].content)["model"] == "mistral-medium-latest"


# ── budget: Mistral has no subscription quota, the call counter is the gate ──


@pytest.mark.asyncio
async def test_mistral_budget_uses_call_counter(state, mistral_key):
    brain = _mistral_brain(state)
    assert brain.quota is None  # the Mistral API is usage-billed, not subscription-metered
    assert await brain.is_within_budget(3) is True
    for _ in range(3):
        await state.increment_usage(provider="mistral")
    assert await brain.is_within_budget(3) is False
    # Other providers' calls don't consume the Mistral budget.
    await state.increment_usage(provider="claude")
    assert await brain.is_within_budget(4) is True
