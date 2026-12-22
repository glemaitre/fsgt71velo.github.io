from .generate_commission_bureau import generate_bureau_page

SHEET_ID = "1LoQLy_Xi4PqZASrXuUzaTjHPGvhnIcUkKAKuxvIGcYM"
SHEET_NAME = "Sheet1"
URL_SHEET = (
    f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/"
    f"tq?tqx=out:csv&sheet={SHEET_NAME}"
)
TITLE = "Comité Cycliste FSGT 71"
PAGE_URL = "comite-bureau"


def main():
    """Generate the committee bureau page from its own Google Sheet."""
    generate_bureau_page(
        "content/pages/comite_bureau.md",
        "scratch/comite_bureau_printable.html",
        URL_SHEET,
        TITLE,
        PAGE_URL,
    )


if __name__ == "__main__":
    main()
