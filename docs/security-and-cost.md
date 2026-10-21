# Security and cost

Never send employer or client source code to a free third-party model without explicit authorization. A coding agent can send files, instructions, tool output and other workspace context. A private GitHub repository does not make third-party inference private.

Keep keys in a session environment or an approved OS credential store. Environment values can be visible to processes with the same user privileges. Never print the key, use it in a command literal, or put it in a diagnostic report. The helper checks only whether the variable exists.

The repository excludes auth.json, key files, local Codex homes, sessions, environment files and logs. Gitignore is a preventive measure, not a secrets scanner. Review staged paths and the complete staged diff before every push.

## Zero additional API spend

Use only the exact reviewed `:free` model ID. Check public metadata before each session. If unavailable, nonzero, unknown, or unsupported, stop. Never remove the suffix or use a router that can choose paid models. The template disables request and stream retries and hosted web search. No automatic credit purchase, paid model fallback or account changes are implemented.

Client settings cannot guarantee billing protection. The direct `codex --profile openrouter-free` command does not run the metadata checker. Pricing, routing and service features can change after a metadata check. The observed metadata contains zero prompt and completion prices, but no explicit per-request field. That absence is not proof that every possible charge is zero.

Review [OpenRouter keys](https://openrouter.ai/settings/keys), account billing and auto-recharge controls before inference. Use a dedicated key and the strictest supported account/key spending limits. Verify what a zero limit means; do not assume it means a spending block. Review provider data collection, retention, training and logging policies. Restrictive privacy choices can remove available free endpoints. Do not relax them automatically.

Use [OpenRouter Activity](https://openrouter.ai/activity) to review model, provider and cost after an approved minimal test. Compare the request or generation ID when available. If zero spending cannot be established with sufficient confidence, send no request. This implementation sent no inference and spent no API credits through its code.

Free requests have rate limits and may fail due to shared capacity. Additional keys do not bypass account limits. A balance may be required for some access; do not buy credits automatically. [Official limits](https://openrouter.ai/docs/api_reference/limits).

For an eventual live test, use a new disposable directory with non-sensitive sample code and no employer instructions or external tools. Disable unrelated MCP servers and plugins for that session. Send one request only after checking current prices and account controls. Inspect actual usage. If any check is uncertain, mark the test BLOCKED.
