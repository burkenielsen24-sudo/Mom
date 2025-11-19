"""
overarching_security.py

Small, discoverable security helpers for the Mom workspace.

Purpose: provide quick, local checks an AI agent or developer can run before
making changes that touch CSVs or may expose secrets/PII. This file intentionally
keeps checks simple and deterministic so they are safe to run in CI or locally.

NOT legal advice: when handling real personal data consult the applicable laws
and a qualified privacy/security officer. Common references: GDPR, CCPA, HIPAA.
This file only codifies a few mechanical, discoverable checks (schema validation,
PII presence heuristics, and a lightweight secrets scan).
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from typing import List, Tuple
import fnmatch
from pathlib import Path

try:
	import pandas as pd
except Exception:  # pragma: no cover - optional dependency
	pd = None


EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
PHONE_RE = re.compile(r"\+?\d[\d\-()\s]{5,}\d")
SECRET_HINTS = [
	"password",
	"passwd",
	"secret",
	"api_key",
	"apikey",
	"access_token",
	"aws_access_key_id",
	"aws_secret_access_key",
]


def check_csv_schema(csv_path: str, expected_columns: List[str]) -> Tuple[bool, List[str]]:
	"""Validate that `csv_path` contains at least the expected columns.

	Returns (ok, missing_columns).
	"""
	if pd is None:
		raise RuntimeError("pandas is required for schema checks (install app/requirements.txt)")
	if not os.path.exists(csv_path):
		return False, expected_columns
	try:
		df = pd.read_csv(csv_path, nrows=0)
		present = list(df.columns)
		missing = [c for c in expected_columns if c not in present]
		return len(missing) == 0, missing
	except Exception:
		return False, expected_columns


def detect_pii_in_csv(csv_path: str) -> dict:
	"""Return a small summary of likely PII occurrences in `csv_path`.

	The check is heuristic: it looks for column names that commonly hold PII
	and scans values for email/phone patterns. Returns a dict with counts.
	"""
	result = {"rows": 0, "emails_found": 0, "phones_found": 0, "columns_with_pii_names": []}
	if pd is None or not os.path.exists(csv_path):
		return result
	try:
		df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
		result["rows"] = len(df)
		for col in df.columns:
			lname = col.lower()
			if any(k in lname for k in ("email", "phone", "name", "address", "notes")):
				result["columns_with_pii_names"].append(col)
		# simple value scans
		for val in df.values.ravel():
			if isinstance(val, str) and val:
				if EMAIL_RE.search(val):
					result["emails_found"] += 1
				if PHONE_RE.search(val):
					result["phones_found"] += 1
		return result
	except Exception:
		return result


def find_potential_secrets(root: str, exclude_dirs: List[str] = None) -> List[Tuple[str, int, str]]:
	"""Walk `root` and return a list of (file_path, line_no, excerpt) that look suspicious.

	This is intentionally simple: it looks for secret-like keywords and long
	base64/hex strings. It skips binary files and directories in `exclude_dirs`.
	"""
	if exclude_dirs is None:
		exclude_dirs = [".git", "data", "design"]
	# Load .security-ignore patterns (relative globs)
	ignore_file = Path(root) / ".security-ignore"
	ignore_patterns: List[str] = []
	if ignore_file.exists():
		try:
			for ln in ignore_file.read_text(encoding="utf-8").splitlines():
				ln = ln.strip()
				if not ln or ln.startswith("#"):
					continue
				ignore_patterns.append(ln)
		except Exception:
			ignore_patterns = []
	findings = []
	for dirpath, dirnames, filenames in os.walk(root):
		# mutate dirnames in-place to prune excluded directories
		dirnames[:] = [d for d in dirnames if d not in exclude_dirs]
		for fname in filenames:
			fpath = os.path.join(dirpath, fname)
			# compute relative path from root for ignore matching
			try:
				rel = os.path.relpath(fpath, root).replace("\\", "/")
			except Exception:
				rel = fpath
			# skip if matches any ignore pattern
			if any(fnmatch.fnmatch(rel, pat) for pat in ignore_patterns):
				continue
			# skip large or binary files
			try:
				if os.path.getsize(fpath) > 2_000_000:  # >2MB skip
					continue
				with open(fpath, "r", encoding="utf-8", errors="ignore") as fh:
					for i, line in enumerate(fh, start=1):
						low = line.lower()
						if any(k in low for k in SECRET_HINTS):
							excerpt = line.strip()[:300]
							findings.append((fpath, i, excerpt))
							continue
						# base64-like or long hex
						if re.search(r"[A-Za-z0-9+/]{40,}=*", line) or re.search(r"\b[0-9a-f]{32,}\b", line):
							findings.append((fpath, i, line.strip()[:300]))
			except Exception:
				continue
	return findings


def print_report(root: str):
	"""Run a small set of checks and print a human-readable report."""
	print("Running overarching_security checks")
	# CSV schema check against app CSV_COLUMNS if available
	expected = [
		"id",
		"name",
		"email",
		"phone",
		"preferred_contact",
		"timeline",
		"address",
		"source",
		"tags",
		"optin_email",
		"optin_sms",
		"status",
		"notes",
	]
	clients_csv = os.path.join(root, "data", "clients.csv")
	ok, missing = check_csv_schema(clients_csv, expected) if pd is not None else (False, expected)
	if ok:
		print(f"[OK] CSV schema: {clients_csv} contains expected columns")
	else:
		print(f"[WARN] CSV schema: missing columns in {clients_csv}: {missing}")

	pii = detect_pii_in_csv(clients_csv)
	print(f"[INFO] PII scan: rows={pii.get('rows')} emails_found={pii.get('emails_found')} phones_found={pii.get('phones_found')}")
	if pii.get("columns_with_pii_names"):
		print(f"[INFO] columns that likely contain PII: {pii['columns_with_pii_names']}")

	secrets = find_potential_secrets(root)
	if secrets:
		print(f"[WARN] Potential secrets or secrets-like strings detected (showing up to 10):")
		for fpath, line_no, excerpt in secrets[:10]:
			print(f"  - {fpath}:{line_no}: {excerpt}")
	else:
		print("[OK] No obvious secrets found by heuristics.")


def _parse_args() -> argparse.Namespace:
	p = argparse.ArgumentParser(description="Overarching security quick checks for this repo")
	p.add_argument("root", nargs="?", default=os.path.abspath(os.path.dirname(__file__)), help="Repo root (defaults to this file's dir)")
	p.add_argument("--secrets-only", action="store_true", help="Only run secrets scan")
	p.add_argument("--fail-on-pii", action="store_true", help="Exit non-zero if PII heuristics find likely PII in data/clients.csv")
	p.add_argument("--check-sanctions", action="store_true", help="Run sanctions/PEP checks against pipeline and clients (exit non-zero if findings)")
	return p.parse_args()


if __name__ == "__main__":
	args = _parse_args()
	root = os.path.abspath(args.root)
	if args.secrets_only:
		findings = find_potential_secrets(root)
		if findings:
			for fpath, line_no, excerpt in findings:
				print(f"{fpath}:{line_no}: {excerpt}")
			sys.exit(2)
		else:
			print("No likely secrets found.")
			sys.exit(0)
	else:
		print_report(root)
		if args.fail_on_pii:
			# Run PII heuristics and fail if there are likely PII indicators
			clients_csv = os.path.join(root, "data", "clients.csv")
			pii = detect_pii_in_csv(clients_csv)
			emails = pii.get("emails_found", 0)
			phones = pii.get("phones_found", 0)
			cols = pii.get("columns_with_pii_names") or []
			if emails > 0 or phones > 0 or len(cols) > 0:
				print(f"[FAIL] PII heuristics detected emails={emails}, phones={phones}, pii_columns={cols}")
				sys.exit(3)
			else:
				print("[OK] PII heuristics did not detect likely PII in data/clients.csv")
		if args.check_sanctions:
			# Run the sanctions check script and fail if findings are present
			try:
				scripts_dir = os.path.join(root, 'scripts')
				script_path = os.path.join(scripts_dir, 'check_sanctions.py')
				if os.path.exists(script_path):
					proc = __import__('subprocess').run(['python', script_path], capture_output=True, text=True, cwd=root)
					print(proc.stdout)
					if proc.returncode != 0:
						print(proc.stderr)
						print('[FAIL] Sanctions/PEP check returned non-zero exit code')
						sys.exit(proc.returncode)
				else:
					print('[WARN] No scripts/check_sanctions.py found; skipping sanctions check')
			except Exception as e:
				print(f'[WARN] Could not run sanctions check: {e}')

