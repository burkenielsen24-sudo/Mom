# run_preflight.ps1 - Prepare environment and run quick checks (PowerShell)

Write-Host "Updating pip and installing dependencies..."
python -m pip install --upgrade pip; if (Test-Path -Path "app/requirements.txt") { pip install -r app/requirements.txt }
Write-Host "Installing pytest..."
pip install pytest

Write-Host "Running security report (no-fail)"
python .\overarching_security.py

Write-Host "Running tests (pytest)"
pytest -q

Write-Host "Preflight complete. Run the app with: python -m streamlit run app/goodman_taylor_app.py"
