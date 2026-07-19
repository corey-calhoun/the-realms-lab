# The Realms Lab Windows launcher. Use process-scoped execution-policy bypass only.
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvPython = Join-Path $Root ".venv\Scripts\python.exe"
if (Test-Path $VenvPython) { $Python = $VenvPython }
elseif (Get-Command py -ErrorAction SilentlyContinue) { $Python = "py" }
elseif (Get-Command python -ErrorAction SilentlyContinue) { $Python = "python" }
else { Write-Error "Python 3.11+ was not found in PATH. Reinstall Python with Add Python to PATH enabled."; exit 127 }
& $Python -m realms_lab @args
exit $LASTEXITCODE
