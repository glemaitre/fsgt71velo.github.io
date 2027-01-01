import pandas as pd
import pytest

from ..generate_calendar import (
    CATEGORY_DETAILS_THRESHOLD,
    COLOR_CIRCUIT_LENGTH,
    COLOR_DURATION_RACE,
    COLOR_TYPE_OF_RACE,
    PREVIEW_HEADING,
    PREVIEW_PAGE_URL,
    PREVIEW_SHEET_ID,
    PREVIEW_URL_CALENDAR,
    SHEET_CALENDAR,
    SHEET_ID,
    URL_CALENDAR,
    format_category_content,
    generate_html_table,
    generate_markdown_webpage,
)


def test_format_category_content():
    """Check short, multiline, missing, and HTML-like category content."""
    assert format_category_content(pd.NA) == ""
    assert format_category_content("Masters") == "Masters"
    assert format_category_content("Cadets\nMinimes") == "Cadets<br>Minimes"
    assert format_category_content("<b>Masters</b>") == "&lt;b&gt;Masters&lt;/b&gt;"
    assert format_category_content("x" * CATEGORY_DETAILS_THRESHOLD) == (
        "x" * CATEGORY_DETAILS_THRESHOLD
    )


def test_format_category_content_collapses_long_text():
    """Check that long content is preserved inside expandable details."""
    text = "1ère course :\n" + "x" * CATEGORY_DETAILS_THRESHOLD
    content = format_category_content(text)

    assert content.startswith("<details><summary>Détails : </summary><div>")
    assert content.endswith("</div></details>")
    assert "1ère course :<br>" in content
    assert "x" * CATEGORY_DETAILS_THRESHOLD in content


def test_calendar_google_sheet():
    """Check that the id, sheet, and URL are correct."""
    assert SHEET_ID == "1YNkcbR3YMwbw6H-GO43PByu7q8AEeY7uTPXEH2FwmYM"
    assert SHEET_CALENDAR == "calendar"
    assert URL_CALENDAR == (
        f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/"
        f"tq?tqx=out:csv&sheet={SHEET_CALENDAR}"
    )


def test_preview_calendar_google_sheet():
    """Check that the preview uses its own sheet and output URL."""
    assert PREVIEW_SHEET_ID == "1ItHh4M2170hLiTzobIXQoEEyp9uKDFCu7si8JoB9dxQ"
    assert PREVIEW_URL_CALENDAR == (
        f"https://docs.google.com/spreadsheets/d/{PREVIEW_SHEET_ID}/gviz/"
        f"tq?tqx=out:csv&sheet={SHEET_CALENDAR}"
    )
    assert PREVIEW_PAGE_URL == "calendrier-preview/index.html"
    assert PREVIEW_HEADING == "Calendrier des événements 2027 — brouillon"


@pytest.mark.parametrize(
    "url_calendar",
    [URL_CALENDAR, PREVIEW_URL_CALENDAR],
    ids=["production", "preview"],
)
def test_calendar_dataframe(url_calendar):
    """Check that the loaded dataframe contains the expected information to build the
    HTML page.
    """
    df_calendar = pd.read_csv(url_calendar, dayfirst=True, parse_dates=["Date"])

    expected_columns = [
        "Date",
        "Durée organisation",
        "Course",
        "Type de course",
        "Longeur circuit",
        "Catégories",
        "Club",
        "Affiche",
        "Résultats TC",
        "Résultats école",
    ]
    for col in expected_columns:
        assert (
            col in df_calendar.columns
        ), f"Column {col} is missing in the calendar dataframe"

    assert pd.api.types.is_datetime64_any_dtype(
        df_calendar["Date"]
    ), "The 'Date' column should be a datetime object"

    expected_duration = list(COLOR_DURATION_RACE.keys())
    for duration in df_calendar["Durée organisation"].unique():
        if pd.isna(duration):
            # we accept empty duration
            continue
        assert (
            duration in expected_duration
        ), f"Unexpected duration: {duration}. Should be one of {expected_duration}"

    expected_type_of_race = list(COLOR_TYPE_OF_RACE.keys())
    for type_of_race in df_calendar["Type de course"].unique():
        assert type_of_race in expected_type_of_race, (
            f"Unexpected type of race: {type_of_race}. Should be one of "
            f"{expected_type_of_race}"
        )

    expected_circuit_length = list(COLOR_CIRCUIT_LENGTH.keys())
    for circuit_length in df_calendar["Longeur circuit"].unique():
        if pd.isna(circuit_length):
            # we accept empty circuit length
            continue
        assert circuit_length in expected_circuit_length, (
            f"Unexpected circuit length: {circuit_length}. Should be one of "
            f"{expected_circuit_length}"
        )


def test_generate_html_table():
    """Check that we generate a sensible HTML table."""
    df_calendar = pd.read_csv(URL_CALENDAR, dayfirst=True, parse_dates=["Date"])
    html_table = generate_html_table(df_calendar)

    # check the header
    header = (
        '<table class="table" id="calendarTable"><thead><tr>'
        '<th class="text-center">Dates</th>'
        '<th class="text-center">Courses</th>'
        '<th class="text-center">Catégories</th>'
        '<th class="text-center">Club</th>'
        "</tr></thead>"
        "<tbody>"
    )
    assert html_table.startswith(header)
    end_table = "</tbody></table>"
    assert html_table.endswith(end_table)


def test_generate_preview_markdown_webpage(tmp_path):
    """Check that the preview page is rendered at its separate URL."""
    filename = tmp_path / "calendar-preview.md"
    generate_markdown_webpage(
        filename,
        url_calendar=PREVIEW_URL_CALENDAR,
        page_title=PREVIEW_HEADING,
        page_url=PREVIEW_PAGE_URL,
        heading=PREVIEW_HEADING,
    )

    content = filename.read_text(encoding="utf-8")
    assert f"title: {PREVIEW_HEADING}" in content
    assert f"url: {PREVIEW_PAGE_URL}" in content
    assert f"save_as: {PREVIEW_PAGE_URL}" in content
    assert PREVIEW_HEADING in content
    assert '<table class="table" id="calendarTable">' in content


def test_generate_html_table_includes_year_in_headers_and_dates():
    """Check that section headers and date cells include the year (for calendars
    spanning two years)."""
    df = pd.DataFrame(
        [
            {
                "Date": pd.Timestamp("2026-03-15"),
                "Durée organisation": "Demi-journée",
                "Course": "Course test 2026",
                "Type de course": "Route",
                "Longeur circuit": "Circuit >= 5 km",
                "Catégories": "Masters",
                "Club": "Club A",
                "Affiche": pd.NA,
                "Résultats TC": pd.NA,
                "Résultats école": pd.NA,
                "Annulé": pd.NA,
            },
            {
                "Date": pd.Timestamp("2027-01-10"),
                "Durée organisation": "Journée complète",
                "Course": "Course test 2027",
                "Type de course": "Contre-la-montre",
                "Longeur circuit": "Circuit < 5km",
                "Catégories": "Tous",
                "Club": "Club B",
                "Affiche": pd.NA,
                "Résultats TC": pd.NA,
                "Résultats école": pd.NA,
                "Annulé": pd.NA,
            },
        ]
    )
    html_table = generate_html_table(df)

    # Section headers must include year (e.g. "MARS 2026", "JANVIER 2027")
    assert "MARS 2026" in html_table
    assert "JANVIER 2027" in html_table

    # Date cells must include year (e.g. "Mar 15 Mar 2026")
    assert "2026" in html_table
    assert "2027" in html_table

    # Section headers must appear in chronological order (month order: Jan, Feb, ... Dec)
    # Use data in "wrong" order: Jan 2027 then Dec 2026; output must be Dec 2026 then Jan 2027
    df_reversed = pd.DataFrame(
        [
            {
                "Date": pd.Timestamp("2027-01-10"),
                "Durée organisation": "Demi-journée",
                "Course": "Course 2027",
                "Type de course": "Route",
                "Longeur circuit": "Circuit >= 5 km",
                "Catégories": "Tous",
                "Club": "Club B",
                "Affiche": pd.NA,
                "Résultats TC": pd.NA,
                "Résultats école": pd.NA,
                "Annulé": pd.NA,
            },
            {
                "Date": pd.Timestamp("2026-12-05"),
                "Durée organisation": "Journée complète",
                "Course": "Course 2026",
                "Type de course": "Contre-la-montre",
                "Longeur circuit": "Circuit < 5km",
                "Catégories": "Masters",
                "Club": "Club A",
                "Affiche": pd.NA,
                "Résultats TC": pd.NA,
                "Résultats école": pd.NA,
                "Annulé": pd.NA,
            },
        ]
    )
    html_reversed = generate_html_table(df_reversed)
    # DECEMBRE 2026 must appear before JANVIER 2027
    pos_dec_2026 = html_reversed.find("DÉCEMBRE 2026")
    pos_jan_2027 = html_reversed.find("JANVIER 2027")
    assert pos_dec_2026 != -1 and pos_jan_2027 != -1 and pos_dec_2026 < pos_jan_2027
