import pandas as pd

from .. import generate_archive_results as archive
from .. import generate_calendar as calendar


def _event_row(date, course, has_results=True):
    """Create an event like those in old archives, without the Annulé column."""
    return {
        "Date": pd.Timestamp(date),
        "Durée organisation": "Demi-journée",
        "Course": course,
        "Type de course": "Route",
        "Longeur circuit": "Circuit >= 5 km",
        "Catégories": "Masters",
        "Club": "Club test",
        "Affiche": "https://example.com/affiche",
        "Résultats TC": ("https://example.com/results-tc" if has_results else pd.NA),
        "Résultats école": (
            "https://example.com/results-ecole" if has_results else pd.NA
        ),
    }


def test_2026_calendar_is_archived():
    """Check that the previous season keeps its original calendar source."""
    assert archive.SHEETS_ID["2026"] == "1Nrau-4Qwbp91pQ8fSi7HCf-OsL67-b2JcKIvnimh2F8"


def test_archive_combines_calendar_posters_and_results(tmp_path, monkeypatch):
    """Check that the archive keeps every event and uses the calendar design."""
    df = pd.DataFrame(
        [
            _event_row("2026-03-15", "Course avec résultats"),
            _event_row("2026-04-15", "Course sans résultats", has_results=False),
        ]
    )
    urls = []

    def fake_read_csv(url, **kwargs):
        urls.append(url)
        return df.copy()

    monkeypatch.setattr(calendar.pd, "read_csv", fake_read_csv)
    output = tmp_path / "archive.md"

    archive.generate_markdown_webpage(str(output), "2026", "sheet-id")

    html = output.read_text(encoding="utf-8")
    assert urls == [archive.URL_CALENDAR.format(SHEET_ID="sheet-id")]
    assert "title: Archive FSGT 71 - 2026" in html
    assert "url: resultats/2026.html" in html
    assert "Calendrier, affiches et résultats 2026" in html
    assert 'id="calendarSearch"' in html
    assert 'id="legendCollapse"' in html
    assert 'id="calendarPrintAction"' in html
    assert 'doc.save("archive-fsgt71-2026.pdf");' in html
    assert '<th class="text-center">Résultats</th>' in html
    assert 'colspan="5"' in html
    assert "Course avec résultats" in html
    assert "Course sans résultats" in html
    assert "text-center race-type-route" in html
    assert 'href="https://example.com/affiche"' in html
    assert 'href="https://example.com/results-tc"' in html
    assert 'href="https://example.com/results-ecole"' in html
    assert "%%COLUMN_COUNT%%" not in html
    assert "%%PDF_FILENAME%%" not in html


def test_archive_separates_years_and_sorts_chronologically():
    """Check that an archive can span two calendar years without mixing months."""
    df = pd.DataFrame(
        [
            _event_row("2027-01-15", "Course Jan 2027", has_results=False),
            _event_row("2026-01-10", "Course Jan 2026", has_results=False),
            _event_row("2026-12-05", "Course Dec 2026", has_results=False),
        ]
    )

    html = calendar.generate_html_table(df, include_results=True)

    assert "JANVIER 2026" in html
    assert "DÉCEMBRE 2026" in html
    assert "JANVIER 2027" in html
    assert html.count("<strong>JANVIER") == 2
    assert html.index("Course Jan 2026") < html.index("Course Dec 2026")
    assert html.index("Course Dec 2026") < html.index("Course Jan 2027")
    assert "2026</td>" in html
    assert "2027</td>" in html
