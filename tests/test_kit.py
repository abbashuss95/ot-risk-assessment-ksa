"""Checks that the data is consistent and that the built files work.

The LibreOffice tests open the workbooks, let LibreOffice recalculate every formula, and compare
the results with the same arithmetic done in Python. They are skipped when soffice is missing.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from docx import Document
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build  # noqa: E402
import make_example  # noqa: E402
import workbook as wbmod  # noqa: E402
from common import counts_by_level, heat, initial_rows, load_example, load_method, risk_rows, zone_summary  # noqa: E402

M = load_method()
EX = load_example()
TEMPLATE = ROOT / "templates" / "OT-Risk-Assessment-Workbook.xlsx"
EXAMPLE = ROOT / "examples" / "sample-water-plant" / "OT-Risk-Assessment-example.xlsx"
OTCC_ID = re.compile(r"^[1-4]-\d{1,2}(-\d{1,2}){0,2}$")
SOFFICE = shutil.which("soffice")


# ---------------------------------------------------------------- data
def test_steps_cover_zcr_1_to_7():
    assert [s["zcr"] for s in M["steps"]] == ["", *[f"ZCR {i}" for i in range(1, 8)]]
    for s in M["steps"]:
        for key in ("en", "ar", "goal_en", "goal_ar", "output_en", "output_ar"):
            assert s[key].strip(), (s["id"], key)


def test_scales_complete():
    assert [x["score"] for x in M["likelihood"]] == [1, 2, 3, 4, 5]
    for c in M["consequence_categories"]:
        assert len(c["levels"]) == 5
    bands = M["risk_levels"]
    assert bands[0]["min"] == 1 and bands[-1]["max"] == 25
    for a, b in zip(bands, bands[1:], strict=False):
        assert a["max"] + 1 == b["min"]
    assert set(M["slt_cap_by_consequence"]) == {1, 2, 3, 4, 5}
    assert [f["id"] for f in M["foundational_requirements"]] == [f"FR{i}" for i in range(1, 8)]


def test_catalog_ids_unique_and_linked():
    t_ids = [t["id"] for t in M["threats"]]
    c_ids = [c["id"] for c in M["countermeasures"]]
    assert len(set(t_ids)) == len(t_ids) and len(set(c_ids)) == len(c_ids)
    frs = {f["id"] for f in M["foundational_requirements"]}
    for c in M["countermeasures"]:
        assert c["fr"] in frs and OTCC_ID.match(c["otcc"]), c["id"]
    for t in M["threats"]:
        assert 1 <= t["attacker"] <= 4
    for o in M["otcc_links"]:
        assert OTCC_ID.match(o["id"])


def test_arabic_present_everywhere():
    ar = re.compile(r"[\u0600-\u06ff]")
    for t in M["threats"]:
        assert ar.search(t["ar"])
    for c in M["countermeasures"]:
        assert ar.search(c["ar"])
    for g in M["glossary"]:
        assert ar.search(g["ar"]) and ar.search(g["def_ar"])


def test_example_references_are_valid():
    zones = {z[0] for z in EX["zones"]}
    threats = {t["id"] for t in M["threats"]}
    cms = {c["id"] for c in M["countermeasures"]}
    for r in EX["risks"]:
        assert r[1] in zones and r[2] in threats, r[0]
        assert set(r[12]) <= cms, r[0]
        assert len(r[7]) == 5 and all(0 <= x <= 5 for x in r[7])
    for c in EX["conduits"]:
        assert c[1] in zones | {"Internet"} and c[2] in zones
    for a in EX["assets"]:
        assert a[5] in zones
    risk_ids = {r[0] for r in EX["risks"]}
    for a in EX["actions"]:
        assert set(a[2].split(", ")) <= risk_ids, a[0]
        assert set(a[1].split(", ")) <= cms, a[0]


def test_every_chosen_countermeasure_has_an_action():
    used = {c for r in EX["risks"] for c in r[12]}
    planned = {c for a in EX["actions"] for c in a[1].split(", ")}
    assert used <= planned, used - planned


def test_acceptance_matches_non_tolerable_risks():
    rows = risk_rows(M, EX)
    not_tol = {r["id"] for r in rows if not r["tolerable"]}
    assert not_tol == {a["risk"] for a in EX["acceptances"]}


def test_example_headline_numbers():
    rows = risk_rows(M, EX)
    assert counts_by_level(M, rows, "level_before") == {"Low": 0, "Medium": 3, "High": 11, "Critical": 1}
    assert counts_by_level(M, rows, "level_after") == {"Low": 3, "Medium": 12, "High": 0, "Critical": 0}
    assert sum(a[8] for a in EX["actions"]) == 3_030_000


# ---------------------------------------------------------------- built files in sync
def test_catalog_md_up_to_date():
    assert (ROOT / "docs" / "catalog.md").read_text(encoding="utf-8") == build.catalog_md(M)


def test_example_readme_up_to_date():
    path = ROOT / "examples" / "sample-water-plant" / "README.md"
    assert path.read_text(encoding="utf-8") == make_example.readme(M, EX)


def test_all_files_exist():
    for lang in ("en", "ar"):
        for name in ("management-report", "risk-acceptance-form", "zone-requirements", "workshop-pack"):
            assert (ROOT / "templates" / "word" / lang / f"{name}.docx").stat().st_size > 10_000
    ex = ROOT / "examples" / "sample-water-plant"
    for name in ("management-report", "risk-acceptance-RA-01", "zone-requirements"):
        for lang in ("en", "ar"):
            assert (ex / f"{name}-{lang}.docx").exists()
    for img in ("heatmaps-en", "heatmaps-ar", "zones-en", "zones-ar"):
        assert (ex / "images" / f"{img}.png").exists()


def test_readme_images_exist():
    for readme in (ROOT / "README.md", ROOT / "README.ar.md", ROOT / "examples" / "sample-water-plant" / "README.md"):
        text = readme.read_text(encoding="utf-8")
        for link in re.findall(r"(?:!\[[^\]]*\]\(|src=\")([^)\"]+\.png)", text):
            assert (readme.parent / link).exists(), (readme.name, link)


def test_readme_relative_links_exist():
    for readme in (ROOT / "README.md", ROOT / "README.ar.md", ROOT / "workshop" / "README.md",
                   ROOT / "workshop" / "README.ar.md", ROOT / "docs" / "method.md", ROOT / "docs" / "method.ar.md"):
        text = readme.read_text(encoding="utf-8")
        for link in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text):
            if link.startswith("http"):
                continue
            assert (readme.parent / link).exists(), (readme.name, link)


# ---------------------------------------------------------------- workbook structure
@pytest.mark.parametrize("path", [TEMPLATE, EXAMPLE])
def test_workbook_structure(path):
    wb = load_workbook(path)
    assert wb.sheetnames[0] == "0 Start" and wb.sheetnames[-1] == "15 About" and len(wb.sheetnames) == 17
    assert {"TOLERABLE", "SLT_CAP"} <= set(wb.defined_names)
    ws = wb[wbmod.S_RISK]
    r = wbmod.FIRST
    assert str(ws.cell(r, wbmod.RC["rb"]).value).startswith("=")
    assert "SLT_CAP" in ws.cell(r, wbmod.RC["slt"]).value
    assert "TOLERABLE" in ws.cell(r, wbmod.RC["tol"]).value
    assert ws.data_validations.dataValidation, "dropdowns missing"


def test_template_has_no_example_data():
    wb = load_workbook(TEMPLATE)
    assert wb[wbmod.S_RISK].cell(wbmod.FIRST, 1).value is None
    assert wb[wbmod.S_ZONES].cell(wbmod.FIRST, 1).value is None
    assert wb[wbmod.S_THREATS].cell(wbmod.FIRST, 1).value == "T01"  # catalogs are pre-filled


# ---------------------------------------------------------------- LibreOffice recalculation
def recalc(src: Path, tmp: Path) -> Path:
    out = tmp / "out"
    subprocess.run([SOFFICE, "--headless", "--calc", "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir",
                    str(out), str(src)], check=True, capture_output=True, timeout=180)
    return out / src.name


@pytest.fixture(scope="module")
def example_values(tmp_path_factory):
    if not SOFFICE:
        pytest.skip("LibreOffice not installed")
    return load_workbook(recalc(EXAMPLE, tmp_path_factory.mktemp("ex")), data_only=True)


@pytest.fixture(scope="module")
def template_values(tmp_path_factory):
    if not SOFFICE:
        pytest.skip("LibreOffice not installed")
    return load_workbook(recalc(TEMPLATE, tmp_path_factory.mktemp("tpl")), data_only=True)


def no_errors(wb):
    bad = []
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith("#") and c.value.rstrip("!?").upper() in {
                        "#VALUE", "#NAME", "#REF", "#DIV/0", "#N/A", "#NUM", "#NULL", "ERR:502", "ERR:504"}:
                    bad.append(f"{ws.title}!{c.coordinate}={c.value}")
    return bad


def test_libreoffice_example_no_errors(example_values):
    assert no_errors(example_values) == []


def test_libreoffice_template_no_errors(template_values):
    assert no_errors(template_values) == []
    ws = template_values[wbmod.S_DASH]
    assert ws["B9"].value == 0 and ws["C9"].value == 0


def test_libreoffice_detailed_risk_matches_python(example_values):
    ws = example_values[wbmod.S_RISK]
    for i, r in enumerate(risk_rows(M, EX)):
        row = wbmod.FIRST + i
        got = {k: ws.cell(row, wbmod.RC[k]).value for k in ("c", "rb", "slt", "ra", "lvb", "lva", "tol")}
        assert got["c"] == r["c"] and got["rb"] == r["before"] and got["ra"] == r["after"], r["id"]
        assert got["slt"] == r["slt"], r["id"]
        assert got["lvb"].startswith(r["level_before"]["en"]) and got["lva"].startswith(r["level_after"]["en"])
        assert got["tol"].startswith("Yes") == r["tolerable"], r["id"]


def test_libreoffice_initial_risk_and_zones(example_values):
    ws = example_values[wbmod.S_INIT]
    for i, r in enumerate(initial_rows(M, EX)):
        assert ws.cell(wbmod.FIRST + i, 12).value == r["score"]
    zs = example_values[wbmod.S_SLT]
    for i, z in enumerate(zone_summary(M, EX)):
        row = wbmod.FIRST + i
        assert zs.cell(row, 1).value == z["id"]
        assert (zs.cell(row, 3).value or 0) == z["suggested"], z["id"]
        assert [zs.cell(row, 6 + k).value for k in range(7)] == z["t"], z["id"]
        assert [zs.cell(row, 20 + k).value for k in range(7)] == z["gap"], z["id"]


def test_libreoffice_dashboard(example_values):
    ws = example_values[wbmod.S_DASH]
    rows = risk_rows(M, EX)
    b, a = counts_by_level(M, rows, "level_before"), counts_by_level(M, rows, "level_after")
    for i, lv in enumerate(M["risk_levels"]):
        assert ws.cell(5 + i, 2).value == b[lv["id"]] and ws.cell(5 + i, 3).value == a[lv["id"]]
    assert ws["C10"].value == len([r for r in rows if not r["tolerable"]])
    assert ws["J9"].value == sum(x[8] for x in EX["actions"])
    hb, ha = heat(rows, "l_before", "c"), heat(rows, "l_after", "c_after")
    for i, lk in enumerate(range(5, 0, -1)):
        for c in range(1, 6):
            assert ws.cell(15 + i, 1 + c).value == hb[(lk, c)]
            assert ws.cell(15 + i, 8 + c).value == ha[(lk, c)]


def test_libreoffice_tolerable_change_flows_through(tmp_path):
    """Lower the tolerable score to 4: more risks must show as not tolerable."""
    if not SOFFICE:
        pytest.skip("LibreOffice not installed")
    wb = load_workbook(EXAMPLE)
    wb[wbmod.S_SCALES]["D4"] = 4
    src = tmp_path / "changed.xlsx"
    wb.save(src)
    vals = load_workbook(recalc(src, tmp_path), data_only=True)
    expected = len([r for r in risk_rows(M, EX) if r["after"] > 4])
    assert vals[wbmod.S_DASH]["C10"].value == expected
    assert expected > 1


# ---------------------------------------------------------------- Word documents
def doc_text(path: Path) -> str:
    d = Document(path)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            parts += [c.text for c in row.cells]
    return "\n".join(parts)


def test_arabic_documents_are_right_to_left():
    for path in (ROOT / "templates" / "word" / "ar").glob("*.docx"):
        xml = Document(path).element.xml
        assert "w:bidi" in xml and "w:rtl" in xml, path.name


def test_example_report_numbers():
    rows = risk_rows(M, EX)
    text = doc_text(ROOT / "examples" / "sample-water-plant" / "management-report-en.docx")
    assert f"{len(rows)} realistic attack scenarios" in text
    assert "3,030,000" in text and "RA-01" in text
    ar = doc_text(ROOT / "examples" / "sample-water-plant" / "management-report-ar.docx")
    assert "الملخص التنفيذي" in ar and "3,030,000" in ar


def test_templates_have_placeholders_not_example_data():
    text = doc_text(ROOT / "templates" / "word" / "en" / "management-report.docx")
    assert "[Facility name]" in text and "Sample Water" not in text


# ---------------------------------------------------------------- calculator page
def test_calculator_page():
    html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r"const M = (\{.*?\});\n", html).group(1))
    assert data["risk_levels"] == M["risk_levels"]
    assert data["slt_cap_by_consequence"] == {str(k): v for k, v in M["slt_cap_by_consequence"].items()}
    assert '<meta name="viewport"' in html
    ext = set(re.findall(r'(?:src|href)="(https?://[^"]+)"', html))
    assert ext <= {"https://github.com/abbashuss95/ot-risk-assessment-ksa"}, ext


def test_shipped_workbooks_carry_calculated_values():
    """Excel Protected View and phone previews show stored values, so they must be there."""
    ex = load_workbook(EXAMPLE, data_only=True)
    assert ex[wbmod.S_DASH]["B7"].value == 11
    assert ex[wbmod.S_RISK].cell(wbmod.FIRST, wbmod.RC["rb"]).value == 16
    tpl = load_workbook(TEMPLATE, data_only=True)
    assert tpl[wbmod.S_DASH]["B9"].value == 0


def test_libreoffice_print_margins():
    """Every printed page of every shipped Word and Excel file keeps a blank margin on all four sides."""
    if not SOFFICE or not shutil.which("pdftoppm"):
        pytest.skip("LibreOffice or pdftoppm not installed")
    import check_print
    assert check_print.check(check_print.shipped_files()) == []


def test_calculator_has_print_layout():
    html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
    assert "@media print" in html and "@page" in html
