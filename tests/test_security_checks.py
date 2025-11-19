import os
import sys
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from overarching_security import check_csv_schema, detect_pii_in_csv


def test_check_csv_schema_fixture():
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
    fixture = os.path.join(str(ROOT), "data", "clients_fixture.csv")
    ok, missing = check_csv_schema(fixture, expected)
    assert ok is True
    assert missing == []


def test_detect_pii_in_csv_fixture():
    fixture = os.path.join(str(ROOT), "data", "clients_fixture.csv")
    summary = detect_pii_in_csv(fixture)
    # check the heuristic detected rows and at least one email and phone
    assert summary.get("rows") == 2
    assert summary.get("emails_found") >= 2
    assert summary.get("phones_found") >= 2
    assert "email" in [c.lower() for c in summary.get("columns_with_pii_names", [])]
