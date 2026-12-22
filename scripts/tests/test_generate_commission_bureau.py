from ..generate_commission_bureau import SHEET_ID, SHEET_NAME, URL_SHEET


def test_commission_google_sheet():
    """Check that the bureau page uses the supplied workbook and worksheet."""
    assert SHEET_ID == "1raoiEaU0tU8_QroHCG7XaTXaW6qSLeDM1OwKpQt4cg0"
    assert SHEET_NAME == "Sheet1"
    assert URL_SHEET == (
        "https://docs.google.com/spreadsheets/d/"
        f"{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={SHEET_NAME}"
    )
