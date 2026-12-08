# Spreadsheet rollover — licences workbook `1nVevdvuObEHd3E1FKB61HeJYhREjoZXi`

In-place switch of the season tabs from 2026 to 2027. Master tab `Licenciés FSGT`
already has the `S = 2027` header (empty), so only the derived tabs move.

Do the steps in this order: renames first (Google rewrites references for you), then the
formula column shift, then the titles last (so you can still tell tabs apart while
working). ~10 minutes.

## Step 1 — Rename the 6 season tabs

Right-click the tab → Rename. Keep the exact spelling, notably the **double space** in
`Montées  2027` (it is spelled that way today).

| Today | After |
| --- | --- |
| `Licenciés 2026` | `Licenciés 2027` |
| `Nouveaux Licenciés 2026` | `Nouveaux Licenciés 2027` |
| `Montées  2026` | `Montées  2027` |
| `Descentes 2026` | `Descentes 2027` |
| `Mutation 2026` | `Mutation 2027` |
| `Tableau Croisé 2026` | `Tableau Croisé 2027` |

Nothing else to do for these followers — they update themselves on rename:

- `Site_FSGT-71`: 12 000 `VLOOKUP(...,'Licenciés 2026'!$A$4:$J$2099,...)` → retarget automatically.
- `Tableau Croisé 2027`: pivot source `B2100:K3100` of `Licenciés 2026` → retargets automatically.

Check right after step 1: nothing shows `#REF!` (Ctrl+F `#REF!`). Empty cells are fine,
`#REF!` is not.

## Step 2 — Year column: `R` (2026) → `S` (2027)

### 2a. `Licenciés 2027`, column `I` (2 096 cells)

Column `I` = "Categorie de valeur", formula pattern:

```
=IF('Licenciés FSGT'!T4="",'Licenciés FSGT'!R4,'Licenciés FSGT'!T4)
```

`R` is the 2026 category, `T` is the manual M/D override. Both must follow the season.

- Select the whole sheet `Licenciés 2027` (click the tab first, so the replace is scoped
  to it), then `Ctrl+H` / `Édition ▸ Rechercher et remplacer`:
  - Find: `'Licenciés FSGT'!R`
  - Replace: `'Licenciés FSGT'!S`
  - ✅ **Also search within formulas** (`Rechercher aussi dans les formules`)
  - Replace all → expect **2 096** replacements.

### 2b. `Montées  2027` and `Descentes 2027`, column `H` (2 095 cells each)

Column `H` = "Catégorie à l'inscription", i.e. the category **before** the season:

```
='Licenciés FSGT'!Q4        ← Q = 2025, must become R = 2026
```

Same find/replace, run **once per sheet**, scoped to that sheet:

- Find: `'Licenciés FSGT'!Q`
- Replace: `'Licenciés FSGT'!R`
- ✅ Also search within formulas
- Replace all → expect **2 095** in `Montées  2027`, **2 097** in `Descentes 2027`.

Leave `J` untouched: it is `'Licenciés FSGT'!T` (the M/D override) and is meant to stay
empty at season start — these two tabs stay blank until M/D values are entered, which is
expected.

## Step 3 — Titles

| Tab | Cell | Today | After |
| --- | --- | --- | --- |
| `Licenciés 2027` | `C1` | `licenciés 2026` | `licenciés 2027` |
| `Site_FSGT-71` | `B1` | `licenciés 2026` | `licenciés 2027` |
| `Nouveaux Licenciés 2027` | `C1` | `Nouveaux licenciés 2026` | `Nouveaux licenciés 2027` |
| `Montées  2027` | `C1` | `Montées 2026` | `Montées 2027` |
| `Descentes 2027` | `C1` | `Descentes 2026` | `Descentes 2027` |

Those five cells are the only text containing "2026" in the whole workbook (I checked the
shared strings; `Mutation 2026` has no year in its title, `Tableau Croisé 2026` neither).

## Step 4 — Leave alone (verified)

- `Licenciés FSGT` — `M..S` = 2021…2027 already; `S` empty. No formula reads the year block.
- `Nouveaux Licenciés 2027` — 18 416 formulas, none reference a year column
  (`B,C,D,E,F,J,L,O,P,AT` only).
- `Mutation 2027` — `B,C,E,J` only; renaming is the whole job.
- `Catégories dages` — references `AS` (ages) only.
- `Catégories de valeurs` — 147 `COUNTIF` on `'Licenciés FSGT'!$AR$4:$AR$1615`, **no year
  constant**: this tab counts from the master's `AR` label, so it already follows the
  season on its own. Its row-3 `2025/2026` header labels are cosmetic *and already look
  misaligned* (`B=Décembre` sits over a `2025/2025` pair) — leave them or fix them
  separately, no formula depends on them.

## Step 5 — Verify

- [ ] `Licenciés 2027` `I4` reads `=IF('Licenciés FSGT'!T4="",'Licenciés FSGT'!S4,'Licenciés FSGT'!T4)`
- [ ] `Montées  2027` `H4` reads `='Licenciés FSGT'!R4`
- [ ] `Site_FSGT-71` formulas read `'Licenciés 2027'!` and show blanks, not `#REF!`
- [ ] `Tableau Croisé 2027` still has its rows (refresh via the pivot menu once 2027 data exists)
- [ ] Ctrl+F `#REF!` → 0 hits
- [ ] all 6 tab names end with `2027`

## Step 6 — Site side (code, not this file)

Once the workbook is the one used by the site:

- Share it with the service-account email as **Viewer** (`GOOGLE_SERVICE_ACCOUNT`), and
  consider dropping the "anyone with the link" sharing — the sheet exposes names, birth
  dates and licence numbers.
- `scripts/generate_licences.py`: `SHEET_ID` → `1nVevdvuObEHd3E1FKB61HeJYhREjoZXi`,
  and `[2026]` → `[2027]` on lines 27, 28, 63.
- `scripts/generate_up_down_category.py`: same `SHEET_ID`, `[2026]` → `[2027]` on lines
  37, 38, 124, 126.
- Both read `skiprows=2, usecols="B:S"`, so `S` (2027) is inside the range — no range change.
- Then `pixi run tests && pixi run build`.

## Note

Renaming in place means the 2026 *derived* views (`Licenciés 2026`, `Montées 2026`, …) are
gone from this file. The history is not lost: the master keeps `M..R` = 2021…2026 per-rider
categories, which is what those tabs were recomputing from.
