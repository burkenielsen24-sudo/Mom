```markdown
# Copilot instructions — Mom workspace

Purpose: Short, actionable guidance so an AI coding agent becomes productive quickly.

**Big picture**
- Small Streamlit intake/dashboard app: `app/goodman_taylor_app.py` (UI + local CRUD).
- Persistent data lives under `data/` (notably `data/clients.csv`, `data/home_value.csv`).
- Helpers and tooling: `repair_clients_csv.py`, `overarching_security.py`, `scripts/*.py`.

**Major components & flow**
- UI: `app/goodman_taylor_app.py` handles intake, file uploads (images saved into `design/`), and writing to `data/clients.csv`.
- Repair: `repair_clients_csv.py` backs up to `data/clients_repaired_backup.csv` then rewrites a normalized CSV using `CSV_COLUMNS`.
- Security checks: `overarching_security.py` performs CSV-schema and simple PII/secrets heuristics. Use it before changing CSV or adding data fixtures.

**Project-specific patterns (inspect these exact symbols/files)**
- `CSV_COLUMNS` in `app/goodman_taylor_app.py` — canonical CSV schema.
- `uuid.uuid4().hex` — used for new `id` values.
- `_normalize_phone` in `app/goodman_taylor_app.py` — strips non-digits.
- `repair_clients_csv.py` — creates `clients_repaired_backup.csv` before overwriting.

**How to run & test locally (Windows PowerShell)**
- Install deps: `pip install -r app/requirements.txt`.
- Run app: `python -m streamlit run app/goodman_taylor_app.py` or run the helper: `.
un_app.bat` from `app/`.
- Quick security scan: `python overarching_security.py`.
- Enrichment/sanctions scripts: `python scripts/enrich_deals.py` and `python scripts/check_sanctions.py` (set `OPEN_CORPORATES_API_KEY` in env if needed).
- Tests: run `pytest` (project has `tests/test_security_checks.py`). If CI exists, follow its config; otherwise run `pytest -q` locally.

**Privacy & safety (critical)**
- `data/clients.csv` contains real PII. Never add real client data to the repo or test fixtures.
- Use `data/clients_fixture.csv` (already present) for synthetic tests; the repo's `.security-ignore` includes it.
- If code sends data externally, flag it for review and require an environment-backed secret (do not hardcode keys).

**Agent checklist (first actions for any change)**
1. Inspect `app/goodman_taylor_app.py`, `repair_clients_csv.py`, and `overarching_security.py` for changes that touch CSV schema or write files.
2. Run `python overarching_security.py` to detect schema/PII/secrets issues before editing data-handling code.
3. Use `repair_clients_csv.py`'s backup behavior as the canonical way to change CSVs.
4. Keep fixtures synthetic; add entries only to `data/*_fixture.csv` and update `.security-ignore` if necessary.
5. When adding dependencies, update `app/requirements.txt` and provide a one-line run command in the PR description.

**Files to inspect when editing**
- Primary: `app/goodman_taylor_app.py`, `repair_clients_csv.py`, `overarching_security.py`, `app/pipeline.py`.
- Data and fixtures: `data/clients.csv`, `data/clients_fixture.csv`, `data/deal_pipeline.csv`.
- Scripts: `scripts/enrich_deals.py`, `scripts/check_sanctions.py`, `scripts/validate_deal_pipeline.py`.

**If you want me to also**
- Add a sanitized CSV fixture and a short pytest harness for schema changes, say which schema variant you want.
- Expand `overarching_security.py` to include a stricter PII scanner — I can draft changes.

---
If any of these areas are unclear or you want more examples (small tests, fixture templates, or CI notes), tell me which part to expand.
```
<!-- .github/copilot-instructions.md - AI agent guidance for the Mom workspace -->
# Copilot instructions — Mom workspace

Purpose: Help automated coding agents be immediately productive in this repository by
documenting the architecture, developer workflows, and privacy/security patterns
that are discoverable from the codebase.

- **Big picture:** This repo contains a small Streamlit app at `app/goodman_taylor_app.py` that
  provides a client intake form and simple dashboard. Data lives in the `data/` folder
  (notably `data/clients.csv` and `data/home_value.csv`). Helper scripts such as
  `repair_clients_csv.py` normalize the CSV schema. `overarching_security.py` is present
  as a placeholder for security policy checks.

- **Major components & data flow:**
  - **UI:** `app/goodman_taylor_app.py` (Streamlit) handles intake, file uploads, display, and
    local storage to `data/clients.csv` and `design/` (images).
  - **Data repair:** `repair_clients_csv.py` reads `data/clients.csv`, backs it up to
    `data/clients_repaired_backup.csv`, and rewrites a normalized CSV using the
    expected column list defined in the script.
  - **Security helpers:** `overarching_security.py` provides quick checks for CSV schema,
    PII heuristics, and a lightweight secrets scan. Run it locally to sanity-check changes
    that touch `data/` or repository files.

- **Key patterns & conventions:**
  - **CSV schema:** See `CSV_COLUMNS` in `app/goodman_taylor_app.py`. Fields include `id`,
    `name`, `email`, `phone`, `address`, `optin_email`, `optin_sms`, `notes` (PII present).
  - **IDs:** New records use `uuid.uuid4().hex` for `id` values.
  - **Phone normalization:** `_normalize_phone` strips non-digits; email validation uses a
    simple regex (accepts blank emails).
  - **File uploads:** Images saved to `design/` with a UUID-prefixed filename; avoid
    saving raw uploads to version control.
  - **Backups:** `repair_clients_csv.py` creates `clients_repaired_backup.csv` before changes.

- **How to run locally:**
  - Install deps: `pip install -r app/requirements.txt`.
  - Run the Streamlit app (POSIX / PowerShell):

    ```powershell
    python -m streamlit run app/goodman_taylor_app.py
    ```

  - Run on Windows using the convenience batch in `app/run_app.bat`:

    ```powershell
    .\app\run_app.bat
    ```

- **Privacy & compliance (project-specific):**
  - **Data contains PII.** `data/clients.csv` includes names, emails, phones, addresses, and
    free-text `notes`. Treat this as sensitive: do not commit real client data or example
    evidence to the repository.
  - **Storage & retention:** Prefer pseudonymized or synthetic data for tests. When adding
    persistence or remote backups, encrypt at rest and restrict access via environment-based
    credentials (do not add secrets to code).
  - **Regulatory references:** This repo is not a substitute for legal advice. When handling
    real personal data, consult applicable laws (e.g., GDPR, CCPA, HIPAA) and organizational
    policies. For agents: flag code that sends PII out-of-repo or to third-party APIs.

- **Agent behavior checklist (what an AI should do first):**
  - Inspect `app/goodman_taylor_app.py` and `repair_clients_csv.py` for any change that touches
    CSV columns or writes files to `data/` or `design/`.
  - Never add example client records containing real PII to the repository. Use synthetic data.
  - Add tests or a small sample data fixture when changing CSV schema; keep fixtures synthetic.
  - Use `overarching_security.py` (runs via `python overarching_security.py`) to scan for:
    CSV schema mismatches, likely PII occurrences in `data/clients.csv`, and potential secrets.
  - Use `.security-ignore` to whitelist test fixtures or intentionally-checked-in samples.
    The repository contains a default `.security-ignore` that includes `data/clients_fixture.csv`.
  - Enrichment & data sources: use `scripts/enrich_deals.py` to enrich `data/deal_pipeline.csv` from OpenCorporates
    and exchangerate.host. Run it locally with `python scripts/enrich_deals.py` (set `OPEN_CORPORATES_API_KEY` if available).
  - Sanctions & PEP checks: use `scripts/check_sanctions.py` to run OFAC SDN-based checks against `data/deal_pipeline.csv` and `data/clients.csv`.
    Run locally with `python scripts/check_sanctions.py`. CI runs this check on PRs and will fail if matches are found.
  - Pipeline tags & values: the pipeline supports `tags` (comma-separated) for deals. Use `family-first`, `pet-care`, and `active-lifestyle` to mark deals aligned with our values. Check `app/pipeline.py` and `INVESTMENT_PLAYBOOK.md` for canonical tags and filtering.

- **Files to inspect when editing:** `app/goodman_taylor_app.py`, `repair_clients_csv.py`,
  `overarching_security.py`, and anything that reads/writes `data/*.csv` or `design/*`.
  - **Investment playbook and pipeline:** `INVESTMENT_PLAYBOOK.md`, `data/deal_pipeline.csv`, and the pipeline UI at `app/pipeline.py`.

- **Do NOT import content from the `Politics` folder** or copy its `.github` guidance into this file.

If you want this expanded into a short test harness, a sanitized example CSV fixture, or a
security-check implementation in `overarching_security.py`, tell me which to add and I will
create it as a follow-up.
