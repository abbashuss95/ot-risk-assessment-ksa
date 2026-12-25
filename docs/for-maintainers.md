# For maintainers

Beginners do not need this page. Everything people use is already built and committed.

## Where things come from

| Source (edit this) | Built file (do not edit by hand) | Built by |
|---|---|---|
| `data/method.yaml` (steps, scales, threats, countermeasures, OTCC links, glossary) | `templates/OT-Risk-Assessment-Workbook.xlsx`, `templates/word/*/*.docx`, `web/index.html`, `docs/catalog.md` | `tools/build.py` |
| `data/example.yaml` (the made-up water plant) | everything in `examples/sample-water-plant/` | `tools/make_example.py` |
| the example files | `docs/images/workbook-*.png`, `report-*.png`, `risk-acceptance-ar.png`, `zone-requirements-en.png`, `workshop-pack-ar.png` | `tools/make_images.py` (LibreOffice, pdftoppm) |
| `web/index.html` | `docs/images/calculator-*.png` | headless Chromium (see below) |

Builders: `tools/workbook.py` (the Excel file), `tools/documents.py` (Word files), `tools/charts.py` (heat maps and zone drawing), `tools/web.py` (calculator), `tools/common.py` (the arithmetic, shared with the tests).

## Rebuild and test

```bash
pip install -r tools/requirements.txt
python tools/build.py
python tools/make_example.py
python tools/make_images.py   # only when the look of a file changed
python tools/check_print.py   # every printed page keeps a margin; needs LibreOffice and pdftoppm
ruff check tools tests
pytest -q
```

`make_images.py` needs LibreOffice, pdftoppm and a font with Arabic letters (for example Noto Sans Arabic). The charts need matplotlib 3.11 or newer, which joins Arabic letters itself; do not add arabic-reshaper.

The calculator screenshots were taken with headless Chromium through `puppeteer-core` and `@sparticuz/chromium` at 1280x900 (desktop) and 390x844 (phone). The same script selected inputs and checked the results and that the page had no script errors.

## What CI checks

- Ruff on `tools/` and `tests/`.
- The data is consistent (every risk points to a real zone, threat and countermeasure; every chosen countermeasure is in an action; every non-tolerable risk has an acceptance form).
- `docs/catalog.md` and the example README match the data.
- Every image and relative link in the READMEs exists.
- **Formulas:** CI installs LibreOffice, recalculates the template and the example, and compares every score, level, SL-T suggestion, gap, dashboard count and heat-map cell with the Python arithmetic. It also changes the tolerable score and checks the dashboard follows. A broken formula fails the build.
- **Print margins:** every Word and Excel file is printed to PDF and each page is measured; content closer than 8 mm to any paper edge (for example right-to-left text cut at the right edge) fails the build. `tools/check_print.py` also takes a PDF, which is how the calculator's printout was checked (Chromium, A4, both languages).
- Arabic Word files are right-to-left; the example report contains the right numbers.

## Rules for the data

- Write in your own words. Never paste text from IEC 62443 or another paid standard. Identifiers (ZCR, FR, SR, SL) are fine.
- OTCC titles stay short paraphrases taken from the otcc-mapping project; check IDs against it.
- Every text needs English and Arabic.
- The example stays clearly fictional: no real facility, company, person or address.
