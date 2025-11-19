# Security checknotes

This repository includes lightweight, repository-local security helpers intended
to be run by developers and CI before merging changes.

- `overarching_security.py` — provides:
  - CSV schema validation for `data/clients.csv` (requires `pandas`).
  - Heuristic PII detection (emails/phones and PII-like column names).
  - A simple secrets scanner that looks for secret-like keywords and long base64/hex strings.

How the checks are used in CI
- The GitHub Actions workflow runs:
  - `python overarching_security.py --secrets-only` (fails the job if likely secrets are found)
  - `python overarching_security.py --fail-on-pii` (fails the job if likely PII is detected in `data/clients.csv`)

Whitelisting and test fixtures
- Use the `.security-ignore` file at the repo root to list relative paths or glob
  patterns that should be ignored by the secrets scanner (for example, synthetic
  fixtures or intentionally-checked-in sample keys used only for local testing).
- By default the scanner also excludes the `data/` and `design/` directories; however,
  you should still avoid committing real PII to the repo.

Privacy & legal reminder
- These tools are heuristics and are not a substitute for legal advice or a formal
  security review. When handling real personal data, consult applicable laws (GDPR,
  CCPA, HIPAA) and your organization's security/privacy team.
