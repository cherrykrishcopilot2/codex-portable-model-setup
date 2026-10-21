# New laptop setup

Install approved versions of Git, GitHub CLI, Codex CLI and Python 3.11+. On Windows, use PowerShell 7. Sign in with `gh auth login` and normal Codex ChatGPT authentication using `codex login`. These steps are interactive and are not performed automatically.

```powershell
gh repo clone cherrykrishcopilot2/codex-portable-model-setup "$HOME\dev\codex-portable-model-setup"
Set-Location "$HOME\dev\codex-portable-model-setup"
python scripts/platform_setup.py test
.\scripts\install-windows.ps1
.\scripts\validate-windows.ps1
```

Set a session key using the masked prompt in README.md. Run the metadata check and review account controls before inference. Launch `codex` normally or `codex --profile openrouter-free` for the candidate profile.

Linux/macOS/WSL:

```bash
gh repo clone cherrykrishcopilot2/codex-portable-model-setup "$HOME/dev/codex-portable-model-setup"
cd "$HOME/dev/codex-portable-model-setup"
python3 scripts/platform_setup.py test
bash scripts/install-unix.sh
bash scripts/validate-unix.sh
```

Use a native Linux clone inside WSL. Install its prerequisites separately. Windows keys and configuration are not automatically available there. Do not share auth.json or link the entire Codex home into Git. Use `PYTHON=/path/to/python3` if needed for Bash wrappers. A second physical laptop has not been tested.

## Attach the approved clone to Codex Desktop

The clone is `C:\Users\CharanSaiM\dev\codex-portable-model-setup`. Creating it on GitHub does not attach it to the app. In the project named `codex-portable-model-setup`, use the app's folder/source-folder picker to select this clone. If the current project points to the empty OneDrive workspace, select the clone through the app's project folder controls or open it as a local project. UI labels can vary by app version; attachment was not performed automatically. Confirm that a new terminal opens in the clone before editing.
