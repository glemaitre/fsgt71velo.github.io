import pandas as pd

from .. import generate_report
from ..generate_report import (
    format_date_from_filename,
)


def test_format_date_from_filename():
    """Check that we properly format the date from the filename."""
    assert format_date_from_filename("01_01_2024.pdf") == "1 Janvier 2024"
    assert format_date_from_filename("01_02_2024.pdf") == "1 Février 2024"


def test_reports_hidden_behind_password_gate(monkeypatch, tmp_path):
    """Check that the report listing is only shown after entering the password."""
    df = pd.DataFrame(
        {
            "year": ["2024"],
            "filename": ["01_02_2024.pdf"],
            "file_id": ["abc"],
            "drive_url": ["https://drive.google.com/file/d/abc/view"],
        }
    )
    monkeypatch.setattr(generate_report, "list_pdf_files", lambda info: df)

    webpage = tmp_path / "rapport.md"
    generate_report.generate_markdown_webpage(webpage, service_account_info={})
    content = webpage.read_text()

    assert '<div id="report-list" hidden>' in content
    assert generate_report.REPORT_PASSWORD in content
    assert "https://drive.google.com/file/d/abc/view" in content
