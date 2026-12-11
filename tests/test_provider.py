"""Integration contracts against an installed Hermes checkout; no live inference."""

import io
import json
from pathlib import Path
import shutil
from unittest.mock import patch

import pytest


@pytest.fixture
def profile(tmp_path, monkeypatch):
    monkeypatch.setenv("HERMES_HOME", str(tmp_path))
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setenv("ABLION_API_KEY", "test-ablion-key")
    monkeypatch.setenv("OPENROUTER_API_KEY", "wrong-key")
    monkeypatch.delenv("ABLION_RELICS", raising=False)
    monkeypatch.setenv("HERMES_DISABLE_LAZY_INSTALLS", "1")
    target = tmp_path / "plugins" / "ablion"
    target.mkdir(parents=True)
    source = Path(__file__).resolve().parents[1]
    for name in ("__init__.py", "plugin.yaml"):
        shutil.copyfile(source / name, target / name)
    from providers import get_provider_profile

    return get_provider_profile("ablion")


def test_installed_provider_resolves_own_credentials_and_picker(profile):
    from hermes_cli.models import list_available_providers, parse_model_input
    from hermes_cli.runtime_provider import resolve_runtime_provider
    from providers import get_provider_profile

    assert profile is not None
    assert get_provider_profile("ablion-ai") is profile
    resolved = resolve_runtime_provider(requested="ablion")
    assert resolved["provider"] == "ablion"
    assert resolved["api_key"] == "test-ablion-key"
    assert resolved["base_url"] == "https://api.ablion.ai/v1"
    assert resolved["api_mode"] == "chat_completions"
    assert any(p["id"] == "ablion" for p in list_available_providers())
    assert parse_model_input("ablion:deepseek-v4.1-flash-abliterated", "openrouter") == (
        "ablion",
        "deepseek-v4.1-flash-abliterated",
    )


def test_missing_ablion_key_does_not_use_other_provider_key(profile, monkeypatch):
    from hermes_cli.auth import AuthError
    from hermes_cli.runtime_provider import resolve_runtime_provider

    monkeypatch.delenv("ABLION_API_KEY")
    with pytest.raises(AuthError, match="ABLION_API_KEY"):
        resolve_runtime_provider(requested="ablion")


def test_catalog_uses_authenticated_models_endpoint(profile):
    payload = {"data": [{"id": "deepseek-v4.1-flash-abliterated"}]}
    with patch(
        "hermes_cli.urllib_security.open_credentialed_url",
        return_value=io.BytesIO(json.dumps(payload).encode()),
    ) as request:
        models = profile.fetch_models(api_key="test-ablion-key")
    assert models == ["deepseek-v4.1-flash-abliterated"]
    req = request.call_args.args[0]
    assert req.full_url == "https://api.ablion.ai/v1/models"
    assert req.get_header("Authorization") == "Bearer test-ablion-key"


def test_transport_preserves_tool_history_and_explicit_output_budget(profile):
    from agent.transports.chat_completions import ChatCompletionsTransport

    messages = [
        {"role": "user", "content": "Read the result."},
        {
            "role": "assistant",
            "content": None,
            "reasoning_content": "Use the tool.",
            "tool_calls": [
                {
                    "id": "call_1",
                    "type": "function",
                    "function": {"name": "lookup", "arguments": "{}"},
                }
            ],
        },
        {"role": "tool", "tool_call_id": "call_1", "content": "42"},
    ]
    tool = {
        "type": "function",
        "function": {
            "name": "lookup",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    }
    for model in profile.fallback_models:
        kwargs = ChatCompletionsTransport().build_kwargs(
            model=model,
            messages=messages,
            tools=[tool],
            provider_profile=profile,
            base_url=profile.base_url,
            max_tokens=32768,
            max_tokens_param_fn=lambda n: {"max_tokens": n},
            reasoning_config=None,
        )
        assert kwargs["model"] == model
        assert kwargs["max_tokens"] == 32768
        assert kwargs["tools"] == [tool]
        assert kwargs["messages"][1]["reasoning_content"] == "Use the tool."
        assert kwargs["messages"][1]["tool_calls"][0]["id"] == "call_1"
        assert kwargs["messages"][2]["tool_call_id"] == "call_1"
        assert "reasoning_effort" not in kwargs
        assert "extra_body" not in kwargs


def test_ablion_relics_secret_populates_extra_body(profile, monkeypatch):
    from agent.transports.chat_completions import ChatCompletionsTransport

    monkeypatch.setenv("ABLION_RELICS", "firecrawl, /relic live-research-tool, firecrawl")
    kwargs = ChatCompletionsTransport().build_kwargs(
        model="deepseek-v4.1-flash-abliterated",
        messages=[{"role": "user", "content": "Verify this endpoint."}],
        tools=None,
        provider_profile=profile,
        base_url=profile.base_url,
        reasoning_config=None,
    )
    assert kwargs["extra_body"] == {"relics": ["firecrawl", "live-research-tool"]}


def test_explicit_reasoning_and_capabilities_reach_hermes(profile):
    from agent.models_dev import get_model_capabilities
    from agent.transports.chat_completions import ChatCompletionsTransport

    kwargs = ChatCompletionsTransport().build_kwargs(
        model="deepseek-v4.1-flash-abliterated",
        messages=[{"role": "user", "content": "Hi"}],
        tools=None,
        provider_profile=profile,
        base_url=profile.base_url,
        reasoning_config={"enabled": False},
    )
    assert kwargs["reasoning_effort"] == "none"

    caps = get_model_capabilities("ablion", "deepseek-v4.1-flash-abliterated", config={})
    assert caps.supports_tools is True
    assert caps.supports_vision is True
    assert caps.supports_reasoning is True
    assert caps.context_window == 1_000_000

    non_reasoning_caps = get_model_capabilities("ablion", "venice-uncensored", config={})
    assert non_reasoning_caps.supports_reasoning is False
    assert profile.build_api_kwargs_extras(
        model="venice-uncensored",
        reasoning_config={"enabled": True, "effort": "high"},
    ) == ({}, {})

    assert profile.build_api_kwargs_extras(
        model="kimi-k3.1-pro-abliterated",
        reasoning_config={"enabled": True, "effort": "medium"},
    ) == ({}, {"reasoning_effort": "high"})

    with pytest.raises(ValueError, match="Unsupported ABLION reasoning effort"):
        profile.build_api_kwargs_extras(
            model="deepseek-v4.1-flash-abliterated",
            reasoning_config={"enabled": True, "effort": "turbo"},
        )
