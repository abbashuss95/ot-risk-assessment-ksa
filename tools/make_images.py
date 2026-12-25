"""Render the screenshots in docs/images/ from the example files.

Needs LibreOffice (soffice), pdftoppm (poppler), Pillow and an Arabic font (for example Noto Sans Arabic).
Maintainers only; CI does not run it.

    python tools/make_example.py
    python tools/make_images.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from openpyxl import load_workbook
from PIL import Image, ImageChops

sys.path.insert(0, str(Path(__file__).resolve().parent))
import workbook  # noqa: E402
from common import load_example, load_method  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT / "docs" / "images"
EX = ROOT / "examples" / "sample-water-plant"
WB = EX / "OT-Risk-Assessment-example.xlsx"

# (sheet, print area, columns to hide, output name)
SHOTS = [
    ("0 Start", "A1:G20", "", "workbook-start.png"),
    ("3 Scales", "A1:H25", "", "workbook-scales.png"),
    ("4 Initial risk", "A1:O11", "D", "workbook-initial-risk.png"),
    ("5a Zones", "A1:K12", "E", "workbook-zones.png"),
    ("7 Detailed risk", "A1:AA14", "E,G,H,I,J,K,L,T,U", "workbook-detailed-risk.png"),
    ("8 SL-T", "A1:AA11", "", "workbook-slt.png"),
    ("9 Actions", "A1:I12", "E", "workbook-actions.png"),
    ("11 Dashboard", "A1:M32", "", "workbook-dashboard.png"),
]
# (document, pages, output name)
DOCS = [
    (EX / "management-report-ar.docx", [1, 2], "report-ar.png"),
    (EX / "management-report-en.docx", [2, 4], "report-en.png"),
    (EX / "risk-acceptance-RA-01-ar.docx", [1], "risk-acceptance-ar.png"),
    (EX / "zone-requirements-en.docx", [2], "zone-requirements-en.png"),
    (ROOT / "templates" / "word" / "ar" / "workshop-pack.docx", [1], "workshop-pack-ar.png"),
]


def run(cmd: list[str], cwd: Path) -> None:
    subprocess.run(cmd, cwd=cwd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def autocrop(img: Image.Image, pad: int = 16) -> Image.Image:
    img = img.convert("RGB")
    box = ImageChops.difference(img, Image.new("RGB", img.size, (255, 255, 255))).getbbox()
    if box:
        left, top, right, bottom = box
        img = img.crop((max(left - pad, 0), max(top - pad, 0), min(right + pad, img.width),
                        min(bottom + pad, img.height)))
    return img


def pdf_pages(src: Path, tmp: Path, pages: list[int], dpi: int) -> list[Image.Image]:
    run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(tmp), str(src)], tmp)
    pdf = tmp / (src.stem + ".pdf")
    out = []
    for p in pages:
        stem = tmp / f"{src.stem}-p{p}"
        run(["pdftoppm", "-r", str(dpi), "-png", "-f", str(p), "-l", str(p), "-singlefile", str(pdf), str(stem)], tmp)
        out.append(Image.open(f"{stem}.png").convert("RGB"))
    return out


def side_by_side(imgs: list[Image.Image], gap: int = 24) -> Image.Image:
    h = max(i.height for i in imgs)
    w = sum(i.width for i in imgs) + gap * (len(imgs) - 1)
    out = Image.new("RGB", (w, h), (235, 235, 235))
    x = 0
    for i in imgs:
        out.paste(i, (x, 0))
        x += i.width + gap
    return out


def sheet_shot(sheet: str, area: str, hide: str, out: Path, tmp: Path) -> None:
    # Start from the builder's own file: the LibreOffice-saved copy groups columns, which breaks hiding them
    src = tmp / "example-raw.xlsx"
    if not src.exists():
        workbook.build(load_method(), src, load_example())
    wb = load_workbook(src)
    for ws in wb.worksheets:
        ws.sheet_state = "visible" if ws.title == sheet else "hidden"
    wb.active = wb.sheetnames.index(sheet)
    ws = wb[sheet]
    for c in filter(None, hide.split(",")):
        ws.column_dimensions[c].hidden = True
    ws.print_area = area
    ws.print_title_rows = None
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToHeight = 1
    ws.page_setup.fitToWidth = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.oddFooter.center.text = ""
    copy = tmp / f"shot-{out.stem}.xlsx"
    wb.save(copy)
    autocrop(pdf_pages(copy, tmp, [1], 150)[0]).save(out, optimize=True)


def main() -> int:
    if not shutil.which("soffice") or not shutil.which("pdftoppm"):
        print("needs LibreOffice (soffice) and pdftoppm")
        return 1
    IMAGES.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        for sheet, area, hide, name in SHOTS:
            sheet_shot(sheet, area, hide, IMAGES / name, tmp)
            print("made", name)
        for src, pages, name in DOCS:
            imgs = pdf_pages(src, tmp, pages, 90)
            side_by_side(imgs).save(IMAGES / name, optimize=True)
            print("made", name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
