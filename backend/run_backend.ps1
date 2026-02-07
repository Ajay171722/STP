# Run the Smart Task Planner backend
# Usage: In PowerShell, from the backend folder: .\run_backend.ps1

Set-Location $PSScriptRoot

if (-not (Test-Path venv)) {
    Write-Host "Creating virtual environment..."
    py -m venv venv
}

Write-Host "Activating venv and starting server..."
& .\venv\Scripts\Activate.ps1
pip install -r requirements.txt -q
Write-Host "Backend starting at http://localhost:8000 (docs at http://localhost:8000/docs)"
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
