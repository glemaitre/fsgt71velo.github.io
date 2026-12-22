import pandas as pd

from ..generate_archive_results import SHEETS_ID, generate_html_table


def _result_row(date, course):
    return {
        "Date": pd.Timestamp(date),
        "Course": course,
        "Club": "Club test",
        "Résultats TC": "https://example.com/results",
        "Résultats école": pd.NA,
    }


def test_2026_calendar_is_archived():
    """Check that the previous season keeps its original calendar source."""
    assert SHEETS_ID["2026"] == "1Nrau-4Qwbp91pQ8fSi7HCf-OsL67-b2JcKIvnimh2F8"


def test_archive_separates_years_and_sorts_chronologically():
    """Check that an archive can span two calendar years without mixing months."""
    df = pd.DataFrame(
        [
            _result_row("2027-01-15", "Course Jan 2027"),
            _result_row("2026-01-10", "Course Jan 2026"),
            _result_row("2026-12-05", "Course Dec 2026"),
        ]
    )

    html = generate_html_table(df)

    assert "JANVIER 2026" in html
    assert "DÉCEMBRE 2026" in html
    assert "JANVIER 2027" in html
    assert html.count("<strong>JANVIER") == 2
    assert html.index("Course Jan 2026") < html.index("Course Dec 2026")
    assert html.index("Course Dec 2026") < html.index("Course Jan 2027")
    assert "2026</td>" in html
    assert "2027</td>" in html
