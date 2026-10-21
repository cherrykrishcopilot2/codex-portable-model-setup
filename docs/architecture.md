# Architecture

Normal mode reads the existing user config and ChatGPT authentication. The installer appends `[model_providers.openrouter]` to the actual user-level `config.toml`. The separate `openrouter-free.config.toml` layer selects the provider and one exact model. It disables hosted web search. Approval and sandbox settings inherit from the existing environment. No repository-local provider configuration is used.

Codex 0.134.0 and later use separate profile files. Legacy `[profiles.*]` tables are not used. The installed CLI help confirms `--profile` loads `$CODEX_HOME/<name>.config.toml`.

PowerShell and Bash wrappers call one Python 3.11+ standard-library helper. This extra file is necessary for consistent TOML parsing and transaction safety on all operating systems. There are no pip dependencies.

Installation parses the old config and proposed merge, compares parsed values, checks conflicts, saves a hash-verified backup, and replaces the config atomically. A local lock prevents concurrent project installers. An external editor can still race the final replacement; close other configuration editors during installation.

The helper retains transaction inputs before editing active files. A pending manifest supports recovery after interruption. Rollback stops on later edits. Backups and manifests remain in the user's configuration directory with restricted permissions. Windows uses the current user SID and icacls; Unix uses mode 0700 for private directories and 0600 for files.

Installation does not alter auth files or default model, reasoning, approval, sandbox or provider values. It does not select a default profile. Optional Ollama configuration remains a template until a local tool-capable model and hardware are verified.

Sources checked 2026-10-21:

- [Codex advanced configuration](https://learn.chatgpt.com/docs/config-file/config-advanced)
- [Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference)
- [OpenRouter Responses API](https://openrouter.ai/docs/api_reference/responses/overview)
- [GitHub private repository creation](https://cli.github.com/manual/gh_repo_create)

## File inventory

The 18 requested files are present. Three supporting files provide a shared safe implementation, validation results and portable Git line endings. `.gitattributes` prevents Windows Git from converting Bash scripts to CRLF.

```text
README.md
AGENTS.md
.gitignore
.gitattributes
config/openrouter-provider.toml
config/openrouter-free.config.toml
config/ollama-local.config.toml
scripts/install-windows.ps1
scripts/install-unix.sh
scripts/validate-windows.ps1
scripts/validate-unix.sh
scripts/rollback-windows.ps1
scripts/rollback-unix.sh
scripts/platform_setup.py
docs/architecture.md
docs/new-laptop-setup.md
docs/model-selection.md
docs/provider-switching.md
docs/security-and-cost.md
docs/troubleshooting.md
docs/validation.md
```
