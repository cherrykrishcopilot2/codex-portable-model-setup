# Troubleshooting and rollback

Missing prerequisite: verify `codex --version` and Python 3.11+. Use official installation instructions. Do not run an installer from an untrusted script. Windows Store Python aliases can exist without a working interpreter; specify a real Python executable.

Missing key: installation and offline validation still work. Set `OPENROUTER_API_KEY` through the masked prompt. Do not use `codex login` with the OpenRouter key; retain ChatGPT login.

Profile not found: confirm the same CODEX_HOME is used by the installer and CLI. The file is `<CODEX_HOME>/openrouter-free.config.toml`, not a legacy `[profiles.*]` table. Use Codex 0.134.0 or later.

Conflict: the installer refuses a different existing provider or profile. It also refuses linked/reparse paths. Inspect only the named files locally. Do not paste a complete user config into public reports; it can contain secrets. Merge deliberately after preserving a private backup.

Safe update: rollback the unchanged installed version first. Backups remain in `<CODEX_HOME>/.portable-model-setup`. Move that entire completed rollback directory to a new private sibling name to preserve its evidence. Then review the new repository templates, run tests, and install again. This is a manual update because rewriting user configuration automatically is unsafe. If managed files have later edits, reconcile them manually first. Never discard historical backups to bypass a conflict.

Rollback:

```powershell
.\scripts\rollback-windows.ps1
# Or select a different configuration home explicitly:
.\scripts\rollback-windows.ps1 -CodexHome 'C:\path\to\codex-home'
```

Unix: `bash scripts/rollback-unix.sh --codex-home /path/to/codex-home`.

Rollback verifies the original backup and current managed-file hashes. It restores the original config, preserves preexisting identical profiles, and removes only files created by this project. It never reads auth.json. Later changes cause refusal and require manual merging. Retained backups may contain sensitive existing settings and must stay private.

Interrupted installation: inspect `.portable-model-setup/pending.json`, `config.before`, `config.installed` and `profile.installed` locally. They contain no newly supplied keys, but old settings can contain secrets. If no operation is running, remove only the empty `operation.lock` directory, then run rollback. This manual lock removal requires care; do not delete the state directory. If the manifest was not written, active files have not yet been edited by this helper; retain the evidence and inspect it before recovery.

Rate limit/model unavailable: stop. Do not remove `:free`, buy credits, enable paid routing or repeatedly retry. Run one public metadata check. A tool advertisement is not proof that Codex custom tools work. If a model rejects a required tool, reject the candidate and record the incompatibility.

Inherited settings: a user-level service tier, model reasoning setting, plugin, MCP server, project setting or administrative policy can affect a custom provider. The installer preserves these settings. If the provider rejects them, use verified per-profile overrides after checking official documentation. Never weaken sandbox or approval policy to fix a model error.
