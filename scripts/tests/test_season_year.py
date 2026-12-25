from .. import (
    generate_calendar,
    generate_commission_bureau,
    generate_double_licences,
    generate_licences,
    generate_results,
    generate_up_down_category,
)


def test_season_year_is_explicit():
    """Check that generated pages use the explicit 2027 season."""
    assert {
        generate_calendar.SEASON_YEAR,
        generate_results.SEASON_YEAR,
        generate_double_licences.SEASON_YEAR,
        generate_commission_bureau.SEASON_YEAR,
        generate_licences.SEASON_YEAR,
        generate_up_down_category.SEASON_YEAR,
    } == {2027}


def test_calendar_page_uses_season_year(tmp_path, monkeypatch):
    """Check the calendar title without reading the remote calendar."""
    monkeypatch.setattr(generate_calendar.pd, "read_csv", lambda *args, **kwargs: None)
    monkeypatch.setattr(
        generate_calendar, "generate_html_table", lambda df, include_results=False: ""
    )
    output = tmp_path / "calendar.md"

    generate_calendar.generate_markdown_webpage(str(output))

    assert "Calendrier des événements 2027" in output.read_text(encoding="utf-8")


def test_results_page_uses_season_year(tmp_path, monkeypatch):
    """Check the results title without reading the remote calendar."""
    monkeypatch.setattr(generate_results.pd, "read_csv", lambda *args, **kwargs: None)
    monkeypatch.setattr(generate_results, "generate_html_table", lambda df: "")
    output = tmp_path / "results.md"

    generate_results.generate_markdown_webpage(str(output))

    assert "Résultats des courses 2027" in output.read_text(encoding="utf-8")
