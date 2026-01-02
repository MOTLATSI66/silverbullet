# PowerShell script to create venv, install deps, install Playwright, and run tests (Windows)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process -Force
if (-not (Test-Path -Path .venv)) {
    py -3 -m venv .venv
}
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
# Install Playwright browsers
python -m playwright install
# Run pytest
python -m pytest -q

Write-Host "All tests completed."