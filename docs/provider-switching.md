# Provider switching

Run `codex` for the unchanged normal mode. Exit that session, then run `codex --profile openrouter-free` for the installed OpenRouter profile. Exit and run `codex` to return. Profiles do not detect or reset ChatGPT quotas.

Validate the key and price controls described in security-and-cost.md before any free-model request. The profile sets no paid fallback and disables hosted web search. Requests use the Responses API over HTTPS. Provider-specific authentication uses `OPENROUTER_API_KEY`, not the OpenAI key or ChatGPT login.

## VS Code

Open this repository folder in VS Code. Open Terminal > New Terminal. In PowerShell, run the Windows installation and validation commands from README.md. Set the key in that terminal, then run `codex --profile openrouter-free`. The integrated terminal workflow uses the same CLI and user config.

The successful extension inventory did not include the Codex extension. Direct custom-provider selection in the extension is therefore NOT TESTED. Use the CLI workflow. No extensions or global settings were installed or changed. A key set in a terminal is not automatically available to an already-running extension process.

## Optional Ollama

After separate approval to install Ollama or download model weights, verify a local tool-capable model and sufficient memory. Replace the placeholder in `config/ollama-local.config.toml` with that exact installed model ID. Copy only that reviewed template to the actual Codex home as `ollama-local.config.toml`.

Then run `codex --profile ollama-local --oss --local-provider ollama`. A one-off alternative is `codex --oss --local-provider ollama -m <installed-local-model>`; replace the placeholder before execution. Verify the server is local and the model is not a cloud tag. This path has not been tested on this machine.

Do not use `ollama launch codex` casually: it manages its own profile and catalog. This project's rollback does not manage Ollama-created files. [Official Ollama integration](https://docs.ollama.com/integrations/codex).
