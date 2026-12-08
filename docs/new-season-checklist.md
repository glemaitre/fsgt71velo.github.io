# Preparing a new season (checklist)

Companion to the "Mise à jour du site web pour une nouvelle saison" section in
`README.md` (prose). This file is the actionable version: every hardcoded ID/slot and
where it lives. Values below are the **2026** ones — for the next season, replace them.

Reference run: 2026 season was prepared 2025-12-29 → 2026-02-03.

| Commit | Date | What |
| --- | --- | --- |
| `1712ec887` | 2025-12-29 | calendar sheet ID + dynamic year in title + archive `SHEETS_ID` + README section |
| `cde63b139` | 2025-12-29 | results sheet ID + dynamic year in title + test |
| `4fc035270`, `bc72ae10b` | 2025-12-31 | off-season freeze: disable buttons/navbar links, "en cours de mise à jour" banner |
| `817a0cee6` | 2025-12-31 | insurance PDFs commented out on `organisation` page |
| `c79da1236` | 2025-12-31 | new Google Forms response sheets, new listing workbooks, licences sheet + year column |
| `6e1a25e7f` | 2026-01-27 | go live: re-enable links, new form URLs, banner removed |
| `259a21e25` | 2026-01-27 | external riders listing switched to the new workbook |
| `f404a4fe2` | 2026-02-03 | licenciés listing re-enabled |

## 1. Google side (no code)

Spreadsheet rollover (renames, titles, year-column shift): see
[`spreadsheet-2027-rollover.md`](spreadsheet-2027-rollover.md).

- [ ] Drive `FSGT 71/Calendriers/<année>`: create the folder, copy last season's calendar
      sheet into it, share **Anyone with the link → Viewer**.
- [ ] New Google Forms for the season (URLs change every year, see step 3):
      "Déclaration double licence" and "Enregistrement coureurs extérieurs".
- [ ] Registering a new Form creates a new responses spreadsheet → new ID.
- [ ] External riders listing workbook: new file (gets fed by
      `update_external_riders_spreadsheet.py`) → new ID.
- [ ] Licences workbook (`Licenciés FSGT` sheet): add the new **year column** (e.g. `2027`)
      next to the existing `2021`…`2026` ones. Both scripts read it with
      `skiprows=2, usecols="B:S"`, so the header row is row 3 and the year columns are
      the block `2021`…`2027` — keep any new year inside `B:S`, otherwise it is ignored.

## 2. Calendar / results / archive

- [ ] `scripts/generate_calendar.py:38` — `SHEET_ID`
- [ ] `scripts/generate_results.py:22` — `SHEET_ID` (same calendar sheet)
- [ ] `scripts/tests/test_generate_calendar.py:16` and
      `scripts/tests/test_generate_results.py:18` — the `SHEET_ID` assertions
- [ ] `scripts/generate_archive_results.py` — add `"<année précédente>": "<id>"` to
      `SHEETS_ID` and update the comment (`# Calendar from 2025 to 2020`)
- [ ] `theme/fsgt/templates/header.html:102` — `range(<année précédente>, 2019, -1)`
      for the results archive dropdown

Year in titles is already dynamic (`pd.Timestamp.today().year`) — nothing to do. A
calendar that spills into January of the next year is already handled.

## 3. Licences and riders

- [ ] `scripts/generate_licences.py` — `SHEET_ID` (line 16) and the year column
      `[2026]` (lines 27, 28, 63)
- [ ] `scripts/generate_up_down_category.py` — `SHEET_ID` (line 16) and `[2026]`
      (lines 37, 38, 124, 126)
- [ ] `scripts/generate_external_riders.py:9` — `SHEET_ID` (external riders listing workbook)
- [ ] `scripts/generate_listing_update_external_riders.py:13` — `SPREADSHEET_ID` (form responses)
- [ ] `scripts/update_external_riders_spreadsheet.py:14,17` — `FORM_RESPONSE_SPREADSHEET_ID`
      and `LISTING_SPREADSHEET_ID`
- [ ] `scripts/generate_listing_update_double_licence.py:11` — `SPREADSHEET_ID` (form responses)
      and `scripts/tests/test_generate_listing_update_double_licence.py:169`
- [ ] `theme/fsgt/templates/header.html:51` — `forms.gle` URLs (double licence + external riders)
- [ ] `theme/fsgt/templates/index.html:32` — `forms.gle` URL (external riders)

`generate_double_licences.py`, `generate_club_listing.py`,
`generate_commission_bureau.py`, `generate_category_points.py` use workbooks that carry
over season to season — no ID change needed (see the gaps section for the double licence
titles).

## 4. Off-season freeze, then go live

Between the end of one season and the first data of the next, pages would render empty
tables. Pattern used for 2026:

- [ ] Comment the live link and replace it with a disabled stub, keeping the original
      next to it so the revert is a copy/paste:

```html
<!-- Original: <li><a class="dropdown-item" href="{{ SITEURL }}/licences_fsgt/index.html"> -->
<li><a class="dropdown-item dropdown-item-disabled" href="#" onclick="return false;"><i class="fas fa-list me-1"></i>Licenciés FSGT71</a></li>
```

  CSS helpers already exist: `.dropdown-item-disabled` (custom.css) and
  `.btn-disabled` (for `index.html` quick-access buttons).
- [ ] `index.html` — temporary banner "En cours de mise à jour" in the quick-access card.
- [ ] `content/pages/organisaton_epreuves.md` — comment out insurance PDFs until renewed.
- [ ] Go live (early data available): restore the links, drop the banner, put the new
      `forms.gle` URLs in place, re-enable listings one by one as their sheet fills
      (2026: external riders 01-27, licenciés 02-03).

## 5. Verify

- [ ] `pixi run tests` (needs network: several tests read the live Google Sheets)
- [ ] `pixi run build` locally, then click through: calendar, results, results archive,
      licenciés, montées/descentes, external riders, 2027 titles everywhere
- [ ] push to `main` → CI runs tests + build and deploys `output/` to `gh-pages`
- [ ] `content/news/` — publish the season-opening news post

## Known gaps

- `scripts/generate_double_licences.py:116,125` still hardcodes "2025" in the page
  title, and the double licence entry was removed from the navbar during the 2026
  go live (the page is generated at `/double_licences/` but unlinked). Fix the titles
  and decide whether the page comes back.
- `theme/fsgt/templates/sidebar.html` is dead (not included by any template since the
  single-navbar rework) and still holds the old `forms.gle` URLs. Safe to delete.
- The old year-in-data assertion (`df_calendar["Date"].dt.year.unique() == [<year>]`) was
  intentionally dropped from the calendar/results tests because a season spans two
  calendar years. Do not reintroduce it.
- `scripts/generate_archive_results.py` only archives the calendar sheet; past seasons'
  licence listings are not archived.
