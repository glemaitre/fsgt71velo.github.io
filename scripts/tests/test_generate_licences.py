import json
import os
import re

import pandas as pd
import pytest

from .. import generate_licences


@pytest.fixture
def service_account_info():
    service_account_json = os.environ.get("GOOGLE_SERVICE_ACCOUNT")
    if not service_account_json:
        pytest.skip("GOOGLE_SERVICE_ACCOUNT environment variable not found")
    return json.loads(service_account_json)


def _row(nom, date, category_2026, category_2027, change=pd.NA):
    return {
        "Nom": nom,
        "Prénom": "Test",
        "Club": "Club test",
        "Date": date,
        2026: category_2026,
        2027: category_2027,
        "M/D": change,
    }


def test_licence_source_and_season():
    """Check that the listing reads the 2027 workbook and column."""
    assert generate_licences.SHEET_ID == "1vXY6xaDG4NpnGr119Vi-2xvX_aC6YYkp"
    assert generate_licences.SEASON_YEAR == 2027


def test_filter_keeps_only_validated_2027_rows():
    """Check that old and incomplete registrations are not published."""
    df = pd.DataFrame(
        [
            _row("VALID", pd.Timestamp("2026-12-01"), "5", "6"),
            _row("OLD", pd.Timestamp("2026-12-01"), "5", pd.NA),
            _row("NO_DATE", pd.NaT, "5", "6"),
            _row(pd.NA, pd.Timestamp("2026-12-01"), "5", "6"),
        ]
    )

    filtered = generate_licences._filter_licences(df)

    assert filtered["Nom"].tolist() == ["VALID"]


def test_html_uses_2027_category_and_md_override():
    """Check the displayed category and the manual M/D override."""
    df = pd.DataFrame(
        [
            _row("ALPHA", pd.Timestamp("2026-12-01"), "1", "6"),
            _row("BETA", pd.Timestamp("2026-12-01"), "1", "5", 4.0),
        ]
    )

    html = generate_licences.generate_html_table(df)

    assert "<tr><td>ALPHA</td><td>Test</td><td>Club test</td><td>6</td></tr>" in html
    assert "<tr><td>BETA</td><td>Test</td><td>Club test</td><td>4</td></tr>" in html


def test_real_workbook_generates_non_empty_2027_listing(tmp_path, service_account_info):
    """Check the real listing in CI without exposing rider information."""
    output = tmp_path / "licences.md"

    generate_licences.generate_markdown_webpage(str(output), service_account_info)

    content = output.read_text(encoding="utf-8")
    assert "title: Listing coureurs FSGT 2027" in content
    assert "Listing des licenciés FSGT 2027" in content
    match = re.search(r"Il y a actuellement\s*<strong>(\d+) coureurs</strong>", content)
    assert match is not None
    n_riders = int(match.group(1))
    assert n_riders > 0
    assert content.count("<tr>") == n_riders + 1
