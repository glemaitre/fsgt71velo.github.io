from .. import generate_comite_bureau as comite
from .. import generate_commission_bureau as commission


def test_comite_google_sheet():
    """Check that the committee bureau uses its own workbook and worksheet."""
    assert comite.SHEET_ID == "1LoQLy_Xi4PqZASrXuUzaTjHPGvhnIcUkKAKuxvIGcYM"
    assert comite.SHEET_NAME == "Sheet1"
    assert comite.URL_SHEET == (
        "https://docs.google.com/spreadsheets/d/"
        f"{comite.SHEET_ID}/gviz/tq?tqx=out:csv&sheet={comite.SHEET_NAME}"
    )
    assert comite.URL_SHEET != commission.URL_SHEET


def test_comite_page_configuration(monkeypatch):
    """Check the output paths and title passed to the shared generator."""
    calls = []
    monkeypatch.setattr(
        comite, "generate_bureau_page", lambda *args: calls.append(args)
    )

    comite.main()

    assert calls == [
        (
            "content/pages/comite_bureau.md",
            "scratch/comite_bureau_printable.html",
            comite.URL_SHEET,
            "Comité Cycliste FSGT 71",
            "comite-bureau",
        )
    ]
