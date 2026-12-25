"""Build the risk assessment workbook (Excel), empty or filled with the example facility.

Every score, level, SL-T suggestion, register row and dashboard number is an Excel formula,
so the workbook keeps working when people type their own data. Works in Excel 2016+,
LibreOffice, Google Sheets and Numbers (no macros, no MAXIFS, no dynamic arrays).
"""

from __future__ import annotations

import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation

from common import CATEGORIES, FIXED_TIME, REPO, REPO_URL

TEAL = "0F6E6E"
LIGHT = "E8F3F3"
INPUT = "FFF9E6"  # pale yellow = cells people type in
HEAD_FONT = Font(bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor=TEAL)
CALC_FILL = PatternFill("solid", fgColor="F2F2F2")
IN_FILL = PatternFill("solid", fgColor=INPUT)
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(wrap_text=True, vertical="center", horizontal="center")
RTL = Alignment(wrap_text=True, vertical="top", horizontal="right", readingOrder=2)
HIDE_ZERO = '0;-0;;@'

HEAD = 4      # header row of every table sheet
FIRST = 5     # first data row
N = {"assets": 200, "initial": 50, "zones": 50, "conduits": 80, "threats": 100, "risks": 150, "actions": 150}

S_START, S_SCOPE, S_ASSETS, S_SCALES, S_INIT = "0 Start", "1 Scope", "2 Assets", "3 Scales", "4 Initial risk"
S_ZONES, S_COND, S_THREATS, S_RISK, S_SLT = "5a Zones", "5b Conduits", "6 Threats", "7 Detailed risk", "8 SL-T"
S_ACT, S_REG, S_DASH, S_CM, S_OTCC = "9 Actions", "10 Risk register", "11 Dashboard", "12 Countermeasures", "13 OTCC"
S_GLOSS, S_ABOUT = "14 Glossary", "15 About"


def q(sheet: str) -> str:
    return f"'{sheet}'"


def last(kind: str) -> int:
    return FIRST + N[kind] - 1


def is_ar(text) -> bool:
    return isinstance(text, str) and any("\u0600" <= ch <= "\u06ff" for ch in text)


# ---------------------------------------------------------------- styling helpers
def split_note(note: str) -> tuple[str, str]:
    """'English text. Arabic text.' -> ('English text.', 'Arabic text.')"""
    m = re.search(r"[\u0600-\u06ff]", note)
    if not m:
        return note.strip(), ""
    i = note.rfind(". ", 0, m.start())
    i = i + 1 if i >= 0 else m.start()
    return note[:i].strip(), note[i:].strip()


def title(ws, en: str, ar: str, note: str = "") -> None:
    """Row 1 English title, row 2 Arabic title (and Arabic note), row 3 English note.

    English and Arabic never share a cell here, so neither is reordered or cut off.
    """
    ws["A1"] = en
    ws["A1"].font = Font(bold=True, size=16, color=TEAL)
    ar = re.sub(r"^\d+[a-z]?\.\s*", "", ar)  # a leading "8." would jump to the wrong side in Arabic
    en_note, ar_note = split_note(note) if note else ("", "")
    if ar_note:
        ws["A2"] = CellRichText(TextBlock(InlineFont(b=True, sz=13, color=TEAL), ar),
                                TextBlock(InlineFont(i=True, sz=11, color="595959"), "   " + ar_note))
    else:
        ws["A2"] = ar
        ws["A2"].font = Font(bold=True, size=13, color=TEAL)
    ws["A2"].alignment = Alignment(horizontal="left", readingOrder=2)
    if en_note:
        ws["A3"] = en_note
        ws["A3"].font = Font(italic=True, color="595959")
    ws.sheet_view.showGridLines = False


def headers(ws, cols: list[tuple[str, str, int]], row: int = HEAD) -> None:
    """cols: (english, arabic, width)."""
    for i, (en, ar, w) in enumerate(cols, start=1):
        c = ws.cell(row=row, column=i, value=f"{en}\n{ar}")
        c.font, c.fill, c.alignment, c.border = HEAD_FONT, HEAD_FILL, CENTER, BOX
        ws.column_dimensions[L(i)].width = w
    ws.freeze_panes = ws.cell(row=row + 1, column=2)


def body(ws, r1: int, r2: int, ncols: int, inputs: set[int], calc: set[int] = frozenset(),
         rtl: set[int] = frozenset(), center: set[int] = frozenset()) -> None:
    for r in range(r1, r2 + 1):
        for c in range(1, ncols + 1):
            cell = ws.cell(row=r, column=c)
            cell.border = BOX
            cell.alignment = RTL if c in rtl else (CENTER if c in center else WRAP)
            if c in inputs:
                cell.fill = IN_FILL
            elif c in calc:
                cell.fill = CALC_FILL


def put(ws, row: int, values: list) -> None:
    for i, v in enumerate(values, start=1):
        if v is not None:
            ws.cell(row=row, column=i, value=v)


def list_dv(ws, formula: str, rng: str, prompt: str = "") -> None:
    dv = DataValidation(type="list", formula1=formula, allow_blank=True)
    if prompt:
        dv.promptTitle, dv.prompt, dv.showInputMessage = "Pick / اختر", prompt, True
    ws.add_data_validation(dv)
    dv.add(rng)


def int_dv(ws, lo: int, hi: int, rng: str) -> None:
    dv = DataValidation(type="whole", operator="between", formula1=str(lo), formula2=str(hi), allow_blank=True)
    dv.error, dv.errorTitle, dv.showErrorMessage = f"Enter a whole number {lo}-{hi} / أدخل رقماً من {lo} إلى {hi}", \
        "Not allowed", True
    ws.add_data_validation(dv)
    dv.add(rng)


def level_colours(ws, rng: str, score_col: str, m: dict) -> None:
    """Colour cells in rng by the risk score in score_col of the same row."""
    first_row = int("".join(ch for ch in rng.split(":")[0] if ch.isdigit()))
    for lv in m["risk_levels"]:
        f = f"AND(${score_col}{first_row}>={lv['min']},${score_col}{first_row}<={lv['max']})"
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f], fill=PatternFill("solid", fgColor=lv["colour"])))


def landscape(ws, fit_width: bool = True) -> None:
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    if fit_width:
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = f"{HEAD}:{HEAD}"
    ws.oddFooter.center.text = f"{REPO} - &A - &P/&N"


LEVEL_F = ('IF({s}=0,"",IF({s}<=4,"Low / منخفض",IF({s}<=9,"Medium / متوسط",'
           'IF({s}<=16,"High / مرتفع","Critical / حرج"))))')


# ---------------------------------------------------------------- sheets
def sheet_start(wb, m: dict, ex: dict | None) -> None:
    ws = wb.active
    ws.title = S_START
    title(ws, "OT cybersecurity risk assessment workbook", "ملف تقييم مخاطر الأمن السيبراني للتقنية التشغيلية",
          "Free kit, unofficial. Follows the steps of IEC 62443-3-2 in plain words. "
          "حقيبة مجانية غير رسمية تتبع خطوات IEC 62443-3-2 بلغة بسيطة.")
    ws.column_dimensions["A"].width = 8
    for col, w in zip("BCDEFG", (34, 34, 22, 34, 34, 14), strict=True):
        ws.column_dimensions[col].width = w
    tips = [
        ("Yellow cells are for you to type in. Grey cells calculate themselves.",
         "الخلايا الصفراء تكتب فيها أنت. الخلايا الرمادية تُحسب تلقائياً."),
        ("Work through the sheets in order, one workshop step at a time.",
         "امشِ على الأوراق بالترتيب، خطوة بخطوة كما في الورشة."),
        ("Each heading is in English and Arabic. Type in either language.",
         "كل عنوان بالعربي والإنجليزي، واكتب بأي لغة تفضلها."),
        ("Finished example: examples/sample-water-plant in the repository.",
         "مثال مكتمل: مجلد examples/sample-water-plant في المستودع."),
    ]
    r = 5
    for en, ar in tips:
        ws.cell(r, 2, en).alignment = WRAP
        ws.cell(r, 4, ar).alignment = RTL
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=7)
        ws.row_dimensions[r].height = 30
        r += 1
    r += 1
    cols = [("Step", "الخطوة", 8), ("What you do", "ماذا تفعل", 34), ("ماذا تفعل", "بالعربي", 34),
            ("Sheet", "الورقة", 22), ("Output", "الناتج", 34), ("الناتج", "بالعربي", 34),
            ("IEC 62443-3-2", "الخطوة في المعيار", 14)]
    for i, (en, ar, _w) in enumerate(cols, start=1):
        c = ws.cell(r, i, f"{en}\n{ar}")
        c.font, c.fill, c.alignment, c.border = HEAD_FONT, HEAD_FILL, CENTER, BOX
    for s in m["steps"]:
        r += 1
        sep_en = " " if s["en"].endswith("?") else ": "
        sep_ar = " " if s["ar"].endswith("؟") else ": "
        put(ws, r, [s["id"], f"{s['en']}{sep_en}{s['goal_en']}", f"{s['ar']}{sep_ar}{s['goal_ar']}", s["sheet"],
                    s["output_en"], s["output_ar"], s["zcr"] or "-"])
        for c in range(1, 8):
            ws.cell(r, c).border = BOX
            ws.cell(r, c).alignment = RTL if c in (3, 6) else (CENTER if c in (1, 7) else WRAP)
    r += 2
    ws.cell(r, 2, "Before you trust the result / قبل أن تعتمد النتيجة").font = Font(bold=True, color=TEAL)
    for en, ar in [
        ("This kit does not replace the IEC 62443 standards or the NCA OTCC text. Read them.",
         "هذه الحقيبة لا تغني عن معايير IEC 62443 ولا عن نص ضوابط OTCC الرسمي."),
        ("Scores are judgement. Write the reason next to every number.",
         "الدرجات تقدير بشري، فاكتب السبب بجانب كل رقم."),
    ]:
        r += 1
        ws.cell(r, 2, en).alignment = WRAP
        ws.cell(r, 4, ar).alignment = RTL
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=7)
        ws.row_dimensions[r].height = 30
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


SCOPE_FIELDS = [
    ("name", "Facility name", "اسم المنشأة"),
    ("owner", "Owner (company)", "الجهة المالكة"),
    ("sector", "Sector", "القطاع"),
    ("description", "What the facility does", "وصف المنشأة"),
    ("otcc_level", "OTCC facility level (1-3)", "مستوى المنشأة حسب OTCC"),
    ("workshop_dates", "Workshop dates", "تواريخ الورشة"),
    ("in_scope", "Inside the assessment", "داخل نطاق التقييم"),
    ("out_scope", "Outside the assessment", "خارج نطاق التقييم"),
    ("assumptions", "Assumptions", "الافتراضات"),
    ("participants", "Team (roles)", "الفريق (الأدوار)"),
    ("report_date", "Report date", "تاريخ التقرير"),
    ("next_review", "Next review (at least yearly, and after big changes)", "المراجعة القادمة (سنوياً على الأقل، وبعد أي تغيير كبير)"),
    ("version", "Version", "الإصدار"),
]


def sheet_scope(wb, ex: dict | None) -> None:
    ws = wb.create_sheet(S_SCOPE)
    title(ws, "1. System under consideration (scope)", "1. النظام محل التقييم (النطاق)",
          "Draw the line first. Everything that crosses it becomes a conduit on sheet 5b. "
          "ارسم الحدود أولاً، وكل اتصال يعبرها يصبح قناة في الورقة 5b.")
    headers(ws, [("Field", "الحقل", 34), ("الحقل", "بالعربي", 30), ("Value (English)", "القيمة بالإنجليزي", 60),
                 ("القيمة بالعربي", "Value (Arabic)", 60)])
    f = ex["facility"] if ex else {}
    for i, (key, en, ar) in enumerate(SCOPE_FIELDS):
        r = FIRST + i
        if ex and key == "participants":
            v_en = "; ".join(p["en"] for p in ex["participants"])
            v_ar = "؛ ".join(p["ar"] for p in ex["participants"])
        else:
            v_en = f.get(f"{key}_en", f.get(key))
            v_ar = f.get(f"{key}_ar", None) if (f"{key}_ar" in f or f"{key}_en" in f) else f.get(key)
        put(ws, r, [en, ar, v_en, v_ar])
    body(ws, FIRST, FIRST + len(SCOPE_FIELDS) - 1, 4, inputs={3, 4}, rtl={2, 4})
    ws.freeze_panes = None
    landscape(ws)


def sheet_assets(wb, ex: dict | None) -> None:
    ws = wb.create_sheet(S_ASSETS)
    title(ws, "2. Assets", "2. الأصول",
          "Short list is enough: group identical devices. Use the full register from your asset inventory. "
          "تكفي قائمة مختصرة؛ اجمع الأجهزة المتشابهة في سطر.")
    cols = [("ID", "الرقم", 8), ("Asset", "الأصل", 36), ("الأصل", "بالعربي", 36), ("Type", "النوع", 13),
            ("Purdue level", "مستوى بيردو", 10), ("Zone", "المنطقة", 9), ("In scope?", "داخل النطاق؟", 10),
            ("Criticality H/M/L", "الأهمية", 10), ("Notes", "ملاحظات", 30)]
    headers(ws, cols)
    lr = last("assets")
    body(ws, FIRST, lr, len(cols), inputs=set(range(1, 10)), rtl={3}, center={1, 5, 6, 7, 8})
    list_dv(ws, f"={q(S_ZONES)}!$A${FIRST}:$A${last('zones')}", f"F{FIRST}:F{lr}", "Zone ID from sheet 5a")
    list_dv(ws, '"Yes,No"', f"G{FIRST}:G{lr}")
    list_dv(ws, '"H,M,L"', f"H{FIRST}:H{lr}")
    if ex:
        for i, a in enumerate(ex["assets"]):
            put(ws, FIRST + i, a)
    ws.auto_filter.ref = f"A{HEAD}:{L(len(cols))}{lr}"
    landscape(ws)


def sheet_scales(wb, m: dict, ex: dict | None) -> None:
    ws = wb.create_sheet(S_SCALES)
    title(ws, "3. Scales and tolerable risk", "3. المقاييس وحد المخاطر المقبولة",
          "Agree these with management in step 0, before the workshop. Change the words to fit your facility. "
          "اتفق عليها مع الإدارة قبل الورشة، وعدّل الكلمات لتناسب منشأتك.")
    widths = [9, 22, 22, 30, 30, 30, 30, 30]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[L(i)].width = w

    def head(row: int, vals: list[str]) -> None:
        for i, v in enumerate(vals, start=1):
            c = ws.cell(row, i, v)
            c.font, c.fill, c.alignment, c.border = HEAD_FONT, HEAD_FILL, CENTER, BOX

    ws["A4"] = "Tolerable risk: scores at or below this are accepted / حد المخاطر المقبولة: الدرجات المساوية له أو الأقل مقبولة"
    ws["A4"].font = Font(bold=True)
    ws["A4"].alignment = Alignment(wrap_text=True, vertical="center")
    ws.merge_cells("A4:C4")
    ws.row_dimensions[4].height = 36
    tol = ws["D4"]
    tol.value = (ex["facility"]["tolerable"] if ex else m["tolerable_default"])
    tol.fill, tol.border, tol.font, tol.alignment = IN_FILL, BOX, Font(bold=True, size=14), CENTER
    int_dv(ws, 1, 25, "D4")
    wb.defined_names["TOLERABLE"] = DefinedName("TOLERABLE", attr_text=f"{q(S_SCALES)}!$D$4")

    r = 6
    head(r, ["Score\nالدرجة", "Likelihood", "الاحتمالية", "Guide", "الإرشاد"])
    for lk in m["likelihood"]:
        r += 1
        put(ws, r, [lk["score"], lk["en"], lk["ar"], lk["hint_en"], lk["hint_ar"]])
        for c in range(1, 6):
            ws.cell(r, c).border = BOX
            ws.cell(r, c).alignment = RTL if c in (3, 5) else (CENTER if c == 1 else WRAP)

    r += 2
    ws.cell(r, 1, "Consequence: score each category, the worst one counts / الأثر: قيّم كل فئة، والأسوأ هو المعتمد").font \
        = Font(bold=True, color=TEAL)
    r += 1
    head(r, ["Score\nالدرجة", "Consequence", "الأثر"] + [f"{c['en']}\n{c['ar']}" for c in m["consequence_categories"]])
    for i, cn in enumerate(m["consequence_names"]):
        r += 1
        row = [cn["score"], cn["en"], cn["ar"]]
        for cat in m["consequence_categories"]:
            lv = cat["levels"][i]
            row.append(f"{lv['en']}\n{lv['ar']}")
        put(ws, r, row)
        for c in range(1, 9):
            ws.cell(r, c).border = BOX
            ws.cell(r, c).alignment = RTL if c == 3 else (CENTER if c == 1 else WRAP)

    r += 2
    head(r, ["From\nمن", "To\nإلى", "Risk level", "مستوى المخاطر"])
    for lv in m["risk_levels"]:
        r += 1
        put(ws, r, [lv["min"], lv["max"], lv["en"], lv["ar"]])
        for c in range(1, 5):
            cell = ws.cell(r, c)
            cell.border, cell.alignment = BOX, CENTER
            cell.fill = PatternFill("solid", fgColor=lv["colour"])

    r += 2
    ws.cell(r, 1, "Risk matrix: score = likelihood x consequence / مصفوفة المخاطر: الدرجة = الاحتمالية × الأثر").font = \
        Font(bold=True, color=TEAL)
    r += 1
    head(r, ["L \\ C", "1", "2", "3", "4", "5"])
    for lk in range(5, 0, -1):
        r += 1
        ws.cell(r, 1, lk).font = Font(bold=True)
        ws.cell(r, 1).alignment, ws.cell(r, 1).border = CENTER, BOX
        for c in range(1, 6):
            s = lk * c
            cell = ws.cell(r, c + 1, s)
            lv = next(x for x in m["risk_levels"] if x["min"] <= s <= x["max"])
            cell.fill, cell.alignment, cell.border = PatternFill("solid", fgColor=lv["colour"]), CENTER, BOX

    r += 2
    head(r, ["SL", "Security level: what it protects against", "مستوى الأمان: ضد ماذا يحمي"])
    for sl in m["security_levels"]:
        r += 1
        put(ws, r, [sl["sl"], sl["en"], sl["ar"]])
        for c in range(1, 4):
            ws.cell(r, c).border = BOX
            ws.cell(r, c).alignment = RTL if c == 3 else (CENTER if c == 1 else WRAP)

    r += 2
    head(r, ["Level\nالمستوى", "Attacker (threat source)", "المهاجم (مصدر التهديد)"])
    for a in m["attackers"]:
        r += 1
        put(ws, r, [a["level"], a["en"], a["ar"]])
        for c in range(1, 4):
            ws.cell(r, c).border = BOX
            ws.cell(r, c).alignment = RTL if c == 3 else (CENTER if c == 1 else WRAP)

    r += 2
    ws.cell(r, 1, "Suggested SL-T = attacker level, capped by consequence (this kit's starting point, not a rule of "
                  "the standard) / المستوى المقترح = مستوى المهاجم بحد أقصى حسب الأثر").font = Font(bold=True, color=TEAL)
    r += 1
    head(r, ["Consequence\nالأثر", "Highest suggested SL-T\nأعلى مستوى مقترح"])
    first_cap = r + 1
    for cons, cap in sorted(m["slt_cap_by_consequence"].items()):
        r += 1
        put(ws, r, [cons, cap])
        for c in (1, 2):
            ws.cell(r, c).border, ws.cell(r, c).alignment, ws.cell(r, c).fill = BOX, CENTER, IN_FILL
    wb.defined_names["SLT_CAP"] = DefinedName("SLT_CAP", attr_text=f"{q(S_SCALES)}!$B${first_cap}:$B${r}")
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


CAT_HEAD = [("Safety", "السلامة"), ("Environment", "البيئة"), ("Service", "الخدمة"), ("Financial", "مالي"),
            ("Regulatory, reputation", "التنظيم والسمعة")]


def sheet_initial(wb, m: dict, ex: dict | None) -> None:
    ws = wb.create_sheet(S_INIT)
    title(ws, "4. Initial risk: the worst case, before any controls", "4. المخاطر الأولية: أسوأ الاحتمالات قبل أي ضوابط",
          "One row per zone or system group. Consequence 0-5 per category (0 = not relevant). "
          "سطر لكل منطقة أو مجموعة أنظمة. الأثر من 0 إلى 5 لكل فئة.")
    cols = [("Zone", "المنطقة", 9), ("Zone name", "اسم المنطقة", 22), ("Worst case", "أسوأ ما يمكن", 36),
            ("أسوأ ما يمكن", "بالعربي", 36)] + [(en, ar, 13) for en, ar in CAT_HEAD] + [
        ("Consequence", "الأثر", 14), ("Assumed likelihood", "الاحتمالية المفترضة", 13), ("Initial risk", "المخاطر الأولية", 10),
        ("Level", "المستوى", 16), ("Tolerable?", "مقبولة؟", 10), ("Next step", "الخطوة التالية", 24)]
    headers(ws, cols)
    lr = last("initial")
    body(ws, FIRST, lr, len(cols), inputs={1, 3, 4, 5, 6, 7, 8, 9, 11}, calc={2, 10, 12, 13, 14, 15}, rtl={4},
         center={1, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14})
    zr = f"{q(S_ZONES)}!$A${FIRST}:$B${last('zones')}"
    for r in range(FIRST, lr + 1):
        ws.cell(r, 2, f'=IF(A{r}="","",IFERROR(VLOOKUP(A{r},{zr},2,FALSE),""))')
        ws.cell(r, 10, f'=IF(A{r}="",0,MAX(E{r}:I{r}))')
        ws.cell(r, 12, f'=IF(OR(A{r}="",K{r}=""),0,J{r}*K{r})')
        ws.cell(r, 13, "=" + LEVEL_F.format(s=f"L{r}"))
        ws.cell(r, 14, f'=IF(L{r}=0,"",IF(L{r}<=TOLERABLE,"Yes / نعم","No / لا"))')
        ws.cell(r, 15, f'=IF(L{r}=0,"",IF(L{r}<=TOLERABLE,"Document only / توثيق فقط",'
                       f'"Detailed assessment / تقييم تفصيلي"))')
        for c in (10, 12):
            ws.cell(r, c).number_format = HIDE_ZERO
    list_dv(ws, f"={q(S_ZONES)}!$A${FIRST}:$A${last('zones')}", f"A{FIRST}:A{lr}")
    int_dv(ws, 0, 5, f"E{FIRST}:I{lr}")
    int_dv(ws, 1, 5, f"K{FIRST}:K{lr}")
    level_colours(ws, f"L{FIRST}:M{lr}", "L", m)
    if ex:
        for i, (zone, en, ar, cons, lk) in enumerate(ex["initial_risk"]):
            r = FIRST + i
            put(ws, r, [zone, None, en, ar, *cons, None, lk])
    landscape(ws)


def sheet_zones(wb, ex: dict | None) -> None:
    ws = wb.create_sheet(S_ZONES)
    title(ws, "5a. Zones", "5a. المناطق",
          "Group assets with the same purpose, place and risk. Keep the safety system in its own zone. "
          "اجمع الأصول المتشابهة في الوظيفة والموقع والمخاطر، واجعل نظام السلامة منطقة مستقلة.")
    cols = [("Zone ID", "رقم المنطقة", 9), ("Zone name", "اسم المنطقة", 26), ("اسم المنطقة", "بالعربي", 26),
            ("Purpose", "الغرض", 30), ("الغرض", "بالعربي", 30), ("Assets", "الأصول", 14), ("In scope?", "داخل النطاق؟", 10),
            ("Initial risk", "المخاطر الأولية", 10), ("Detailed assessment?", "تقييم تفصيلي؟", 14),
            ("Risks found", "عدد المخاطر", 10), ("Final SL-T", "المستوى المستهدف", 10)]
    headers(ws, cols)
    lr = last("zones")
    body(ws, FIRST, lr, len(cols), inputs=set(range(1, 8)), calc={8, 9, 10, 11}, rtl={3, 5},
         center={1, 6, 7, 8, 9, 10, 11})
    ir = f"{q(S_INIT)}!$A${FIRST}:$A${last('initial')}"
    isc = f"{q(S_INIT)}!$L${FIRST}:$L${last('initial')}"
    rz = f"{q(S_RISK)}!$B${FIRST}:$B${last('risks')}"
    sz = f"{q(S_SLT)}!$A${FIRST}:$A${last('zones')}"
    sf = f"{q(S_SLT)}!$D${FIRST}:$D${last('zones')}"
    for r in range(FIRST, lr + 1):
        ws.cell(r, 8, f'=IF(A{r}="",0,SUMPRODUCT(MAX(({ir}=A{r})*{isc})))')
        ws.cell(r, 9, f'=IF(OR(A{r}="",G{r}="No"),"",IF(H{r}=0,"Fill sheet 4 / عبّئ الورقة 4",'
                      f'IF(H{r}<=TOLERABLE,"No / لا","Yes / نعم")))')
        ws.cell(r, 10, f'=IF(A{r}="",0,COUNTIF({rz},A{r}))')
        ws.cell(r, 11, f'=IF(A{r}="","",IFERROR(INDEX({sf},MATCH(A{r},{sz},0)),""))')
        for c in (8, 10):
            ws.cell(r, c).number_format = HIDE_ZERO
    list_dv(ws, '"Yes,No"', f"G{FIRST}:G{lr}")
    if ex:
        for i, z in enumerate(ex["zones"]):
            put(ws, FIRST + i, [z[0], z[1], z[2], z[3], z[4], z[5], z[6]])
    landscape(ws)


def sheet_conduits(wb, ex: dict | None) -> None:
    ws = wb.create_sheet(S_COND)
    title(ws, "5b. Conduits: every link between zones", "5b. القنوات: كل اتصال بين منطقتين",
          "List only what is allowed. Anything not listed should be blocked. "
          "اكتب المسموح فقط؛ وكل ما لم يُذكر يجب أن يُمنع.")
    cols = [("Conduit ID", "رقم القناة", 10), ("From zone", "من منطقة", 10), ("To zone", "إلى منطقة", 10),
            ("Name", "الاسم", 28), ("الاسم", "بالعربي", 28), ("Allowed traffic", "الاتصالات المسموحة", 38),
            ("الاتصالات المسموحة", "بالعربي", 38), ("SL-T", "المستوى المستهدف", 10),
            ("Highest SL-T of the two zones", "أعلى مستوى للمنطقتين", 14)]
    headers(ws, cols)
    lr = last("conduits")
    body(ws, FIRST, lr, len(cols), inputs=set(range(1, 9)), calc={9}, rtl={5, 7}, center={1, 2, 3, 8, 9})
    sz = f"{q(S_SLT)}!$A${FIRST}:$A${last('zones')}"
    sf = f"{q(S_SLT)}!$D${FIRST}:$D${last('zones')}"
    for r in range(FIRST, lr + 1):
        ws.cell(r, 9, f'=IF(A{r}="","",MAX(IFERROR(INDEX({sf},MATCH(B{r},{sz},0)),0),'
                      f'IFERROR(INDEX({sf},MATCH(C{r},{sz},0)),0)))')
    int_dv(ws, 0, 4, f"H{FIRST}:H{lr}")
    ws.conditional_formatting.add(f"H{FIRST}:I{lr}", FormulaRule(
        formula=[f'AND(ISNUMBER($H{FIRST}),ISNUMBER($I{FIRST}),$H{FIRST}<$I{FIRST})'],
        fill=PatternFill("solid", fgColor="FFC7CE")))
    ws.cell(3, 9, "Red = conduit SL-T is lower than a zone it connects / أحمر = مستوى القناة أقل من منطقة تتصل بها").font = \
        Font(italic=True, color="C00000")
    if ex:
        for i, c in enumerate(ex["conduits"]):
            put(ws, FIRST + i, c[:5] + [c[5], c[6], c[7]])
    landscape(ws)


def sheet_threats(wb, m: dict) -> None:
    ws = wb.create_sheet(S_THREATS)
    title(ws, "6. Threat scenarios (starting list)", "6. سيناريوهات التهديد (قائمة للبداية)",
          "Add your own at the bottom. Use recent incidents in your sector. "
          "أضف سيناريوهاتك في الأسفل، واستفد من الحوادث الأخيرة في قطاعك.")
    cols = [("ID", "الرقم", 8), ("Threat", "التهديد", 50), ("التهديد", "بالعربي", 50), ("Typical path", "المسار المعتاد", 30),
            ("المسار المعتاد", "بالعربي", 30), ("Typical attacker (1-4)", "المهاجم المعتاد", 12)]
    headers(ws, cols)
    lr = last("threats")
    body(ws, FIRST, lr, len(cols), inputs=set(range(1, 7)), rtl={3, 5}, center={1, 6})
    for i, t in enumerate(m["threats"]):
        put(ws, FIRST + i, [t["id"], t["en"], t["ar"], t["vector_en"], t["vector_ar"], t["attacker"]])
    int_dv(ws, 1, 4, f"F{FIRST}:F{lr}")
    landscape(ws)


RISK_COLS = [
    ("ID", "الرقم", 7), ("Zone", "المنطقة", 8), ("Threat", "التهديد", 8),
    ("Scenario: who, how, what happens", "السيناريو: من وكيف وماذا يحدث", 34), ("السيناريو", "بالعربي", 34),
    ("Weakness used", "الثغرة المستغلة", 30), ("الثغرة المستغلة", "بالعربي", 30),
] + [(en, ar, 13) for en, ar in CAT_HEAD] + [
    ("Consequence", "الأثر", 14), ("Likelihood before", "الاحتمالية قبل", 12), ("Risk before", "المخاطر قبل", 10),
    ("Level before", "المستوى قبل", 15), ("Attacker (1-4)", "المهاجم", 11), ("Suggested SL-T", "المستوى المقترح", 12),
    ("Existing controls", "الضوابط الحالية", 26), ("الضوابط الحالية", "بالعربي", 26),
    ("New countermeasures (IDs)", "الضوابط الجديدة", 16), ("Likelihood after", "الاحتمالية بعد", 12),
    ("Consequence after", "الأثر بعد", 14), ("Risk after", "المخاطر بعد", 10), ("Level after", "المستوى بعد", 15),
    ("Tolerable after?", "مقبولة بعد؟", 12), ("Risk owner", "مالك المخاطر", 22),
]
# column numbers (1-based) used in formulas elsewhere
RC = {name: i for i, name in enumerate(
    ["id", "zone", "threat", "sc_en", "sc_ar", "wk_en", "wk_ar", "s", "e", "sv", "f", "r", "c", "lb", "rb", "lvb",
     "att", "slt", "ex_en", "ex_ar", "cms", "la", "ca", "ra", "lva", "tol", "owner"], start=1)}


def col(name: str) -> str:
    return L(RC[name])


def sheet_risk(wb, m: dict, ex: dict | None) -> None:
    ws = wb.create_sheet(S_RISK)
    title(ws, "7. Detailed risk assessment (one zone at a time)", "7. التقييم التفصيلي للمخاطر (منطقة منطقة)",
          "Before = if none of the new countermeasures existed. After = once the action plan is done. "
          "قبل = لو لم توجد الضوابط الجديدة. بعد = بعد تنفيذ خطة المعالجة.")
    headers(ws, RISK_COLS)
    ws.freeze_panes = "E5"
    lr = last("risks")
    calc = {RC[k] for k in ("c", "rb", "lvb", "slt", "ra", "lva", "tol")}
    body(ws, FIRST, lr, len(RISK_COLS), inputs=set(range(1, len(RISK_COLS) + 1)) - calc, calc=calc,
         rtl={RC["sc_ar"], RC["wk_ar"], RC["ex_ar"]},
         center={RC[k] for k in ("id", "zone", "threat", "s", "e", "sv", "f", "r", "c", "lb", "rb", "att", "slt",
                                   "la", "ca", "ra", "tol")})
    a, b = col("s"), col("r")
    for r in range(FIRST, lr + 1):
        z = f"{col('zone')}{r}"
        ws.cell(r, RC["c"], f'=IF({z}="",0,MAX({a}{r}:{b}{r}))')
        ws.cell(r, RC["rb"], f'=IF(OR({z}="",{col("lb")}{r}=""),0,{col("c")}{r}*{col("lb")}{r})')
        ws.cell(r, RC["lvb"], "=" + LEVEL_F.format(s=f"{col('rb')}{r}"))
        ws.cell(r, RC["slt"], f'=IF(OR({z}="",{col("att")}{r}="",{col("c")}{r}=0),0,'
                              f'MIN({col("att")}{r},INDEX(SLT_CAP,{col("c")}{r})))')
        ws.cell(r, RC["ra"], f'=IF(OR({z}="",{col("la")}{r}=""),0,'
                             f'IF({col("ca")}{r}="",{col("c")}{r},{col("ca")}{r})*{col("la")}{r})')
        ws.cell(r, RC["lva"], "=" + LEVEL_F.format(s=f"{col('ra')}{r}"))
        ws.cell(r, RC["tol"], f'=IF({col("ra")}{r}=0,"",IF({col("ra")}{r}<=TOLERABLE,"Yes / نعم",'
                              f'"No: accept or treat / لا: اقبل أو عالج"))')
        for k in ("c", "rb", "slt", "ra"):
            ws.cell(r, RC[k]).number_format = HIDE_ZERO
    list_dv(ws, f"={q(S_ZONES)}!$A${FIRST}:$A${last('zones')}", f"{col('zone')}{FIRST}:{col('zone')}{lr}")
    list_dv(ws, f"={q(S_THREATS)}!$A${FIRST}:$A${last('threats')}", f"{col('threat')}{FIRST}:{col('threat')}{lr}")
    int_dv(ws, 0, 5, f"{a}{FIRST}:{b}{lr}")
    for k in ("lb", "la", "ca"):
        int_dv(ws, 1, 5, f"{col(k)}{FIRST}:{col(k)}{lr}")
    int_dv(ws, 1, 4, f"{col('att')}{FIRST}:{col('att')}{lr}")
    level_colours(ws, f"{col('rb')}{FIRST}:{col('lvb')}{lr}", col("rb"), m)
    level_colours(ws, f"{col('ra')}{FIRST}:{col('lva')}{lr}", col("ra"), m)
    ws.conditional_formatting.add(f"{col('tol')}{FIRST}:{col('tol')}{lr}", FormulaRule(
        formula=[f'AND(${col("ra")}{FIRST}>0,${col("ra")}{FIRST}>TOLERABLE)'], fill=PatternFill("solid", fgColor="FF8F8F")))
    if ex:
        for i, rk in enumerate(ex["risks"]):
            (rid, zone, threat, sc_en, sc_ar, wk_en, wk_ar, cons, l_before, attacker,
             ex_en, ex_ar, cms, l_after, c_after, own_en, own_ar) = rk
            row = FIRST + i
            vals = {"id": rid, "zone": zone, "threat": threat, "sc_en": sc_en, "sc_ar": sc_ar, "wk_en": wk_en,
                    "wk_ar": wk_ar, "lb": l_before, "att": attacker, "ex_en": ex_en, "ex_ar": ex_ar,
                    "cms": ", ".join(cms), "la": l_after, "ca": c_after, "owner": f"{own_en}\n{own_ar}"}
            for k, v in vals.items():
                ws.cell(row, RC[k], v)
            for k, v in zip(("s", "e", "sv", "f", "r"), cons, strict=True):
                ws.cell(row, RC[k], v)
    ws.auto_filter.ref = f"A{HEAD}:{L(len(RISK_COLS))}{lr}"
    landscape(ws)


def sheet_slt(wb, m: dict, ex: dict | None) -> None:
    ws = wb.create_sheet(S_SLT)
    title(ws, "8. Target security levels (SL-T) per zone", "8. مستويات الأمان المستهدفة لكل منطقة",
          "Suggested = highest suggestion from sheet 7. Write the final value and why. Then set each FR "
          "(defaults to the final value) and estimate what you have today (SL-A). "
          "اكتب المستوى النهائي وسببه، ثم حدّد كل متطلب أساسي، وقدّر الوضع الحالي.")
    frs = m["foundational_requirements"]
    cols = [("Zone", "المنطقة", 8), ("Zone name", "اسم المنطقة", 20), ("Suggested SL-T", "المستوى المقترح", 10),
            ("Final SL-T", "المستوى النهائي", 10), ("Why (if different)", "السبب (إن اختلف)", 34)]
    cols += [(f"SL-T {f['id']}", f["ar"], 9) for f in frs]
    cols += [(f"SL-A {f['id']}", "الحالي", 8) for f in frs]
    cols += [(f"Gap {f['id']}", "الفجوة", 7) for f in frs]
    cols += [("Biggest gap", "أكبر فجوة", 9)]
    headers(ws, cols)
    ws.freeze_panes = "C5"
    lr = last("zones")
    t0, a0, g0 = 6, 13, 20
    body(ws, FIRST, lr, len(cols), inputs={1, 4, 5} | set(range(t0, t0 + 7)) | set(range(a0, a0 + 7)),
         calc={2, 3} | set(range(g0, g0 + 8)), center=set(range(1, len(cols) + 1)) - {2, 5})
    zr = f"{q(S_ZONES)}!$A${FIRST}:$B${last('zones')}"
    rz = f"{q(S_RISK)}!${col('zone')}${FIRST}:${col('zone')}${last('risks')}"
    rs = f"{q(S_RISK)}!${col('slt')}${FIRST}:${col('slt')}${last('risks')}"
    for r in range(FIRST, lr + 1):
        ws.cell(r, 2, f'=IF(A{r}="","",IFERROR(VLOOKUP(A{r},{zr},2,FALSE),""))')
        ws.cell(r, 3, f'=IF(A{r}="",0,SUMPRODUCT(MAX(({rz}=A{r})*{rs})))')
        ws.cell(r, 3).number_format = HIDE_ZERO
        for k in range(7):
            ws.cell(r, t0 + k, f'=IF(D{r}="","",D{r})')
            t, a = L(t0 + k), L(a0 + k)
            ws.cell(r, g0 + k, f'=IF(OR({t}{r}="",{a}{r}=""),"",MAX(0,{t}{r}-{a}{r}))')
        ws.cell(r, g0 + 7, f'=IF(A{r}="","",MAX({L(g0)}{r}:{L(g0 + 6)}{r}))')
    list_dv(ws, f"={q(S_ZONES)}!$A${FIRST}:$A${last('zones')}", f"A{FIRST}:A{lr}")
    int_dv(ws, 0, 4, f"D{FIRST}:{L(a0 + 6)}{lr}")
    for gap, colour in ((1, "FFEB9C"), (2, "F8CBAD"), (3, "FF8F8F")):
        ws.conditional_formatting.add(f"{L(g0)}{FIRST}:{L(g0 + 7)}{lr}", FormulaRule(
            formula=[f'AND(ISNUMBER({L(g0)}{FIRST}),{L(g0)}{FIRST}>={gap})'], fill=PatternFill("solid", fgColor=colour)))
    if ex:
        i = 0
        for z in ex["zones"]:
            s = ex["slt"].get(z[0])
            if not s:
                continue
            r = FIRST + i
            ws.cell(r, 1, z[0])
            ws.cell(r, 4, s["final"])
            ws.cell(r, 5, f"{s['reason_en']}\n{s['reason_ar']}")
            for k in range(7):
                if s["t"][k] != s["final"]:
                    ws.cell(r, t0 + k, s["t"][k])
                ws.cell(r, a0 + k, s["a"][k])
            i += 1
    landscape(ws)


def sheet_actions(wb, ex: dict | None) -> None:
    ws = wb.create_sheet(S_ACT)
    title(ws, "9. Action plan", "9. خطة المعالجة",
          "Group countermeasures into projects with an owner, a date and a rough cost. "
          "اجمع الضوابط في مشاريع لكل منها مسؤول وتاريخ وتكلفة تقديرية.")
    cols = [("ID", "الرقم", 7), ("Countermeasures", "الضوابط", 19), ("Risks it lowers", "المخاطر التي يخفضها", 16),
            ("Action", "الإجراء", 40), ("الإجراء", "بالعربي", 40), ("Owner", "المسؤول", 22), ("Due date", "التاريخ", 12),
            ("Rough cost (SAR)", "التكلفة التقديرية (ريال)", 14), ("Status", "الحالة", 12), ("Notes", "ملاحظات", 24)]
    headers(ws, cols)
    lr = last("actions")
    body(ws, FIRST, lr, len(cols), inputs=set(range(1, 11)), rtl={5}, center={1, 7, 8, 9})
    list_dv(ws, '"Planned,In progress,Done,Cancelled"', f"I{FIRST}:I{lr}")
    for r in range(FIRST, lr + 1):
        ws.cell(r, 8).number_format = "#,##0"
        ws.cell(r, 7).number_format = "yyyy-mm-dd"
    if ex:
        import datetime as dt
        for i, a in enumerate(ex["actions"]):
            r = FIRST + i
            put(ws, r, [a[0], a[1], a[2], a[3], a[4], f"{a[5]}\n{a[6]}", dt.date.fromisoformat(a[7]), a[8], a[9]])
    ws.auto_filter.ref = f"A{HEAD}:J{lr}"
    landscape(ws)


def sheet_register(wb) -> None:
    ws = wb.create_sheet(S_REG)
    title(ws, "10. Risk register (copy into your company register)", "10. سجل المخاطر (انسخه إلى سجل مخاطر الجهة)",
          "Fills itself from sheet 7. OTCC 1-3-1-3 asks for OT risks in the organisation's register. "
          "يتعبأ تلقائياً من الورقة 7، ويحقق متطلب تسجيل المخاطر في سجل الجهة.")
    cols = [("Risk ID", "رقم الخطر", 8), ("Zone", "المنطقة", 8), ("Risk", "الخطر", 44), ("الخطر", "بالعربي", 44),
            ("Before", "قبل", 8), ("Level before", "المستوى قبل", 14), ("After", "بعد", 8), ("Level after", "المستوى بعد", 14),
            ("Treatment", "المعالجة", 26), ("Owner", "المالك", 24), ("Next review", "المراجعة القادمة", 12)]
    headers(ws, cols)
    lr = last("risks")
    body(ws, FIRST, lr, len(cols), inputs=set(), calc=set(range(1, 12)), rtl={4}, center={1, 2, 5, 7, 11})
    src = q(S_RISK)
    for r in range(FIRST, lr + 1):
        ref = f"{src}!{col('id')}{r}"

        def g(name: str, r: int = r, ref: str = ref) -> str:
            return f'=IF({ref}="","",{src}!{col(name)}{r})'
        ws.cell(r, 1, f'=IF({ref}="","",{ref})')
        ws.cell(r, 2, g("zone"))
        ws.cell(r, 3, g("sc_en"))
        ws.cell(r, 4, g("sc_ar"))
        ws.cell(r, 5, f'=IF({ref}="",0,{src}!{col("rb")}{r})')
        ws.cell(r, 6, g("lvb"))
        ws.cell(r, 7, f'=IF({ref}="",0,{src}!{col("ra")}{r})')
        ws.cell(r, 8, g("lva"))
        ws.cell(r, 9, f'=IF(G{r}=0,"",IF(G{r}<=TOLERABLE,"Treat: actions on sheet 9 / معالجة",'
                      f'"Accept: needs a signed form / قبول بنموذج موقّع"))')
        ws.cell(r, 10, g("owner"))
        ws.cell(r, 11, f'=IF({ref}="","",{q(S_SCOPE)}!$C${FIRST + 11})')
        for c in (5, 7):
            ws.cell(r, c).number_format = HIDE_ZERO
    landscape(ws)


def sheet_dashboard(wb, m: dict) -> None:
    ws = wb.create_sheet(S_DASH)
    title(ws, "11. Dashboard", "11. لوحة النتائج", "Everything here calculates itself. كل شيء هنا يُحسب تلقائياً.")
    for c, w in zip("ABCDEFGHIJKLMN", (26, 12, 12, 12, 12, 12, 4, 26, 12, 12, 12, 12, 12, 4), strict=True):
        ws.column_dimensions[c].width = w
    rr = lambda k: f"{q(S_RISK)}!${col(k)}${FIRST}:${col(k)}${last('risks')}"  # noqa: E731

    def head(row: int, c0: int, vals: list[str]) -> None:
        for i, v in enumerate(vals):
            cell = ws.cell(row, c0 + i, v)
            cell.font, cell.fill, cell.alignment, cell.border = HEAD_FONT, HEAD_FILL, CENTER, BOX

    def cell(row: int, c: int, v, bold: bool = False):
        x = ws.cell(row, c, v)
        x.border, x.alignment = BOX, CENTER
        if bold:
            x.font = Font(bold=True, size=13)
        return x

    head(4, 1, ["Risk level\nمستوى المخاطر", "Before\nقبل", "After\nبعد"])
    for i, lv in enumerate(m["risk_levels"]):
        r = 5 + i
        lab = f"{lv['en']} / {lv['ar']}"
        cell(r, 1, lab).fill = PatternFill("solid", fgColor=lv["colour"])
        cell(r, 2, f'=COUNTIF({rr("lvb")},"{lab}")', True)
        cell(r, 3, f'=COUNTIF({rr("lva")},"{lab}")', True)
    cell(9, 1, "Total risks / إجمالي المخاطر").font = Font(bold=True)
    cell(9, 2, "=SUM(B5:B8)", True)
    cell(9, 3, "=SUM(C5:C8)", True)
    cell(10, 1, "Not tolerable after the plan / غير مقبولة بعد الخطة").font = Font(bold=True)
    cell(10, 3, f'=SUMPRODUCT(({rr("ra")}>TOLERABLE)*1)', True).fill = PatternFill("solid", fgColor="FFC7CE")
    cell(11, 1, "Tolerable risk score / حد المخاطر المقبولة")
    cell(11, 3, "=TOLERABLE", True)

    head(4, 8, ["Actions\nالإجراءات", "Count\nالعدد", "Cost (SAR)\nالتكلفة"])
    ast = f"{q(S_ACT)}!$I${FIRST}:$I${last('actions')}"
    acost = f"{q(S_ACT)}!$H${FIRST}:$H${last('actions')}"
    for i, (st, ar) in enumerate([("Planned", "مخطط"), ("In progress", "قيد التنفيذ"), ("Done", "منجز"),
                                  ("Cancelled", "ملغى")]):
        r = 5 + i
        cell(r, 8, f"{st} / {ar}")
        cell(r, 9, f'=COUNTIF({ast},"{st}")', True)
        cell(r, 10, f'=SUMIF({ast},"{st}",{acost})').number_format = "#,##0"
    cell(9, 8, "Total / الإجمالي").font = Font(bold=True)
    cell(9, 9, "=SUM(I5:I8)", True)
    cell(9, 10, "=SUM(J5:J8)", True).number_format = "#,##0"

    def heatmap(r0: int, c0: int, en: str, ar: str, lk: str, cons: str) -> None:
        ws.cell(r0, c0, f"{en} / {ar}").font = Font(bold=True, color=TEAL)
        head(r0 + 1, c0, ["Likelihood \\ Consequence\nالاحتمالية \\ الأثر", "1", "2", "3", "4", "5"])
        for i, lv in enumerate(range(5, 0, -1)):
            r = r0 + 2 + i
            cell(r, c0, lv, True)
            for c in range(1, 6):
                s = lv * c
                band = next(x for x in m["risk_levels"] if x["min"] <= s <= x["max"])
                if cons == "ca":  # blank "consequence after" means unchanged
                    f = (f'=SUMPRODUCT(({rr(lk)}={lv})*((({rr("ca")}="")*({rr("c")}={c}))+'
                         f'({rr("ca")}={c})))')
                else:
                    f = f'=SUMPRODUCT(({rr(lk)}={lv})*({rr(cons)}={c}))'
                x = cell(r, c0 + c, f, True)
                x.fill = PatternFill("solid", fgColor=band["colour"])
                x.number_format = HIDE_ZERO

    heatmap(13, 1, "Heat map before", "خريطة المخاطر قبل", "lb", "c")
    heatmap(13, 8, "Heat map after", "خريطة المخاطر بعد", "la", "ca")
    ws.cell(21, 1, "Numbers = how many risks fall in each cell. Empty = none.").font = Font(italic=True, color="595959")
    ws.cell(21, 13, "الأرقام = عدد المخاطر في كل خانة، والفارغة لا شيء.").font = Font(italic=True, color="595959")
    ws.cell(21, 13).alignment = Alignment(horizontal="right", readingOrder=2)

    head(23, 1, ["Zone\nالمنطقة", "Initial risk\nالأولية", "Risks\nالمخاطر", "Suggested SL-T\nالمقترح",
                 "Final SL-T\nالنهائي", "Biggest gap\nأكبر فجوة"])
    zs = q(S_ZONES)
    for i in range(12):
        r = 24 + i
        src = FIRST + i
        cell(r, 1, f'=IF({zs}!A{src}="","",{zs}!A{src}&" "&{zs}!B{src})').alignment = WRAP
        cell(r, 2, f"={zs}!H{src}").number_format = HIDE_ZERO
        cell(r, 3, f"={zs}!J{src}").number_format = HIDE_ZERO
        sl = q(S_SLT)
        cell(r, 4, f'=IFERROR(INDEX({sl}!$C${FIRST}:$C${last("zones")},MATCH({zs}!A{src},'
                   f'{sl}!$A${FIRST}:$A${last("zones")},0)),"")').number_format = HIDE_ZERO
        cell(r, 5, f"={zs}!K{src}")
        cell(r, 6, f'=IFERROR(INDEX({sl}!$AA${FIRST}:$AA${last("zones")},MATCH({zs}!A{src},'
                   f'{sl}!$A${FIRST}:$A${last("zones")},0)),"")')
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def sheet_catalog(wb, name: str, en: str, ar: str, note: str, cols, rows, rtl=frozenset(), center=frozenset()):
    ws = wb.create_sheet(name)
    title(ws, en, ar, note)
    headers(ws, cols)
    for i, row in enumerate(rows):
        put(ws, FIRST + i, row)
    body(ws, FIRST, FIRST + len(rows) - 1, len(cols), inputs=set(), rtl=rtl, center=center)
    landscape(ws)
    return ws


def sheet_about(wb) -> None:
    ws = wb.create_sheet(S_ABOUT)
    title(ws, "15. About this workbook", "15. عن هذا الملف")
    ws.column_dimensions["A"].width = 100
    lines = [
        f"Made with {REPO}: {REPO_URL}",
        "Content: CC BY 4.0. Free to use, change and share, also at work, if you credit the source.",
        "Unofficial. Not made or endorsed by the National Cybersecurity Authority (NCA) or by ISA / IEC.",
        "IEC 62443-3-2 and 62443-3-3 are copyrighted standards. This kit follows their steps in its own words and "
        "uses only their identifiers (ZCR, FR, SR, SL). Buy the standards from IEC or ISA.",
        "OTCC control titles are short paraphrases from the otcc-mapping project. The official Arabic text from NCA "
        "is the binding version: https://nca.gov.sa/en/regulatory-documents/controls-list/otcc/",
        "The suggested SL-T rule and the scales are this kit's starting points. Your team decides the final values.",
        "",
        "غير رسمي. لم تُصدره الهيئة الوطنية للأمن السيبراني ولا ISA أو IEC.",
        "معايير IEC 62443 محمية بحقوق النشر، وهذه الحقيبة تتبع خطواتها بأسلوبها الخاص ولا تنقل نصها.",
        "النص العربي الرسمي لضوابط OTCC من الهيئة هو المرجع الملزم.",
    ]
    for i, t in enumerate(lines, start=4):
        ws.cell(i, 1, t).alignment = RTL if is_ar(t) else WRAP
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.oddFooter.center.text = f"{REPO} - &A - &P/&N"


# ---------------------------------------------------------------- build
def build(m: dict, out: Path, ex: dict | None = None) -> None:
    wb = Workbook()
    wb.properties.creator = REPO
    wb.properties.lastModifiedBy = REPO
    wb.properties.created = FIXED_TIME
    wb.properties.modified = FIXED_TIME
    wb.properties.title = "OT risk assessment workbook" + (" - example" if ex else "")
    sheet_start(wb, m, ex)
    sheet_scope(wb, ex)
    sheet_assets(wb, ex)
    sheet_scales(wb, m, ex)
    sheet_initial(wb, m, ex)
    sheet_zones(wb, ex)
    sheet_conduits(wb, ex)
    sheet_threats(wb, m)
    sheet_risk(wb, m, ex)
    sheet_slt(wb, m, ex)
    sheet_actions(wb, ex)
    sheet_register(wb)
    sheet_dashboard(wb, m)
    frs = {f["id"]: f for f in m["foundational_requirements"]}
    sheet_catalog(
        wb, S_CM, "12. Countermeasures (starting list)", "12. الضوابط المقترحة (قائمة للبداية)",
        "SR = requirement number in IEC 62443-3-3 (identifier only; read the standard for the real text).",
        [("ID", "الرقم", 8), ("FR", "المتطلب الأساسي", 26), ("Countermeasure", "الضابط", 50), ("الضابط", "بالعربي", 50),
         ("IEC 62443-3-3 SR", "المتطلب", 16), ("OTCC", "الضوابط", 10)],
        [[c["id"], f"{c['fr']} {frs[c['fr']]['en']}\n{frs[c['fr']]['ar']}", c["en"], c["ar"], c["sr"], c["otcc"]]
         for c in m["countermeasures"]], rtl={4}, center={1, 5, 6})
    sheet_catalog(
        wb, S_OTCC, "13. Where this links to NCA OTCC", "13. الربط مع ضوابط OTCC",
        "Paraphrased titles. The official NCA Arabic text is binding. العناوين مختصرة بتصرف.",
        [("OTCC", "الضابط", 10), ("Control (paraphrase)", "الضابط (بتصرف)", 50), ("الضابط", "بالعربي", 50),
         ("Where in this kit", "أين في الحقيبة", 40), ("أين في الحقيبة", "بالعربي", 40)],
        [[o["id"], o["en"], o["ar"], o["kit_en"], o["kit_ar"]] for o in m["otcc_links"]], rtl={3, 5}, center={1})
    sheet_catalog(
        wb, S_GLOSS, "14. Glossary", "14. المصطلحات", "",
        [("Term", "المصطلح", 30), ("المصطلح", "بالعربي", 30), ("Meaning", "المعنى", 60), ("المعنى", "بالعربي", 60)],
        [[g["en"], g["ar"], g["def_en"], g["def_ar"]] for g in m["glossary"]], rtl={2, 4})
    sheet_about(wb)
    wb.calculation.fullCalcOnLoad = True
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)


__all__ = ["build", "RC", "col", "FIRST", "HEAD", "N", "last", "S_RISK", "S_SLT", "S_DASH", "S_ZONES", "S_INIT",
           "S_REG", "S_START", "S_SCOPE", "S_ASSETS", "S_SCALES", "S_COND", "S_THREATS", "S_ACT", "S_CM", "S_OTCC",
           "S_GLOSS", "S_ABOUT", "CATEGORIES"]
