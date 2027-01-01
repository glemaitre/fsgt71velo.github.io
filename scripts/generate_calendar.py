import locale
from html import escape

import pandas as pd

locale.setlocale(locale.LC_TIME, "fr_FR.UTF-8")

MONTH_TRANSLATION = {
    "January": "Janvier",
    "February": "Février",
    "March": "Mars",
    "April": "Avril",
    "May": "Mai",
    "June": "Juin",
    "July": "Juillet",
    "August": "Août",
    "September": "Septembre",
    "October": "Octobre",
    "November": "Novembre",
    "December": "Décembre",
}
COLOR_TYPE_OF_RACE = {
    "Route": "race-type-route",
    "Championnat": "race-type-championship",
    "Contre-la-montre": "race-type-contre-la-montre",
    "Brevet et randonnée": "race-type-brevet-et-randonnee",
    "Cyclo-cross": "race-type-cyclo-cross",
    "Autres": "race-type-other",
}
COLOR_CIRCUIT_LENGTH = {
    "Circuit < 5km": "race-type-circuit-lt-5km",
    "Circuit >= 5 km": "race-type-circuit-gte-5km",
}
COLOR_DURATION_RACE = {
    "Demi-journée": "race-type-demi-journee",
    "Journée complète": "race-type-journee-complete",
}

SHEET_ID = "1YNkcbR3YMwbw6H-GO43PByu7q8AEeY7uTPXEH2FwmYM"
PREVIEW_SHEET_ID = "1ItHh4M2170hLiTzobIXQoEEyp9uKDFCu7si8JoB9dxQ"
SHEET_CALENDAR = "calendar"
SEASON_YEAR = 2027
URL_CALENDAR = (
    f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/"
    f"tq?tqx=out:csv&sheet={SHEET_CALENDAR}"
)
PREVIEW_URL_CALENDAR = (
    f"https://docs.google.com/spreadsheets/d/{PREVIEW_SHEET_ID}/gviz/"
    f"tq?tqx=out:csv&sheet={SHEET_CALENDAR}"
)
PREVIEW_PAGE_URL = "calendrier-preview/index.html"
PREVIEW_HEADING = f"Calendrier des événements {SEASON_YEAR} — brouillon"
CATEGORY_DETAILS_THRESHOLD = 80


def format_category_content(value):
    """Escape category text and collapse long content into expandable details."""
    if pd.isna(value):
        return ""

    text = str(value)
    content = escape(text).replace("\n", "<br>")
    if len(text) > CATEGORY_DETAILS_THRESHOLD:
        return (
            "<details><summary>Détails : </summary>" f"<div>{content}</div></details>"
        )
    return content


def generate_html_table(df_calendar, include_results=False):
    """Generate the HTML table for the calendar.

    Parameters
    ----------
    df_calendar : pd.DataFrame
        The dataframe containing the calendar data.
    include_results : bool
        Whether to add a column containing the result links.

    Returns
    -------
    str
        The HTML table for the calendar.
    """
    # The `locale` in `month_name` cannot be set when using the GitHub Actions runner
    # So we manually translate the month names. Group by year and month for dates
    # that can span into the next year (e.g. 2027 calendar with a few 2028 dates).
    # Sort by Date so that groupby(..., sort=False) iterates in chronological order
    # (January, February, ... December, then next year); sort=True would order
    # by month name alphabetically (e.g. Août before Janvier).
    df_calendar["Year"] = df_calendar["Date"].dt.year
    df_calendar["Month"] = df_calendar["Date"].dt.month_name().map(MONTH_TRANSLATION)
    df_calendar = df_calendar.sort_values("Date")
    column_count = 5 if include_results else 4
    html_table = (
        '<table class="table" id="calendarTable"><thead><tr>'
        '<th class="text-center">Dates</th>'
        '<th class="text-center">Courses</th>'
        '<th class="text-center">Catégories</th>'
        '<th class="text-center">Club</th>'
    )
    if include_results:
        html_table += '<th class="text-center">Résultats</th>'
    html_table += "</tr></thead><tbody>"
    for (year, month), df_month in df_calendar.groupby(["Year", "Month"], sort=False):
        html_table += (
            f"<tr>"
            f'<td colspan="{column_count}" class="text-center">'
            f"<strong>{month.upper()} {year}</strong></td>"
            "</tr>"
        )
        for _, row in df_month.iterrows():
            html_table += "<tr>"
            class_td_duration = COLOR_DURATION_RACE.get(row["Durée organisation"], "")
            class_attr = f" class='{class_td_duration}'" if class_td_duration else ""
            class_to_duration = " " + class_td_duration if class_td_duration else ""
            html_table += (
                f"<td{class_attr} class='text-center{class_to_duration}'>"
                f"{row['Date'].strftime('%a %d %b %Y').title()}"
                "</td>"
            )
            class_td_type_of_race = COLOR_TYPE_OF_RACE.get(row["Type de course"])
            course_content = row["Course"]
            if pd.notna(row["Affiche"]):
                course_content = (
                    f'<a href="{row["Affiche"]}" target="_blank">{course_content}</a>'
                )
            if pd.notna(row.get("Annulé")):
                course_content = f"<strong>ANNULÉ : </strong><s>{course_content}</s>"
            html_table += (
                f"<td class='text-center {class_td_type_of_race}'>{course_content}</td>"
            )
            class_td_circuit_length = COLOR_CIRCUIT_LENGTH.get(
                row["Longeur circuit"],
            )
            class_to_circuit_length = (
                " " + class_td_circuit_length if class_td_circuit_length else ""
            )
            html_table += (
                f"<td class='text-center{class_to_circuit_length}'>"
                f"{format_category_content(row['Catégories'])}"
                "</td>"
            )
            club = row["Club"] if pd.notna(row["Club"]) else ""
            html_table += f"<td class='text-center'>{club}</td>"
            if include_results:
                results = []
                if pd.notna(row.get("Résultats TC")):
                    results.append(
                        f'<a href="{row["Résultats TC"]}" target="_blank" '
                        f'class="btn btn-sm btn-outline-primary mb-1 mb-md-0 me-md-2">'
                        f'<i class="fas fa-file-alt me-1"></i>Toutes catégories</a>'
                    )
                if pd.notna(row.get("Résultats école")):
                    results.append(
                        f'<a href="{row["Résultats école"]}" target="_blank" '
                        f'class="btn btn-sm btn-outline-primary">'
                        f'<i class="fas fa-child me-1"></i>Écoles de vélo</a>'
                    )
                html_table += (
                    "<td class='text-center'><div class='d-flex flex-column flex-md-row'>"
                    f'{" ".join(results)}</div></td>'
                )
            html_table += "</tr>"
    html_table += "</tbody></table>"
    return html_table


def generate_markdown_webpage(
    filename,
    url_calendar=URL_CALENDAR,
    page_title="Calendrier des événements FSGT 71",
    page_url="calendrier/index.html",
    heading=None,
    include_results=False,
    pdf_filename="calendrier-fsgt71.pdf",
):
    """Generate a calendar webpage, optionally including result links.

    Parameters
    ----------
    filename : str
        The filename to write the markdown webpage to.
    url_calendar : str
        The CSV URL of the calendar spreadsheet.
    page_title : str
        The HTML page title.
    page_url : str
        The output URL of the page.
    heading : str
        The visible page heading. Defaults to the current season calendar.
    include_results : bool
        Whether to add a column containing the result links.
    pdf_filename : str
        The filename used by the PDF download button.
    """
    if heading is None:
        heading = f"Calendrier des événements {SEASON_YEAR}"
    column_count = 5 if include_results else 4

    with open(filename, "w") as f:
        metadata = f"""---
title: {page_title}
url: {page_url}
save_as: {page_url}
template: page
---

"""
        title = f'## <i class="fas fa-calendar-alt fas-title"></i> {heading}\n\n<div class="h2-spacer"></div>\n\n'

        # Search bar, print and download buttons on same row.
        # Print and PDF export use simplified table (black text, white cells) via theme CSS.
        calendar_table = """<div class="mb-3 d-print-none row g-2 align-items-center">
    <div class="col">
        <input type="text"
               class="form-control"
               id="calendarSearch"
               placeholder="Rechercher un événement..."
               aria-label="Rechercher un événement">
    </div>
    <div class="col-auto">
        <div class="dropdown calendar-pdf-dropdown">
            <button type="button" class="btn btn-primary btn-sm dropdown-toggle" id="calendarPdfMenuButton" data-bs-toggle="dropdown" aria-expanded="false" title="Imprimer ou télécharger le calendrier" aria-label="Menu PDF">
                <i class="fas fa-ellipsis-v d-inline d-sm-none" aria-hidden="true"></i>
                <i class="fas fa-file-pdf d-none d-sm-inline-block" aria-hidden="true"></i>
                <span class="d-none d-sm-inline"> PDF</span>
            </button>
            <ul class="dropdown-menu dropdown-menu-end" aria-labelledby="calendarPdfMenuButton">
                <li><a class="dropdown-item" href="#" id="calendarPrintAction"><i class="fas fa-print"></i> Imprimer</a></li>
                <li><a class="dropdown-item" href="#" id="calendarDownloadAction"><i class="fas fa-download"></i> Télécharger</a></li>
            </ul>
        </div>
    </div>
</div>
<script src="https://cdn.jsdelivr.net/npm/jspdf@2.5.2/dist/jspdf.umd.min.js" crossorigin="anonymous"></script>
<script src="https://cdn.jsdelivr.net/npm/jspdf-autotable@3.8.2/dist/jspdf.plugin.autotable.min.js" crossorigin="anonymous"></script>
<script>
document.addEventListener("DOMContentLoaded", function() {
    var tableEl = document.getElementById("calendarTable");

    function expandCalendarDetails() {
        var states = [];
        if (!tableEl) return states;
        tableEl.querySelectorAll("details").forEach(function(detail) {
            states.push({ element: detail, open: detail.open });
            detail.open = true;
        });
        return states;
    }

    function restoreCalendarDetails(states) {
        states.forEach(function(state) { state.element.open = state.open; });
    }

    var printDetailStates = [];
    window.addEventListener("beforeprint", function() {
        printDetailStates = expandCalendarDetails();
    });
    window.addEventListener("afterprint", function() {
        restoreCalendarDetails(printDetailStates);
    });

    var printAction = document.getElementById("calendarPrintAction");
    if (printAction) printAction.addEventListener("click", function(e) { e.preventDefault(); window.print(); });

    var downloadAction = document.getElementById("calendarDownloadAction");
    if (downloadAction && tableEl) {
        downloadAction.addEventListener("click", function(e) {
            e.preventDefault();
            downloadAction.classList.add("disabled");
            var detailStates = expandCalendarDetails();
            try {
                var JsPDFConstructor = (window.jspdf && window.jspdf.jsPDF) || window.jsPDF;
                if (!JsPDFConstructor) {
                    console.error("jsPDF non chargé. Vérifiez que les scripts CDN sont autorisés.");
                    return;
                }
                var doc = new JsPDFConstructor({ orientation: "l", unit: "mm", format: [297, 210] });
                if (typeof doc.autoTable !== "function") {
                    console.error("jsPDF-AutoTable non chargé.");
                    return;
                }
                doc.autoTable({
                    html: "#calendarTable",
                    margin: 12,
                    styles: { fontSize: 7, cellPadding: 2, textColor: [0, 0, 0] },
                    headStyles: { fillColor: [248, 249, 250], textColor: [0, 0, 0] },
                    bodyStyles: { fillColor: [255, 255, 255] },
                    alternateRowStyles: { fillColor: [255, 255, 255] },
                    didParseCell: function(data) {
                        var raw = data.cell.raw;
                        if (raw && raw.getAttribute) {
                            var colSpan = raw.getAttribute("colspan");
                            if (colSpan && parseInt(colSpan, 10) === %%COLUMN_COUNT%%) {
                                data.cell.colSpan = %%COLUMN_COUNT%%;
                                data.cell.styles.halign = "center";
                                return;
                            }
                        }
                        var cellText = typeof data.cell.text === "string" ? data.cell.text : (Array.isArray(data.cell.text) ? (data.cell.text[0] || "") : "");
                        if (data.section === "body" && data.column.index === 0 && cellText && /^[A-ZÉÈÊËÀÂÄÔÛÙÎÏÜÇ]+\s+\d{4}$/.test(String(cellText).trim())) {
                            data.cell.colSpan = %%COLUMN_COUNT%%;
                            data.cell.styles.halign = "center";
                        }
                    }
                });
                doc.save("%%PDF_FILENAME%%");
            } finally {
                restoreCalendarDetails(detailStates);
                downloadAction.classList.remove("disabled");
            }
        });
    }
});
</script>
"""
        calendar_table = calendar_table.replace(
            "%%PDF_FILENAME%%", pdf_filename
        ).replace("%%COLUMN_COUNT%%", str(column_count))
        # Add legend section
        calendar_table += """<div class="mb-3 d-print-none">
    <button class="btn btn-info w-100" type="button" data-bs-toggle="collapse"
    data-bs-target="#legendCollapse" aria-expanded="false"
    aria-controls="legendCollapse">
        <i class="fas fa-info-circle"></i> Guide des codes couleurs des épreuves
        <i class="fas fa-chevron-down"></i>
    </button>
    <div class="collapse" id="legendCollapse">
        <div class="row mt-3">
            <div class="col-md-4">
                <div class="card">
                    <div class="card-header text-center">
                        <strong>Durée de l'épreuve</strong>
                    </div>
                    <div class="card-body">
                        <ul class="list-unstyled mb-0">
"""
        for duration, color in COLOR_DURATION_RACE.items():
            calendar_table += f"""
                            <li><span class="badge {color}">&nbsp;</span> {duration}
                            </li>
"""
        calendar_table += """
                        </ul>
                    </div>
                </div>
            </div>
            <div class="col-md-4">
                <div class="card">
                    <div class="card-header text-center">
                        <strong>Type de course</strong>
                    </div>
                    <div class="card-body">
                        <ul class="list-unstyled mb-0">
"""
        for race_type, color in COLOR_TYPE_OF_RACE.items():
            calendar_table += f"""
                            <li><span class="badge {color}">&nbsp;</span> {race_type}
                            </li>
"""
        calendar_table += """
                        </ul>
                    </div>
                </div>
            </div>
            <div class="col-md-4">
                <div class="card">
                    <div class="card-header text-center">
                        <strong>Longueur du circuit</strong>
                    </div>
                    <div class="card-body">
                        <ul class="list-unstyled mb-0">
"""
        for circuit_length, color in COLOR_CIRCUIT_LENGTH.items():
            calendar_table += f"""
                            <li><span class="badge {color}">&nbsp;</span>
                            {circuit_length}</li>
"""
        calendar_table += """
                        </ul>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>
"""
        df_calendar = pd.read_csv(url_calendar, dayfirst=True, parse_dates=["Date"])
        calendar_table += '<div class="calendar-pdf-wrapper">'
        calendar_table += generate_html_table(
            df_calendar, include_results=include_results
        )
        calendar_table += "</div>"

        f.write(metadata + title + calendar_table)


if __name__ == "__main__":
    """Entry point for the pixi task."""
    generate_markdown_webpage("content/pages/calendar.md")
    generate_markdown_webpage(
        "content/pages/calendar-preview.md",
        url_calendar=PREVIEW_URL_CALENDAR,
        page_title=PREVIEW_HEADING,
        page_url=PREVIEW_PAGE_URL,
        heading=PREVIEW_HEADING,
    )
