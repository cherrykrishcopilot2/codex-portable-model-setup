[CmdletBinding()]
param([string]$CodexHome = '', [string]$Python = '')
$ErrorActionPreference = 'Stop'
if (-not $Python) {
    $candidates = @('python', 'python3', (Join-Path $env:USERPROFILE '.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'))
    foreach ($candidate in $candidates) {
        if (-not (Get-Command $candidate -ErrorAction SilentlyContinue)) { continue }
        & $candidate -c 'import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)' 2>$null
        if ($LASTEXITCODE -eq 0) { $Python = $candidate; break }
    }
    if (-not $Python) { throw 'Python 3.11+ is required. Install an approved version or pass -Python with its executable path.' }
}
$arguments = @((Join-Path $PSScriptRoot 'platform_setup.py'), 'validate')
if ($CodexHome) { $arguments += @('--codex-home', $CodexHome) }
& $Python @arguments
if ($LASTEXITCODE -ne 0) { throw 'validate failed. See docs/troubleshooting.md.' }
