"""Validator for `data/deal_pipeline.csv`.

Usage:
  python scripts/validate_deal_pipeline.py data/deal_pipeline.csv

Provides basic schema and type checks and prints a short report.
Returns exit code 0 on success, 1 on validation errors.
"""
from __future__ import annotations
import sys
from typing import List
import pandas as pd
import re

REQUIRED_COLUMNS = [
    "id",
    "project_name",
    "company_name",
    "country",
    "stage",
    "lead_source",
    "owner",
    "ask_amount",
    "currency",
    "equity_offered",
    "tags",
    "impact_theme",
    "created_at",
    "notes",
]

ALLOWED_STAGES = {
    "sourced",
    "screening",
    "diligence",
    "term_sheet",
    "negotiation",
    "closed_won",
    "closed_lost",
}

CURRENCY_RE = re.compile(r"^[A-Z]{3}$")


def validate(path: str) -> int:
    """Validate a CSV file at `path`. Returns 0 if OK, 1 if errors found."""
    errors: List[str] = []
    try:
        df = pd.read_csv(path, dtype=str)
    except Exception as e:
        print(f"ERROR: failed to read CSV '{path}': {e}")
        return 1

    cols = list(df.columns)
    missing = [c for c in REQUIRED_COLUMNS if c not in cols]
    if missing:
        errors.append(f"Missing required columns: {missing}")

    # Check unique id
    if "id" in cols:
        ids = df["id"].astype(str)
        dupes = ids[ids.duplicated(keep=False)]
        if not dupes.empty:
            errors.append(f"Duplicate id values found (examples): {dupes.unique()[:5].tolist()}")

    # Check numeric fields
    for col in ("ask_amount", "equity_offered"):
        if col in cols:
            bad = []
            for i, v in df[col].fillna("").items():
                if v == "":
                    continue
                try:
                    float(v)
                except Exception:
                    bad.append(i)
            if bad:
                errors.append(f"Column '{col}' has non-numeric values at rows: {bad[:5]}")

    # Currency format
    if "currency" in cols:
        bad = df["currency"].fillna("").map(lambda x: not bool(CURRENCY_RE.match(x.strip().upper())) if x else False)
        if bad.any():
            rows = df.index[bad].tolist()[:10]
            errors.append(f"Column 'currency' has invalid codes at rows: {rows}")

    # Stage values
    if "stage" in cols:
        bad = df["stage"].fillna("").map(lambda x: x not in ALLOWED_STAGES if x else False)
        if bad.any():
            rows = df.index[bad].tolist()[:10]
            values = df.loc[rows, "stage"].tolist()
            errors.append(f"Column 'stage' has unexpected values at rows {rows}: {values}")

    # created_at parseable
    if "created_at" in cols:
        bad = []
        for i, v in df["created_at"].fillna("").items():
            if v == "":
                continue
            try:
                pd.to_datetime(v)
            except Exception:
                bad.append(i)
        if bad:
            errors.append(f"Column 'created_at' has unparseable datetimes at rows: {bad[:5]}")

    # Notes: PII warning if notes column non-empty
    if "notes" in cols:
        nonempty = df["notes"].fillna("").astype(str).map(lambda x: len(x.strip()) > 0)
        if nonempty.any():
            count = int(nonempty.sum())
            errors.append(f"WARNING: 'notes' column contains free-text entries ({count} rows). May include PII; review before sharing.")

    # Summary
    if not errors:
        print(f"OK: '{path}' passed basic validation ({len(df)} rows, {len(cols)} cols)")
        return 0
    else:
        print(f"Validation report for '{path}':")
        for e in errors:
            print(" - ", e)
        return 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/validate_deal_pipeline.py <path-to-csv>")
        sys.exit(2)
    rc = validate(sys.argv[1])
    sys.exit(rc)
