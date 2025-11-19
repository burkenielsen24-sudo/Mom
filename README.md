# Goodman-Taylor Studio — Local Dev & App Prep

We love pets, support families, and champion active living — design and real-estate solutions built for everyday life.

Quick start and preflight checks to prepare this repository and the Streamlit apps for development, demo, or deployment.

Prerequisites
- Python 3.11+ (or 3.10)
- PowerShell (Windows) or a POSIX shell for the Streamlit CLI

Install dependencies (PowerShell)
```powershell
python -m pip install --upgrade pip
pip install -r app/requirements.txt
pip install pytest
```

Preflight checks (PowerShell)
```powershell
.\run_preflight.ps1
```

What `run_preflight.ps1` does
- Installs Python packages from `app/requirements.txt` and `pytest`.
- Runs `python overarching_security.py` to print the security/PII report (does not fail by default).
- Runs the test suite (`pytest`).

Run the main app (Streamlit)
```powershell
python -m streamlit run app/goodman_taylor_app.py
# or the pipeline UI
python -m streamlit run app/pipeline.py
```

Running the app with the repository helpers (Windows)
- `app/run_app.bat` — double-click or run from PowerShell. It prefers a virtualenv if present and starts Streamlit bound to `127.0.0.1:8501` (local-only).
- `app/run_app.ps1` — PowerShell helper that creates/activates a `.venv`, installs `requirements.txt` if present, and runs Streamlit bound to `127.0.0.1:8501`.

Usage (PowerShell):
```powershell
cd .\app
# create and activate venv, install deps, and run (recommended)
.\run_app.ps1

# or double-click/run the batch file from the repo root
.\app\run_app.bat
```

Safety note:
- Both helpers start Streamlit bound to `127.0.0.1` to avoid accidental network exposure. If you intentionally need network access, run Streamlit manually with `--server.address 0.0.0.0` behind a secure proxy and avoid loading real PII during demos.

Admin features
- The Streamlit app contains an Admin sidebar (optional). Set `ADMIN_PASS` environment variable to gate sensitive actions:
```powershell
$env:ADMIN_PASS = 'your-secret'
python -m streamlit run app/goodman_taylor_app.py
```

Security & data
- This repo includes safety helpers:
  - `overarching_security.py` — schema, PII heuristics, and secrets scan.
  - `.security-ignore` — whitelist for fixtures and test files.
  - `tools/sanitize_clients.py` — generate a pseudonymized clients CSV for safe sharing.

Investment & finance tools
- `INVESTMENT_PLAYBOOK.md`, `app/pipeline.py`, and `data/deal_pipeline.csv` provide a minimal deal pipeline and playbook.
- `tools/financial_model.py` computes NPV/IRR from `data/financials_fixture.csv`.

CI
- GitHub Actions workflow at `.github/workflows/ci.yml` runs the secrets scan, PII check, and `pytest` on pushes and PRs.

If you'd like, I can produce a packaged release ZIP for deployment or a short guide to deploy on Streamlit Cloud / Heroku.
