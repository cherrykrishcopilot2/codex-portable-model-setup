# Portable Codex model setup

Keep normal ChatGPT Codex access. Add a separate OpenRouter free-model profile for manual use when needed. Prepare optional local Ollama use. This repository does not bypass ChatGPT quotas or provide unlimited inference.

## Requirements

- Codex CLI 0.134.0 or later. This setup was checked with 0.163.0-alpha.11.
- Python 3.11 or later, on PATH. No pip packages are required.
- PowerShell on Windows; Bash on Unix.
- Git and GitHub CLI for private repository access.
- An OpenRouter key for inference only. Installation and offline tests do not need it.

Use official installers if a prerequisite is missing. Scripts do not install software.

## Windows

Clone the private repository, then run:

```powershell
gh repo clone cherrykrishcopilot2/codex-portable-model-setup "$HOME\dev\codex-portable-model-setup"
Set-Location "$HOME\dev\codex-portable-model-setup"
python scripts/platform_setup.py test
.\scripts\install-windows.ps1
.\scripts\validate-windows.ps1
```

If Python has another location, pass `-Python 'C:\path\python.exe'` to the PowerShell scripts. Use that executable for Python commands too. Windows wrappers try Python on PATH, then the existing bundled Codex workspace Python runtime. They do not install Python. On the current machine, `python` is a Windows Store alias; the wrappers can use the bundled runtime, but standalone `python` commands require its explicit path or an approved Python installation.

The installer resolves `$env:CODEX_HOME`, or uses `$HOME\.codex`. It parses the existing TOML, appends one provider table, and creates `openrouter-free.config.toml`. It preserves existing bytes and comments. Conflicts stop installation. Backups stay in `.portable-model-setup` under the actual Codex home, outside this repository.

## Set a key without printing it

Create a key at [OpenRouter Keys](https://openrouter.ai/settings/keys). Review provider privacy settings, credit limits and automatic recharge first. Never paste the key into this repository or chat.

PowerShell 7 session only:

```powershell
$env:OPENROUTER_API_KEY = Read-Host 'OpenRouter key' -MaskInput
```

The value exists in the process environment. Close the terminal to discard it. Do not use `setx`, shell history literals, or committed `.env` files. See [security and cost](docs/security-and-cost.md).

## Choose and launch

Check current public metadata before any inference:

```powershell
python scripts/platform_setup.py metadata
codex                              # normal ChatGPT mode
codex --profile openrouter-free     # OpenRouter candidate
```

The configured candidate is `cohere/north-mini-code:free`. It advertises tools and zero token pricing. Actual Codex tool execution remains unverified. A successful metadata check is not permission to send confidential data or proof of billing protection.

There is no automatic fallback. If the model fails, stop and investigate. To return to normal mode, exit the session and run `codex`.

## Linux, macOS and WSL

```bash
python3 scripts/platform_setup.py test
bash scripts/install-unix.sh
bash scripts/validate-unix.sh
read -r -s -p 'OpenRouter key: ' OPENROUTER_API_KEY; printf '\n'
export OPENROUTER_API_KEY
python3 scripts/platform_setup.py metadata
codex --profile openrouter-free
```

Windows and WSL normally have separate home directories, configuration and environments. Run setup separately in each. Unix support must be checked on each target; see [validation](docs/validation.md).

## Update and recovery

Use `git pull --ff-only`, review the diff, and run offline tests. Installation is idempotent for the installed version. Changed managed files cause a conflict rather than an overwrite. Review [troubleshooting](docs/troubleshooting.md) before updating an existing installation.

```powershell
.\scripts\rollback-windows.ps1
```

Unix: `bash scripts/rollback-unix.sh`. Rollback verifies hashes before restoring the previous config. It removes only a profile or config created by this project. It retains backups and refuses to erase later user edits.

## More information

- [Architecture](docs/architecture.md)
- [New laptop and Codex App folder attachment](docs/new-laptop-setup.md)
- [Model selection](docs/model-selection.md)
- [Provider switching and VS Code](docs/provider-switching.md)
- [Security and cost](docs/security-and-cost.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Validation results](docs/validation.md)
