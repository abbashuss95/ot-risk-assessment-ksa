"""Shared data loading and the risk arithmetic used by every build script.

The workbook does the same arithmetic with Excel formulas. tests/test_kit.py checks
that both give the same answers for the example facility.
"""

from __future__ import annotations

import datetime as dt
import shutil
import subprocess
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
METHOD = ROOT / "data" / "method.yaml"
EXAMPLE = ROOT / "data" / "example.yaml"
FIXED_TIME = dt.datetime(2026, 12, 25, 0, 0, 0)  # keeps file metadata stable between builds
REPO = "ot-risk-assessment-ksa"
REPO_URL = "https://github.com/abbashuss95/ot-risk-assessment-ksa"
CATEGORIES = ["safety", "environment", "service", "financial", "regulatory"]


def load_method() -> dict:
    return yaml.safe_load(METHOD.read_text(encoding="utf-8"))


def load_example() -> dict:
    return yaml.safe_load(EXAMPLE.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- arithmetic
def level_of(m: dict, score: int) -> dict | None:
    if not score:
        return None
    for lv in m["risk_levels"]:
        if lv["min"] <= score <= lv["max"]:
            return lv
    raise ValueError(score)


def level_label(m: dict, score: int) -> str:
    lv = level_of(m, score)
    return f"{lv['en']} / {lv['ar']}" if lv else ""


def suggested_slt(m: dict, consequence: int, attacker: int) -> int:
    cap = m["slt_cap_by_consequence"][consequence]
    return min(attacker, cap)


def risk_rows(m: dict, ex: dict) -> list[dict]:
    """The example's detailed risks as dicts, with every computed column filled in."""
    out = []
    for r in ex["risks"]:
        (rid, zone, threat, sc_en, sc_ar, wk_en, wk_ar, cons, l_before, attacker,
         ex_en, ex_ar, cms, l_after, c_after, own_en, own_ar) = r
        c = max(cons)
        before = c * l_before
        after = c_after * l_after
        out.append({
            "id": rid, "zone": zone, "threat": threat, "scenario_en": sc_en, "scenario_ar": sc_ar,
            "weak_en": wk_en, "weak_ar": wk_ar, "cons": cons, "c": c, "l_before": l_before,
            "before": before, "level_before": level_of(m, before), "attacker": attacker,
            "slt": suggested_slt(m, c, attacker), "existing_en": ex_en, "existing_ar": ex_ar,
            "cms": cms, "l_after": l_after, "c_after": c_after, "after": after,
            "level_after": level_of(m, after), "tolerable": after <= ex["facility"]["tolerable"],
            "owner_en": own_en, "owner_ar": own_ar,
        })
    return out


def initial_rows(m: dict, ex: dict) -> list[dict]:
    out = []
    for zone, en, ar, cons, lk in ex["initial_risk"]:
        c = max(cons)
        score = c * lk
        out.append({"zone": zone, "en": en, "ar": ar, "cons": cons, "c": c, "l": lk, "score": score,
                    "level": level_of(m, score), "tolerable": score <= ex["facility"]["tolerable"]})
    return out


def zone_summary(m: dict, ex: dict) -> list[dict]:
    risks = risk_rows(m, ex)
    init = {r["zone"]: r for r in initial_rows(m, ex)}
    out = []
    for z in ex["zones"]:
        zid = z[0]
        if zid not in ex["slt"]:
            continue
        zr = [r for r in risks if r["zone"] == zid]
        s = ex["slt"][zid]
        gap = [max(0, t - a) for t, a in zip(s["t"], s["a"], strict=True)]
        out.append({
            "id": zid, "en": z[1], "ar": z[2], "initial": init.get(zid),
            "suggested": max((r["slt"] for r in zr), default=0), "final": s["final"],
            "t": s["t"], "a": s["a"], "gap": gap, "max_gap": max(gap),
            "reason_en": s["reason_en"], "reason_ar": s["reason_ar"], "risks": len(zr),
        })
    return out


def heat(rows: list[dict], key_l: str, key_c: str) -> dict[tuple[int, int], int]:
    """Count of risks in each (likelihood, consequence) cell."""
    grid = {(lk, c): 0 for lk in range(1, 6) for c in range(1, 6)}
    for r in rows:
        grid[(r[key_l], r[key_c])] += 1
    return grid


def counts_by_level(m: dict, rows: list[dict], key: str) -> dict[str, int]:
    out = {lv["id"]: 0 for lv in m["risk_levels"]}
    for r in rows:
        out[r[key]["id"]] += 1
    return out


def cm_map(m: dict) -> dict:
    return {c["id"]: c for c in m["countermeasures"]}


def zone_names(ex: dict) -> dict:
    return {z[0]: (z[1], z[2]) for z in ex["zones"]}


def finalize_xlsx(path: Path) -> bool:
    """Let LibreOffice open and save the workbook so it carries calculated values.

    Excel's Protected View, phone previews and file viewers show stored values without
    recalculating; without this step they would show empty score cells. Skipped (returns
    False) when LibreOffice is not installed; the formulas still work when the file is edited.
    """
    soffice = shutil.which("soffice")
    if not soffice:
        return False
    with tempfile.TemporaryDirectory() as t:
        subprocess.run([soffice, "--headless", "--calc", "--convert-to", "xlsx:Calc MS Excel 2007 XML",
                        "--outdir", t, str(path)], check=True, capture_output=True, timeout=180)
        shutil.move(Path(t) / path.name, path)
    return True
