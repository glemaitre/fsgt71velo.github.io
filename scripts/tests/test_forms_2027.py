import json
import os
from pathlib import Path

import pandas as pd
import pytest
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from jinja2 import Environment, FileSystemLoader

from .. import (
    generate_double_licences,
    generate_external_riders,
    generate_listing_update_double_licence,
    generate_listing_update_external_riders,
)

EXTERNAL_FORM_URL = "https://forms.gle/cKDRUGpAPGxvf7uUA"
DOUBLE_FORM_URL = "https://forms.gle/Vqbzt1cApStGu4rz5"
REOPEN_LABEL = "1er février 2027 à 00:00"


@pytest.fixture
def service_account_info():
    service_account_json = os.environ.get("GOOGLE_SERVICE_ACCOUNT")
    if not service_account_json:
        pytest.skip("GOOGLE_SERVICE_ACCOUNT environment variable not found")
    return json.loads(service_account_json)


def _sheets_service(service_account_info):
    credentials = Credentials.from_service_account_info(
        service_account_info,
        scopes=["https://www.googleapis.com/auth/spreadsheets.readonly"],
    )
    return build("sheets", "v4", credentials=credentials)


@pytest.mark.parametrize("module", [generate_external_riders, generate_double_licences])
def test_reopening_boundary(module):
    """Check the closure boundary in the Europe/Paris timezone."""
    assert module.forms_closed(pd.Timestamp("2027-01-31 23:59:59", tz="Europe/Paris"))
    assert not module.forms_closed(
        pd.Timestamp("2027-02-01 00:00:00", tz="Europe/Paris")
    )


@pytest.mark.parametrize(
    ("module", "table_id"),
    [
        (generate_external_riders, "externalRidersTable"),
        (generate_double_licences, "doubleLicencesTable"),
    ],
)
def test_closed_page_hides_listing(module, table_id, tmp_path, monkeypatch):
    """Check that direct listing URLs expose no rider table while closed."""
    monkeypatch.setattr(module, "forms_closed", lambda today: True)
    output = tmp_path / f"{table_id}.md"

    module.generate_markdown_webpage(str(output), None)

    content = output.read_text(encoding="utf-8")
    assert REOPEN_LABEL in content
    assert table_id not in content


def test_header_links_follow_closure():
    """Check that navigation hides both forms and listings until reopening."""
    template_dir = Path(__file__).resolve().parents[2] / "theme" / "fsgt" / "templates"
    environment = Environment(loader=FileSystemLoader(str(template_dir)))
    template = environment.get_template("header.html")

    closed = template.render(
        SITEURL="", FORMS_CLOSED=True, FORMS_REOPEN_LABEL=REOPEN_LABEL
    )
    assert REOPEN_LABEL in closed
    assert EXTERNAL_FORM_URL not in closed
    assert DOUBLE_FORM_URL not in closed
    assert "/external_riders/index.html" not in closed
    assert "/double_licences/index.html" not in closed

    opened = template.render(
        SITEURL="", FORMS_CLOSED=False, FORMS_REOPEN_LABEL=REOPEN_LABEL
    )
    assert EXTERNAL_FORM_URL in opened
    assert DOUBLE_FORM_URL in opened
    assert "/external_riders/index.html" in opened
    assert "/double_licences/index.html" in opened
    assert "uy5VccS3JWEVtqGC8" not in opened


@pytest.mark.parametrize(
    "module",
    [generate_listing_update_external_riders, generate_listing_update_double_licence],
)
def test_response_sheet_access(module, service_account_info):
    """Check access to each new response spreadsheet without printing its data."""
    values = module._get_values(_sheets_service(service_account_info))

    assert isinstance(values, list)


def test_external_listing_open_generation(tmp_path, monkeypatch, service_account_info):
    """Validate the new external listing layout in CI while the site is closed."""
    monkeypatch.setattr(generate_external_riders, "forms_closed", lambda today: False)
    output = tmp_path / "external.md"

    generate_external_riders.generate_markdown_webpage(
        str(output), service_account_info
    )

    assert 'id="externalRidersTable"' in output.read_text(encoding="utf-8")


def test_double_listing_open_generation(tmp_path, monkeypatch, service_account_info):
    """Validate the new double-licence listing layout in CI while closed."""
    monkeypatch.setattr(generate_double_licences, "forms_closed", lambda today: False)
    output = tmp_path / "double.md"

    generate_double_licences.generate_markdown_webpage(
        str(output), service_account_info
    )

    assert 'id="doubleLicencesTable"' in output.read_text(encoding="utf-8")
