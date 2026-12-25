from .generate_calendar import generate_markdown_webpage as generate_calendar_webpage

# Calendars from 2026 to 2020
SHEETS_ID = {
    "2026": "1Nrau-4Qwbp91pQ8fSi7HCf-OsL67-b2JcKIvnimh2F8",
    "2025": "1SO2i9TXqQL9wSFTjE-GLRONtXmXfvcQ5kYckTm6fY4M",
    "2024": "14m1CGSv-_TaQXwQWf-8foIShbc5NdhMppZ8pOD513qY",
    "2023": "1pY9Xb3aYTNTPrzxhAsI43nQceGJYNYdCpqr1oINb2-g",
    "2022": "11UB3aazn4lnCTXpeVnchWmhf0Go5x9yl8dmcbOn_ysg",
    "2021": "10DasdhRIGPElirsxeJmtVo41nO71mAKJ_8P0AqxE0ko",
    "2020": "1hcuMCqaD-Qu6jEAbMgDYx-YOfOtrrA5QSbZij_CQCFY",
}
URL_CALENDAR = (
    "https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/"
    "tq?tqx=out:csv&sheet=calendar"
)


def generate_markdown_webpage(filename, year, sheet_id):
    """Generate a full calendar archive with poster and result links."""
    generate_calendar_webpage(
        filename,
        url_calendar=URL_CALENDAR.format(SHEET_ID=sheet_id),
        page_title=f"Archive FSGT 71 - {year}",
        page_url=f"resultats/{year}.html",
        heading=f"Calendrier, affiches et résultats {year}",
        include_results=True,
        pdf_filename=f"archive-fsgt71-{year}.pdf",
    )


if __name__ == "__main__":
    """Entry point for the pixi task."""
    for year, sheet_id in SHEETS_ID.items():
        generate_markdown_webpage(f"content/pages/results{year}.md", year, sheet_id)
