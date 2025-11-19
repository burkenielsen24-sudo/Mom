"""Simple financial tools: NPV and IRR from a CSV of cashflows.

CSV format: first column `period` (0,1,2,... or date strings), second column `cashflow` (negative for investments, positive for returns).

Usage:
  python tools/financial_model.py data/financials_fixture.csv --rate 0.10
"""
from __future__ import annotations

import argparse
import csv
import math
from typing import List


def read_cashflows(path: str) -> List[float]:
    cf = []
    with open(path, "r", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        headers = next(reader, None)
        for row in reader:
            if not row:
                continue
            # assume cashflow is second column
            val = float(row[1])
            cf.append(val)
    return cf


def npv(rate: float, cashflows: List[float]) -> float:
    total = 0.0
    for t, c in enumerate(cashflows):
        total += c / ((1 + rate) ** t)
    return total


def irr(cashflows: List[float], guess: float = 0.1) -> float:
    # Newton-Raphson for IRR
    rate = guess
    for _ in range(100):
        npv_val = 0.0
        d_npv = 0.0
        for t, c in enumerate(cashflows):
            npv_val += c / ((1 + rate) ** t)
            if t > 0:
                d_npv += -t * c / ((1 + rate) ** (t + 1))
        if abs(d_npv) < 1e-12:
            break
        new_rate = rate - npv_val / d_npv
        if math.isfinite(new_rate) and abs(new_rate - rate) > 1e-12:
            rate = new_rate
        else:
            break
    return rate


def cli():
    p = argparse.ArgumentParser()
    p.add_argument("csv", help="CSV with cashflows")
    p.add_argument("--rate", type=float, default=0.10, help="Discount rate for NPV (e.g., 0.10)")
    args = p.parse_args()
    cashflows = read_cashflows(args.csv)
    print(f"Read {len(cashflows)} periods")
    v = npv(args.rate, cashflows)
    print(f"NPV @ {args.rate*100:.2f}% = {v:,.2f}")
    try:
        r = irr(cashflows)
        print(f"IRR = {r*100:.2f}%")
    except Exception as e:
        print(f"IRR computation failed: {e}")


if __name__ == "__main__":
    cli()
