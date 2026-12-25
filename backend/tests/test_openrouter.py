import json
from unittest.mock import patch

import httpx2 as httpx
import pytest

from app import ai


def test_openrouter_free_routing(chat, monkeypatch):
    model = "google/gemma-4-31b-it:free"
    profile = {"model": model, "quality": {"en": 1}, "valid": 1, "max_call_usd": 0}
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-only")
    monkeypatch.setenv("OPENROUTER_BASE_URL", ai.OPENROUTER_URL)
    monkeypatch.setenv("OPENROUTER_MODEL", model)
    monkeypatch.setenv("LLM_APPROVED", "openrouter")
    monkeypatch.setenv("LLM_DAILY_CALLS", "1")
    monkeypatch.setenv("LLM_PROFILES", json.dumps({"openrouter": profile}))
    answer = dict(
        intent="reattempt", sentiment="Neutral", confidence=0.95, language="en"
    )
    response = {
        "choices": [{"message": {"role": "assistant", "content": json.dumps(answer)}}],
        "usage": {"total_tokens": 100},
    }

    def respond(request, **kwargs):
        return httpx.Response(200, json=response, request=request)

    with patch.object(
        httpx.HTTPTransport, "handle_request", side_effect=respond
    ) as send:
        result = chat[-1]("please bring parcel")
    assert result["state"] == "date"
    send.assert_called_once()
    request = send.call_args.args[0]
    assert str(request.url) == ai.OPENROUTER_URL + "/chat/completions"
    assert request.headers["authorization"] == "Bearer test-only"
    body = json.loads(request.content)
    assert body["model"] == model
    assert body["provider"]["data_collection"] == "deny"


@pytest.mark.parametrize(
    "url,model",
    [
        ("https://example.invalid", "google/example:free"),
        (ai.OPENROUTER_URL, "google/example"),
    ],
)
def test_openrouter_rejects_wrong_host_and_paid_models(monkeypatch, url, model):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-only")
    monkeypatch.setenv("OPENROUTER_BASE_URL", url)
    with patch.object(httpx.Client, "send") as send, pytest.raises(ValueError):
        ai.call("openrouter", model, "synthetic")
    send.assert_not_called()
