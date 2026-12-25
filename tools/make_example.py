"""Build the finished example for the made-up Sample Water Treatment Plant.

    python tools/make_example.py

Outputs (examples/sample-water-plant/)
    OT-Risk-Assessment-example.xlsx                 filled workbook
    management-report-ar.docx / -en.docx            filled management report (Arabic and English)
    risk-acceptance-RA-01-ar.docx / -en.docx        filled acceptance form
    zone-requirements-ar.docx / -en.docx            requirements for every zone
    images/                                         heat maps and zone drawing (Arabic and English)
    README.md                                       the results on one page
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import charts  # noqa: E402
import documents  # noqa: E402
import workbook  # noqa: E402
from common import (  # noqa: E402
    ROOT,
    counts_by_level,
    finalize_xlsx,
    load_example,
    load_method,
    risk_rows,
    zone_names,
    zone_summary,
)

OUT = ROOT / "examples" / "sample-water-plant"


def readme(m: dict, ex: dict) -> str:
    risks = risk_rows(m, ex)
    zones = zone_summary(m, ex)
    b, a = counts_by_level(m, risks, "level_before"), counts_by_level(m, risks, "level_after")
    names = zone_names(ex)
    f = ex["facility"]
    cost = sum(x[8] for x in ex["actions"])
    out = [
        "# Finished example: Sample Water Treatment Plant / مثال مكتمل: محطة معالجة المياه النموذجية", "",
        "> **Made-up facility.** Names, numbers, costs and findings are invented to show what the finished files "
        "look like. منشأة افتراضية: كل الأسماء والأرقام والتكاليف للتوضيح فقط.", "",
        f"{f['description_en']} {f['description_ar']}", "",
        "## The files / الملفات", "",
        "| File | What it is |", "|---|---|",
        "| [OT-Risk-Assessment-example.xlsx](OT-Risk-Assessment-example.xlsx) | The filled workbook (all 17 sheets) / "
        "ملف التقييم مكتملاً |",
        "| [management-report-ar.docx](management-report-ar.docx) | Management report in Arabic / تقرير الإدارة "
        "بالعربي |",
        "| [management-report-en.docx](management-report-en.docx) | Management report in English |",
        "| [risk-acceptance-RA-01-ar.docx](risk-acceptance-RA-01-ar.docx), "
        "[-en](risk-acceptance-RA-01-en.docx) | Acceptance form for the one risk left above the line / نموذج قبول "
        "الخطر المتبقي |",
        "| [zone-requirements-ar.docx](zone-requirements-ar.docx), [-en](zone-requirements-en.docx) | "
        "Requirements for each zone, for projects and suppliers / متطلبات كل منطقة |", "",
        "## Results / النتائج", "",
        f"{len(zones)} zones, {len(risks)} risk scenarios, tolerable risk score {f['tolerable']}. "
        f"{len(zones)} مناطق و{len(risks)} سيناريو، وحد المخاطر المقبولة {f['tolerable']}.", "",
        "| Level / المستوى | Today / اليوم | After the plan / بعد الخطة |", "|---|---:|---:|",
    ]
    for lv in reversed(m["risk_levels"]):
        out.append(f"| {lv['en']} / {lv['ar']} | {b[lv['id']]} | {a[lv['id']]} |")
    not_tol = [r for r in risks if not r["tolerable"]]
    out += ["", f"After the plan **{len(not_tol)} risk** ({', '.join(r['id'] for r in not_tol)}) stays above the "
            f"tolerable score and has a signed-acceptance form. The plan has {len(ex['actions'])} actions with a rough "
            f"cost of **SAR {cost:,}**.", "",
            f"بعد الخطة يبقى **{len(not_tol)} خطر** فوق الحد المقبول وله نموذج قبول. وتضم الخطة "
            f"{len(ex['actions'])} إجراءً بتكلفة تقديرية **{cost:,} ريال**.", "",
            "![Heat maps before and after](images/heatmaps-en.png)", "",
            "## Zones and target security levels / المناطق ومستويات الأمان المستهدفة", "",
            "![Zones and conduits](images/zones-en.png)", "",
            "| Zone | Initial risk | Risks | Suggested SL-T | Final SL-T | Biggest gap |",
            "|---|---:|---:|---:|---:|---:|"]
    for z in zones:
        ini = z["initial"]["score"] if z["initial"] else ""
        out.append(f"| {z['id']} {names[z['id']][0]} / {names[z['id']][1]} | {ini} | {z['risks']} | "
                   f"{z['suggested'] or '-'} | {z['final']} | {z['max_gap']} |")
    out += ["", "Z4 was raised and Z5 lowered from the suggestion; the reasons are on sheet 8 and in the report. "
            "رُفع مستوى Z4 وخُفّض Z5 عن المقترح، والأسباب في الورقة 8 وفي التقرير.", "",
            "## All risks / جميع المخاطر", "", "| ID | Zone | Scenario | Today | After | Tolerable? |",
            "|---|---|---|---:|---:|---|"]
    for r in risks:
        out.append(f"| {r['id']} | {r['zone']} | {r['scenario_en']}<br>{r['scenario_ar']} | {r['before']} "
                   f"{r['level_before']['en']} | {r['after']} {r['level_after']['en']} | "
                   f"{'Yes' if r['tolerable'] else '**No**'} |")
    out += ["", "## Arabic pictures / الصور بالعربي", "", "![خريطة المخاطر](images/heatmaps-ar.png)", "",
            "![المناطق والقنوات](images/zones-ar.png)", "",
            "Built by `tools/make_example.py` from `data/example.yaml`.", ""]
    return "\n".join(out)


def main() -> int:
    m, ex = load_method(), load_example()
    img = OUT / "images"
    rows = risk_rows(m, ex)
    images = {}
    for lang in ("en", "ar"):
        charts.heatmaps(m, rows, img / f"heatmaps-{lang}.png", lang)
        charts.zone_drawing(m, ex, img / f"zones-{lang}.png", lang)
        images[f"heat_{lang}"] = img / f"heatmaps-{lang}.png"
        images[f"zones_{lang}"] = img / f"zones-{lang}.png"
    workbook.build(m, OUT / "OT-Risk-Assessment-example.xlsx", ex)
    finalize_xlsx(OUT / "OT-Risk-Assessment-example.xlsx")
    for lang in ("en", "ar"):
        documents.management_report(m, lang, OUT / f"management-report-{lang}.docx", ex, images)
        documents.risk_acceptance(m, lang, OUT / f"risk-acceptance-RA-01-{lang}.docx", ex)
        documents.zone_requirements(m, lang, OUT / f"zone-requirements-{lang}.docx", ex)
    (OUT / "README.md").write_text(readme(m, ex), encoding="utf-8")
    print("built example")
    return 0


if __name__ == "__main__":
    sys.exit(main())
