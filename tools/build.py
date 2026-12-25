"""Build the empty templates people download.

Beginners never need this: the files are already in the repository. Maintainers run it after
changing data/method.yaml or a builder:

    pip install -r tools/requirements.txt
    python tools/build.py

Outputs
    templates/OT-Risk-Assessment-Workbook.xlsx     the workbook (empty, with scales and catalogs)
    templates/word/en/*.docx, templates/word/ar/*.docx   report, acceptance form, zone requirements, workshop pack
    docs/catalog.md                                 scales, threats and countermeasures as one page
    web/index.html                                  the one-page calculator
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import documents  # noqa: E402
import web  # noqa: E402
import workbook  # noqa: E402
from common import ROOT, finalize_xlsx, load_method  # noqa: E402

WORD = {
    "management-report": documents.management_report,
    "risk-acceptance-form": documents.risk_acceptance,
    "zone-requirements": documents.zone_requirements,
}


def catalog_md(m: dict) -> str:
    out = ["# Scales and catalogs / المقاييس والقوائم", "",
           "Built from `data/method.yaml` by `tools/build.py`. Do not edit by hand.", "",
           "## Likelihood / الاحتمالية", "", "| Score | Likelihood | الاحتمالية | Guide |", "|---:|---|---|---|"]
    out += [f"| {x['score']} | {x['en']} | {x['ar']} | {x['hint_en']} |" for x in m["likelihood"]]
    out += ["", "## Consequence / الأثر", "", "Score each category; the worst one counts. "
            "قيّم كل فئة، والأسوأ هو المعتمد.", ""]
    cats = m["consequence_categories"]
    out.append("| Score | " + " | ".join(f"{c['en']}<br>{c['ar']}" for c in cats) + " |")
    out.append("|---:|" + "---|" * len(cats))
    for i, cn in enumerate(m["consequence_names"]):
        out.append(f"| {cn['score']} {cn['en']} / {cn['ar']} | " +
                   " | ".join(f"{c['levels'][i]['en']}<br>{c['levels'][i]['ar']}" for c in cats) + " |")
    out += ["", "## Risk levels / مستويات المخاطر", "", "| Score | Level | المستوى |", "|---|---|---|"]
    out += [f"| {x['min']}-{x['max']} | {x['en']} | {x['ar']} |" for x in m["risk_levels"]]
    out += ["", f"Default tolerable risk score: **{m['tolerable_default']}** (management changes it on sheet 3).", "",
            "## Security levels / مستويات الأمان", "", "| SL | Protects against | يحمي من |", "|---:|---|---|"]
    out += [f"| {x['sl']} | {x['en']} | {x['ar']} |" for x in m["security_levels"]]
    out += ["", "## Suggested SL-T / المستوى المقترح", "",
            "Suggested SL-T = attacker level (1-4), capped by consequence. This is this kit's starting point for the "
            "discussion, not a rule of IEC 62443. The team writes the final value and the reason.", "",
            "| Consequence | Highest suggested SL-T |", "|---:|---:|"]
    out += [f"| {k} | {v} |" for k, v in sorted(m["slt_cap_by_consequence"].items())]
    out += ["", "## Foundational requirements / المتطلبات الأساسية", "", "| FR | Name | الاسم | In one question |",
            "|---|---|---|---|"]
    out += [f"| {x['id']} | {x['en']} | {x['ar']} | {x['short_en']} |" for x in m["foundational_requirements"]]
    out += ["", "## Threat scenarios / سيناريوهات التهديد", "", "| ID | Threat | التهديد | Typical attacker |",
            "|---|---|---|---:|"]
    out += [f"| {x['id']} | {x['en']} | {x['ar']} | {x['attacker']} |" for x in m["threats"]]
    out += ["", "## Countermeasures / الضوابط", "", "| ID | FR | Countermeasure | الضابط | 62443-3-3 SR | OTCC |",
            "|---|---|---|---|---|---|"]
    out += [f"| {x['id']} | {x['fr']} | {x['en']} | {x['ar']} | {x['sr']} | {x['otcc']} |" for x in m["countermeasures"]]
    out += ["", "SR numbers are identifiers only. Read IEC 62443-3-3 for the requirement text. OTCC titles are "
            "paraphrased; the official NCA Arabic text is binding.", ""]
    return "\n".join(out)


def main() -> int:
    m = load_method()
    workbook.build(m, ROOT / "templates" / "OT-Risk-Assessment-Workbook.xlsx")
    finalize_xlsx(ROOT / "templates" / "OT-Risk-Assessment-Workbook.xlsx")
    for lang in ("en", "ar"):
        for name, fn in WORD.items():
            fn(m, lang, ROOT / "templates" / "word" / lang / f"{name}.docx")
        documents.workshop_pack(m, lang, ROOT / "templates" / "word" / lang / "workshop-pack.docx")
    web.build(m, ROOT / "web" / "index.html")
    (ROOT / "docs" / "catalog.md").write_text(catalog_md(m), encoding="utf-8")
    print("built templates")
    return 0


if __name__ == "__main__":
    sys.exit(main())
