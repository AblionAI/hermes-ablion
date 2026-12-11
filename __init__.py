"""ABLION Zero-Data-Retention and abliterated models for Hermes Agent."""

from providers import register_provider
from providers.base import ProviderProfile

EFFORT_ALIASES = {
    "off": "none",
    "false": "none",
    "disabled": "none",
    "minimal": "low",
    "xhigh": "max",
}
VALID_EFFORTS = {"none", "low", "medium", "high", "max"}

NON_REASONING_MODELS = frozenset({
    "venice-uncensored",
    "venice-uncensored-role-play",
    "llama-3-70b-abliterated",
    "neuraldaredevil-8b-abliterated",
})

VISION_MODELS = frozenset({
    "deepseek-v4.1-flash-abliterated",
    "hy4-uncensored",
    "phala-qwen3.8-27b-uncensored",
    "inkling-2-small-uncensored",
    "deepseek-v4.1-flash",
    "openai/gpt-6-luna",
    "glm-5.4",
    "glm-5.3",
    "glm-5.3-flash",
    "meta/muse-ember-1.1",
})

CONTEXT_WINDOWS = {
    "deepseek-v4.1-flash-abliterated": 1_000_000,
    "glm-5.3-abliterated": 1_000_000,
    "glm-5.3-flash-uncensored": 1_000_000,
    "kimi-k3.1-pro-abliterated": 1_000_000,
    "qwen4-35b-abliterated": 1_000_000,
    "hy4-uncensored": 1_000_000,
    "ling-3.1-flash-uncensored": 1_000_000,
    "amazon-ergo-uncensored": 1_000_000,
    "mimo-v2.6-flash-uncensored": 1_000_000,
    "phala-qwen3.8-27b-uncensored": 1_000_000,
    "inkling-2-small-uncensored": 262_144,
    "gemma-4-31b-cognitive-unshackled": 262_144,
    "gemma-4-31b-sdft-heretic-rp": 262_144,
    "gemma-4-26b-a4b-it-chimeraxheretic": 262_144,
    "gemma-4-26b-a4b-uncensored": 262_144,
    "venice-uncensored": 128_000,
    "venice-uncensored-role-play": 128_000,
    "llama-3-70b-abliterated": 8_192,
    "neuraldaredevil-8b-abliterated": 8_192,
    "deepseek-v4.1-flash": 1_000_000,
    "openai/gpt-6-luna": 1_050_000,
    "glm-5.4": 1_048_576,
    "glm-5.3": 1_000_000,
    "glm-5.3-flash": 1_000_000,
    "meta/muse-ember-1.1": 1_048_576,
}

MODELS = tuple(CONTEXT_WINDOWS.keys())


class AblionProfile(ProviderProfile):
    """Map Hermes reasoning controls to ABLION's Chat Completions reasoning_effort."""

    def build_api_kwargs_extras(self, *, reasoning_config=None, model=None, **context):
        if not reasoning_config or model in NON_REASONING_MODELS:
            return {}, {}
        raw_effort = str(reasoning_config.get("effort") or "").strip().lower()
        effort = EFFORT_ALIASES.get(raw_effort, raw_effort)
        if reasoning_config.get("enabled") is False:
            effort = "none"
        if not effort:
            return {}, {}
        if effort not in VALID_EFFORTS:
            raise ValueError(
                f"Unsupported ABLION reasoning effort {raw_effort!r}; "
                "expected one of: none, low, medium, high, max."
            )
        if model == "kimi-k3.1-pro-abliterated" and effort == "medium":
            effort = "high"
        return {}, {"reasoning_effort": effort}


register_provider(AblionProfile(
    name="ablion",
    aliases=("ablion-ai",),
    display_name="ABLION",
    description="ABLION Zero-Data-Retention and abliterated models",
    signup_url="https://www.ablion.ai/api-keys",
    env_vars=("ABLION_API_KEY",),
    base_url="https://api.ablion.ai/v1",
    api_mode="chat_completions",
    auth_type="api_key",
    default_aux_model="deepseek-v4.1-flash-abliterated",
    fallback_models=MODELS,
    model_capabilities={
        model: {
            "supports_tools": True,
            "supports_reasoning": model not in NON_REASONING_MODELS,
            "context_window": CONTEXT_WINDOWS[model],
            **({"supports_vision": True} if model in VISION_MODELS else {}),
        }
        for model in MODELS
    },
))
