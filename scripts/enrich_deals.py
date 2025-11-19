"""scripts/enrich_deals.py

Enrich `data/deal_pipeline.csv` rows using OpenCorporates and exchangerate.host.

Outputs `data/deal_pipeline_enriched.csv` with extra columns:
- company_number, jurisdiction_code, incorporation_date, registry_url,
- fx_rate (USD->local), ticket_local_currency

Usage:
  python scripts/enrich_deals.py

Optional env vars:
  OPEN_CORPORATES_API_KEY  - if you have an OC API key, set it to increase rate limits.
"""
from __future__ import annotations

import os
import time
import csv
import json
from typing import Dict, Any

try:
    import requests
except Exception:
    requests = None

import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA_DIR = os.path.join(BASE_DIR, 'data')
IN_PATH = os.path.join(DATA_DIR, 'deal_pipeline.csv')
OUT_PATH = os.path.join(DATA_DIR, 'deal_pipeline_enriched.csv')

COUNTRY_TO_CURRENCY = {
    'Kenya': 'KES',
    'Liberia': 'LRD',
    'Nigeria': 'NGN',
    'Ghana': 'GHS',
    'India': 'INR',
    'United States': 'USD',
}

OC_BASE = 'https://api.opencorporates.com/v0.4'


def search_opencorporates(name: str, api_key: str | None = None) -> Dict[str, Any]:
    if requests is None:
        raise RuntimeError('requests is required: pip install requests')
    params = {'q': name}
    headers = {}
    if api_key:
        params['api_token'] = api_key
    url = f"{OC_BASE}/companies/search"
    resp = requests.get(url, params=params, headers=headers, timeout=15)
    if resp.status_code != 200:
        return {}
    data = resp.json()
    if 'results' in data and data['results'].get('companies'):
        comp = data['results']['companies'][0]['company']
        return comp
    return {}


def get_fx_rate(to_currency: str) -> float:
    if requests is None:
        raise RuntimeError('requests is required: pip install requests')
    if to_currency == 'USD':
        return 1.0
    url = 'https://api.exchangerate.host/latest'
    params = {'base': 'USD', 'symbols': to_currency}
    resp = requests.get(url, params=params, timeout=10)
    if resp.status_code != 200:
        return 1.0
    data = resp.json()
    rate = data.get('rates', {}).get(to_currency)
    return float(rate) if rate else 1.0


def enrich_row(row: Dict[str, str], oc_key: str | None) -> Dict[str, str]:
    out = dict(row)
    name = row.get('name') or ''
    country = row.get('country') or ''
    currency = COUNTRY_TO_CURRENCY.get(country, 'USD')
    # OpenCorporates
    try:
        comp = search_opencorporates(name, oc_key)
        out['company_number'] = comp.get('company_number', '')
        out['jurisdiction_code'] = comp.get('jurisdiction_code', '')
        out['incorporation_date'] = comp.get('incorporation_date', '')
        out['registry_url'] = comp.get('opencorporates_url', '')
    except Exception:
        out['company_number'] = ''
        out['jurisdiction_code'] = ''
        out['incorporation_date'] = ''
        out['registry_url'] = ''
    # FX
    try:
        rate = get_fx_rate(currency)
        out['fx_rate'] = rate
        try:
            usd_ticket = float(row.get('ticket_size') or 0)
        except Exception:
            usd_ticket = 0.0
        out['ticket_local_currency'] = round(usd_ticket * rate, 2)
    except Exception:
        out['fx_rate'] = 1.0
        out['ticket_local_currency'] = row.get('ticket_size', '')
    return out


def main():
    if not os.path.exists(IN_PATH):
        print('No deal_pipeline.csv found at', IN_PATH)
        return
    df = pd.read_csv(IN_PATH, dtype=str, keep_default_na=False)
    oc_key = os.environ.get('OPEN_CORPORATES_API_KEY')
    enriched = []
    for i, row in df.iterrows():
        print(f'Enriching {i+1}/{len(df)}: {row.get("name")}')
        out = enrich_row(row.to_dict(), oc_key)
        enriched.append(out)
        time.sleep(1.0)  # be polite with external APIs
    out_df = pd.DataFrame(enriched)
    out_df.to_csv(OUT_PATH, index=False, quoting=csv.QUOTE_MINIMAL)
    print('Wrote enriched pipeline to', OUT_PATH)


if __name__ == '__main__':
    main()
