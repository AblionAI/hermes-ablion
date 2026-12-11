# ABLION provider for Hermes Agent

Use [ABLION](https://www.ablion.ai/developers#hermes)'s Zero-Data-Retention and
abliterated models — plus ABLION's server-side **Relic** skills, connectors, and
artifact runtimes — in [Hermes Agent](https://github.com/NousResearch/hermes-agent)
through ABLION's OpenAI-compatible Chat Completions API. Requires Hermes 1.0.0
or newer.

## Setup

Create an [ABLION account](https://www.ablion.ai/api-keys), generate an API key
in the workspace dashboard, and fund prepaid inference credits if you plan to
use Pro-tier models beyond the included free daily allowance.

Install from this repository:

```sh
hermes plugins install https://github.com/AblionAI/hermes-ablion
hermes model
```

Choose **ABLION** and enter your ABLION API key when prompted, then pick a
model. Alternatively, configure `ABLION_API_KEY` in your shell environment or
Hermes's profile-managed secret settings and select ABLION via `hermes model`.
Install separately in each Hermes profile that should use ABLION.

Once listed in the Hermes Plugin Catalog, installation by catalog name is also
available:

```sh
hermes plugins install ablion
```

Example after configuring your key:

```sh
hermes chat --provider ablion --model deepseek-v4.1-flash-abliterated -q "Audit this state machine."
```

The provider ID is `ablion`; `ablion-ai` is an alias. The API base URL is
`https://api.ablion.ai/v1`. The plugin uses Hermes's native authentication,
streaming, tool calling, model picker, and auxiliary-client paths.

## Using ABLION Relics in Hermes Agent

ABLION **Relics** are server-side Zero-Data-Retention skills, live connectors
(such as `firecrawl` URL-to-Markdown scraping, `alchemy` multi-chain RPC reads,
and `live-research-tool` web verification), and self-contained artifact
blueprints (`interactive-ui-artifact`, `svg-diagram-artifact`,
`threejs-spatial-artifact`) listed dynamically at `https://api.ablion.ai/v1/relics`.

You can use Relics in Hermes Agent in three ways:

### 1. Inline `/relic <slug>` commands in `hermes chat`

Prefix any prompt on the `ablion` provider with `/relic <slug>`:

```sh
hermes chat --provider ablion --model deepseek-v4.1-flash-abliterated \
  -q "/relic firecrawl Scrape https://www.ablion.ai/docs and summarize the API endpoints."
```

### 2. Persistent profile Relics via `ABLION_RELICS`

Configure up to 4 comma-separated Relic slugs in `ABLION_RELICS` (via your shell
environment or Hermes secret scope) to attach `"relics": [...]` automatically
in `extra_body` on every `ablion` request:

```sh
ABLION_RELICS="firecrawl,live-research-tool" \
  hermes chat --provider ablion --model kimi-k3.1-pro-abliterated -q "Verify FIPS 203 ML-KEM-1024 parameter sizes."
```

### 3. Native Hermes Agent toolset (`AblionAI/hermes-ablion-relics`)

To let any model in Hermes autonomously browse and invoke ABLION Relics as
native agent tools (`ablion_relic_catalog` and `ablion_relic_run`), also install
the companion tool plugin:

```sh
hermes plugins install https://github.com/AblionAI/hermes-ablion-relics
```

## Models and limits

Hermes queries the authenticated `/v1/models` catalog dynamically. The
following model IDs are registered as fallback choices if catalog discovery is
unavailable:

### Abliterated and uncensored checkpoints

- `deepseek-v4.1-flash-abliterated` (1,000,000 ctx, vision, free-tier & Pro)
- `glm-5.3-abliterated` (1,000,000 ctx, Pro)
- `glm-5.3-flash-uncensored` (1,000,000 ctx, Pro)
- `kimi-k3.1-pro-abliterated` (1,000,000 ctx, Pro)
- `qwen4-35b-abliterated` (1,000,000 ctx, Pro)
- `hy4-uncensored` (1,000,000 ctx, vision, Pro)
- `ling-3.1-flash-uncensored` (1,000,000 ctx, Pro)
- `amazon-ergo-uncensored` (1,000,000 ctx, free-tier & Pro)
- `mimo-v2.6-flash-uncensored` (1,000,000 ctx, Pro)
- `phala-qwen3.8-27b-uncensored` (1,000,000 ctx, vision, confidential TEE, Pro)
- `inkling-2-small-uncensored` (262,144 ctx, vision, Pro)
- `gemma-4-31b-cognitive-unshackled` (262,144 ctx, Pro)
- `gemma-4-31b-sdft-heretic-rp` (262,144 ctx, Pro)
- `gemma-4-26b-a4b-it-chimeraxheretic` (262,144 ctx, Pro)
- `gemma-4-26b-a4b-uncensored` (262,144 ctx, confidential TEE, Pro)
- `venice-uncensored` (128,000 ctx, Pro)
- `venice-uncensored-role-play` (128,000 ctx, Pro)
- `llama-3-70b-abliterated` (8,192 ctx, Pro)
- `neuraldaredevil-8b-abliterated` (8,192 ctx, Pro)

### Standard guardrailed checkpoints

- `deepseek-v4.1-flash` (1,000,000 ctx, vision, free-tier & Pro)
- `meta/muse-ember-1.1` (1,048,576 ctx, vision, free-tier & Pro)
- `openai/gpt-6-luna` (1,050,000 ctx, vision, Pro)
- `glm-5.4` (1,048,576 ctx, vision, Pro)
- `glm-5.3` (1,000,000 ctx, vision, Pro)
- `glm-5.3-flash` (1,000,000 ctx, vision, Pro)

Fallback entries do not bypass account entitlements. The live authenticated
`/v1/models` catalog and account balance determine model access, context caps
(free-tier requests cap context below the full 1M Pro window), rate limits, and
per-token billing.

When Hermes reasoning controls are omitted, ABLION preserves model defaults.
Explicit reasoning settings map to `reasoning_effort` (`none`, `low`, `medium`,
`high`, `max`). Non-reasoning instruction checkpoints (`venice-uncensored`,
`venice-uncensored-role-play`, `llama-3-70b-abliterated`, and
`neuraldaredevil-8b-abliterated`) ignore reasoning effort parameters. On
`kimi-k3.1-pro-abliterated`, `medium` is promoted to `high` to match route
support.

Auxiliary tasks default to `deepseek-v4.1-flash-abliterated` and consume your
free allowance or prepaid credit balance unless overridden in Hermes's
auxiliary provider configuration.

See [model catalog & pricing](https://www.ablion.ai/workspace-models),
[API documentation](https://www.ablion.ai/docs),
[terms of service](https://www.ablion.ai/terms), and
[privacy policy](https://www.ablion.ai/privacy).

## Network and credential disclosure

Hermes authenticates with `api.ablion.ai` over HTTPS using `ABLION_API_KEY` for
model discovery (`/v1/models`) and inference (`/v1/chat/completions`).
Inference requests include conversation messages, optional `ABLION_RELICS`
identifiers, attached images when used, tool schemas, and tool outputs,
consuming your account quota or prepaid credit balance. When live-connector
Relics (such as `firecrawl`, `alchemy`, or `live-research-tool`) are active,
ABLION's enclave performs the external fetch server-side without exposing your
client IP. ABLION enforces Zero-Data-Retention at the gateway (no prompt or
completion storage, client IP stripped before upstream dispatch); note that for
`openai/gpt-6-luna`, the upstream OpenAI API may retain de-identified request
data under OpenAI's platform policy.

This plugin only registers a `ProviderProfile` and delegates credential storage
and HTTP transport to Hermes. It does not read local credential files, execute
shell commands, spawn background processes, collect telemetry, or self-update.

## Development and validation

Prepare a Hermes Agent checkout with its virtual environment as documented in
Hermes's `CONTRIBUTING.md`, then run:

```sh
HERMES_PYTHON="$PWD/.venv/bin/python" scripts/run_tests.sh /absolute/path/to/hermes-ablion/tests/test_provider.py --import-mode=importlib -q
HERMES_HOME=/absolute/path/to/disposable-hermes-home .venv/bin/python hermes plugins validate /absolute/path/to/hermes-ablion --install-deps
```

The test suite installs the plugin into a temporary `HERMES_HOME`, exercises
Hermes's real provider discovery, credential isolation, `/v1/models` fetch,
`ABLION_RELICS` `extra_body` propagation, and `ChatCompletionsTransport`
payload construction using mocked HTTP with zero live network requests.
