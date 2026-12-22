import pandas as pd

from .. import generate_up_down_category


def _row(nom, date, category_2026, category_2027, change):
    return {
        "Nom": nom,
        "Prénom": "Test",
        "Club": "Club test",
        "Numéro": "123",
        "Date": date,
        2026: category_2026,
        2027: category_2027,
        "M/D": change,
    }


def test_up_down_source_and_season():
    """Check that the listing reads the 2027 workbook and column."""
    assert generate_up_down_category.SHEET_ID == "1vXY6xaDG4NpnGr119Vi-2xvX_aC6YYkp"
    assert generate_up_down_category.SEASON_YEAR == 2027


def test_filter_requires_2027_category_and_change():
    """Check that old rows and rows without an M/D change are excluded."""
    df = pd.DataFrame(
        [
            _row("VALID", pd.Timestamp("2026-12-01"), "5", "6", "5"),
            _row("OLD", pd.Timestamp("2026-12-01"), "5", pd.NA, "4"),
            _row("NO_CHANGE", pd.Timestamp("2026-12-01"), "5", "6", pd.NA),
            _row("NO_DATE", pd.NaT, "5", "6", "5"),
        ]
    )

    filtered = generate_up_down_category._filter_licences(df)

    assert filtered["Nom"].tolist() == ["VALID"]


def test_html_uses_2027_original_category():
    """Check category direction using the 2027 rather than 2026 column."""
    df = pd.DataFrame(
        [
            _row("UP", pd.Timestamp("2026-12-01"), "1", "6", "5"),
            _row("DOWN", pd.Timestamp("2026-12-01"), "1", "5", "6"),
        ]
    )

    html = generate_up_down_category.generate_html_table(df)

    assert (
        '<tr class="category-up"><td>UP</td><td>Test</td><td>Club test</td>'
        "<td>123</td><td>6</td><td>5</td>"
    ) in html
    assert (
        '<tr class="category-down"><td>DOWN</td><td>Test</td><td>Club test</td>'
        "<td>123</td><td>5</td><td>6</td>"
    ) in html
    assert html.count("fa-arrow-up") == 1
    assert html.count("fa-arrow-down") == 1
