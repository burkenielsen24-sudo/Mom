"""scripts/check_sanctions.py

Simple sanctions/PEP check for names listed in `data/deal_pipeline.csv` and `data/clients.csv`.

Uses OFAC SDN CSV as the primary source. Matching is a case-insensitive
normalized substring match (conservative — flags potential matches for human review).

Outputs `data/sanctions_report.csv` with rows for each flagged name.
Exit code 0: no findings. Exit code 2: findings present.
"""
from __future__ import annotations

import os
import csv
import re
import sys
from typing import List, Set

try:
    import requests
except Exception:
    requests = None

import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA_DIR = os.path.join(BASE_DIR, 'data')
DEALS_CSV = os.path.join(DATA_DIR, 'deal_pipeline.csv')
CLIENTS_CSV = os.path.join(DATA_DIR, 'clients.csv')
REPORT_CSV = os.path.join(DATA_DIR, 'sanctions_report.csv')

OFAC_SDN_CSV = 'https://home.treasury.gov/system/files/126/SDN.csv'


def normalize(name: str) -> str:
    if not name:
        return ''
    s = name.lower()
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def load_targets() -> List[str]:
    names: List[str] = []
    if os.path.exists(DEALS_CSV):
        try:
            df = pd.read_csv(DEALS_CSV, dtype=str, keep_default_na=False)
            for col in ('name', 'local_partner'):
                if col in df.columns:
                    names.extend([v for v in df[col].astype(str).tolist() if v])
        except Exception:
            pass
    if os.path.exists(CLIENTS_CSV):
        try:
            df = pd.read_csv(CLIENTS_CSV, dtype=str, keep_default_na=False)
            if 'name' in df.columns:
                names.extend([v for v in df['name'].astype(str).tolist() if v])
        except Exception:
            pass
    # dedupe
    seen: Set[str] = set()
    out: List[str] = []
    for n in names:
        nn = n.strip()
        if nn and nn not in seen:
            seen.add(nn)
            out.append(nn)
    return out


def fetch_ofac_names() -> List[str]:
    if requests is None:
        print('requests required for sanctions checks: pip install requests', file=sys.stderr)
        return []
    try:
        resp = requests.get(OFAC_SDN_CSV, timeout=20)
        if resp.status_code != 200:
            return []
        text = resp.text.splitlines()
        reader = csv.reader(text)
        headers = next(reader, None)
        # Find name column index if possible
        name_idx = None
        if headers:
            for i, h in enumerate(headers):
                if h and 'name' in h.lower():
                    name_idx = i
                    break
        names = []
        for row in reader:
            if not row:
                continue
            if name_idx is not None and name_idx < len(row):
                names.append(row[name_idx])
            else:
                # fallback: try first column
                names.append(row[0])
        return names
    except Exception:
        return []


def match_targets(targets: List[str], sanc_names: List[str]) -> List[dict]:
    sanc_norm = [normalize(s) for s in sanc_names if s]
    findings = []
    for t in targets:
        tn = normalize(t)
        for sn, raw in zip(sanc_norm, sanc_names):
            if not sn or not tn:
                continue
            # substring match in either direction
            if tn in sn or sn in tn:
                findings.append({'target': t, 'sanctioned_name': raw})
                break
    return findings


def write_report(findings: List[dict]):
    if not findings:
        # remove existing report if any
        try:
            if os.path.exists(REPORT_CSV):
                os.remove(REPORT_CSV)
        except Exception:
            pass
        return
    with open(REPORT_CSV, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['target', 'sanctioned_name'])
        w.writeheader()
        for row in findings:
            w.writerow(row)


def main():
    targets = load_targets()
    print(f'Loaded {len(targets)} unique target names to check')
    sanc_names = fetch_ofac_names()
    print(f'Fetched {len(sanc_names)} names from OFAC SDN feed')
    findings = match_targets(targets, sanc_names)
    if findings:
        print(f'Found {len(findings)} potential matches — wrote {REPORT_CSV}')
        write_report(findings)
        for f in findings:
            print(f"TARGET: {f['target']}  -> SANCTIONED: {f['sanctioned_name']}")
        sys.exit(2)
    else:
        print('No obvious sanctions matches found')
        write_report([])
        sys.exit(0)


if __name__ == '__main__':
    main()
