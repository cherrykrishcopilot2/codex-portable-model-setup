# Model selection

Observed on 2026-10-21 using [public OpenRouter metadata](https://openrouter.ai/api/v1/models). This is a candidate selection, not a completed Codex compatibility qualification.

| Role | Exact ID | Context | Published input/output prices | License |
|---|---|---:|---|---|
| Primary candidate | `cohere/north-mini-code:free` | 256000 | 0 / 0 | Apache-2.0 |
| Secondary candidate | `poolside/laguna-xs-2.1:free` | 262144 | 0 / 0 | OpenMDW-1.1 |

Both entries advertise `tools` and `tool_choice`. North Mini Code is a coding-agent model with an Apache license. This makes it a reasonable initial candidate. Laguna is another coding-agent candidate. No comparative latency, reliability or benchmark tests were performed here. License labels do not establish provider privacy or retention rules.

The exact IDs `qwen/qwen3-coder:free`, `openai/gpt-oss-120b:free` and `openai/gpt-oss-20b:free` were absent from the live catalog. Do not use stale IDs or remove the `:free` suffix. Paid variants are rejected.

The metadata returned only prompt and completion pricing for these candidates. It did not independently establish all request charges, provider retention, or Codex custom-tool compatibility. The API key is absent, so streaming, tool invocation, reasoning behavior, usage reporting and end-to-end Codex execution are BLOCKED or NOT TESTED. Reject a candidate if required tools fail. Never substitute a paid model.

Run `python scripts/platform_setup.py metadata` before use. It performs one public GET, verifies the exact ID, checks all published pricing fields for zero, and requires advertised tools. It sends no credentials or code. It does not launch inference. You can check the secondary with `--model poolside/laguna-xs-2.1:free`.

To select another candidate, review its live metadata, license, provider privacy and Codex tool support. Edit the repository profile template. For an installed profile, follow the conflict-safe update procedure in troubleshooting. There is no automatic fallback or quota detection.

Model-card sources:

- [North Mini Code](https://huggingface.co/CohereLabs/North-Mini-Code-1.0)
- [Laguna XS 2.1](https://huggingface.co/poolside/Laguna-XS-2.1)

Local Ollama: the inspected machine has about 15 GiB RAM. GPU capability was not established. No local model is recommended or downloaded. Ollama recommends at least a 64k context window for Codex, which adds memory demand. Inspect RAM, VRAM and model context requirements first. [Ollama Codex guidance](https://docs.ollama.com/integrations/codex).
