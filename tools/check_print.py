"""Check that nothing printed touches or runs off the edge of the paper.

Converts every Word and Excel file the kit ships to PDF with LibreOffice, renders each page,
and measures the blank margin between the printed content and the paper edge. Fails when any
page has less than MIN_MM on any side (text cut off at a right-to-left edge shows up as 0 mm).

    python tools/check_print.py            # all shipped .docx and .xlsx
    python tools/check_print.py file.pdf   # also works on a PDF, for example a printed web page

Needs LibreOffice (soffice), pdftoppm (poppler) and Pillow.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
MIN_MM = 8.0
DPI = 50


def shipped_files() -> list[Path]:
    files = sorted((ROOT / "templates").rglob("*.docx")) + sorted((ROOT / "templates").rglob("*.xlsx"))
    files += sorted((ROOT / "examples").rglob("*.docx")) + sorted((ROOT / "examples").rglob("*.xlsx"))
    return files


def page_margins(pdf: Path, tmp: Path) -> list[tuple[int, float, float, float, float]]:
    """(page, left, top, right, bottom) blank margins in mm for every page with content."""
    stem = tmp / pdf.stem
    subprocess.run(["pdftoppm", "-r", str(DPI), "-png", str(pdf), str(stem)], check=True)
    out = []
    for png in sorted(tmp.glob(f"{pdf.stem}-*.png")):
        img = Image.open(png).convert("L").point(lambda v: 255 if v > 235 else 0)
        box = ImageChops.invert(img).getbbox()
        png.unlink()
        if not box:
            continue
        left, top, right, bottom = box
        w, h = img.size
        page = int(png.stem.rsplit("-", 1)[1])
        out.append((page, *(x * 25.4 / DPI for x in (left, top, w - right, h - bottom))))
    return out


def check(paths: list[Path], min_mm: float = MIN_MM) -> list[str]:
    problems = []
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        for src in paths:
            if src.suffix.lower() == ".pdf":
                pdf = src
            else:
                subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(tmp), str(src)],
                               check=True, capture_output=True, timeout=300)
                pdf = tmp / f"{src.stem}.pdf"
            for page, left, top, right, bottom in page_margins(pdf, tmp):
                if min(left, top, right, bottom) < min_mm:
                    problems.append(f"{src.name} page {page}: margins left {left:.0f}, top {top:.0f}, "
                                    f"right {right:.0f}, bottom {bottom:.0f} mm")
    return problems


def main() -> int:
    if not shutil.which("soffice") or not shutil.which("pdftoppm"):
        print("needs LibreOffice (soffice) and pdftoppm")
        return 1
    paths = [Path(p) for p in sys.argv[1:]] or shipped_files()
    problems = check(paths)
    for p in problems:
        print("TOO CLOSE TO THE EDGE:", p)
    print(f"checked {len(paths)} files, {len(problems)} problem pages")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
