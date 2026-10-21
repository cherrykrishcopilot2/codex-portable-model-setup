# Validation

Execution date: 2026-10-21, Asia/Calcutta. No inference requests were sent. Tests used disposable non-sensitive configuration fixtures. The approved clone is C:\Users\CharanSaiM\dev\codex-portable-model-setup; the initial empty OneDrive workspace was used to prepare generated files before copying them to the clone.

| Check | Status | Evidence |
|---|---|---|
| GitHub privacy and origin | PASSED | GitHub CLI returned isPrivate=true; clone origin matches cherrykrishcopilot2/codex-portable-model-setup |
| CLI version and profile flag | PASSED | codex-cli 0.163.0-alpha.11; help describes separate profile file |
| Normal authentication | PASSED | `codex login status` reports ChatGPT; no auth file contents read |
| Offline Windows helper tests | PASSED | 10 unittest cases passed, including repeat install, conflicts, exact-byte rollback, tampered backup, pending transaction, TOML dates, unrelated provider/profile and auth sentinel preservation |
| PowerShell and Bash syntax | PASSED | PowerShell Parser checked all three wrappers; Git Bash `bash -n` accepted all three Unix wrappers |
| Windows wrapper execution | PASSED | Default Python detection, install twice, validate and rollback passed in an isolated home; recovery backups retained |
| Active config preservation and install | PASSED | Windows installer executed twice, then validator; parsed settings equal the original after removing only the added provider; original config bytes are an exact prefix |
| Offline Codex profile load | PASSED | `codex --profile openrouter-free mcp list --json` returned success; MCP output suppressed |
| Missing-key handling | PASSED | Installer and validator report key missing and live inference BLOCKED; neither sends inference |
| Model metadata | PASSED | Public GET found exact primary ID, zero prompt/completion prices and advertised tools; other request charges remain UNKNOWN |
| Secrets review and diff | PASSED | Intended staged paths checked; targeted OpenRouter/GitHub token and private-key pattern scan returned no matches; full diff review performed before publication |
| Live Codex tool compatibility and usage cost | BLOCKED | OPENROUTER_API_KEY absent; request charge and account protection unverified |
| VS Code extension provider selection | NOT TESTED | Successful inventory has no Codex extension; integrated terminal CLI workflow documented |
| WSL distribution inventory | PASSED | Ubuntu and docker-desktop listed after access approval |
| Native Unix helper tests | PASSED | Ubuntu WSL2, Python 3.14.4: all 10 tests passed using Linux temporary configuration directories; native Bash syntax check passed |
| macOS and standalone Linux host installation | NOT TESTED | No separate host used; Unix core tested under Ubuntu WSL2 |
| Local Ollama inference | NOT TESTED | Ollama absent from PATH; no model downloaded |
| Second physical laptop | NOT TESTED | No second device used |

The original user-config backup is `<CODEX_HOME>/.portable-model-setup/config.before`. Its observed SHA-256 is `c0ffc6e45a2bbd273f7c071d6e3c92e78ce39f9ba1c463a8dadb86c3a9a85d1e`. Neither the backup nor active configuration is stored in Git. Authentication status still reports ChatGPT after installation. Active rollback was not run because it would remove the requested setup; rollback was verified in isolated fixtures.

Earlier diagnostic failures are retained here: sandbox access blocked temporary directories, Git Bash and clone Git checks. The same checks passed after execution approval outside the sandbox. `codex --strict-config --profile openrouter-free features list` failed because strict configuration is unsupported on that subcommand. A second features check without strict mode failed because features does not accept profiles. The supported `mcp list` check then passed. These failures did not run inference or alter authentication.

Review uses a separate self-review pass for implementation, backup safety, compatibility, cost controls, tracked paths and diff. No separate human or agent reviewer was used; independent external review is NOT TESTED. No progressive task log is maintained.

Review found Windows Git CRLF conversion risk and a Windows Store Python alias. `.gitattributes` pins source/script line endings. Windows wrappers now probe a real Python 3.11+ executable and can use the existing bundled Codex runtime. No additional software was installed. The public metadata checker and Windows fixtures used that bundled runtime; Ubuntu used Python 3.14.4.
