"""Word documents: management report, risk acceptance form, zone requirements, workshop pack.

Each one is built in English and in Arabic (right-to-left), as an empty template or filled with
the example facility.
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from common import (
    FIXED_TIME,
    REPO,
    REPO_URL,
    cm_map,
    counts_by_level,
    initial_rows,
    risk_rows,
    zone_names,
    zone_summary,
)

TEAL = RGBColor(0x0F, 0x6E, 0x6E)
GREY = RGBColor(0x59, 0x59, 0x59)
FILL_HEAD = "0F6E6E"
LEVEL_FILL = {"Low": "C6EFCE", "Medium": "FFEB9C", "High": "F8CBAD", "Critical": "FF8F8F"}


def _set(el, tag: str, **attrs) -> OxmlElement:
    child = el.find(qn(tag))
    if child is None:
        child = OxmlElement(tag)
        el.append(child)
    for k, v in attrs.items():
        child.set(qn(k), v)
    return child


class Doc:
    def __init__(self, lang: str, landscape: bool = False):
        self.lang = lang
        self.rtl = lang == "ar"
        self.d = Document()
        cp = self.d.core_properties
        cp.author = cp.last_modified_by = REPO
        cp.created = cp.modified = FIXED_TIME
        sec = self.d.sections[0]
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        if landscape:
            sec.orientation = WD_ORIENT.LANDSCAPE
            sec.page_width, sec.page_height = sec.page_height, sec.page_width
        for side in ("left_margin", "right_margin"):
            setattr(sec, side, Cm(2))
        sec.top_margin = sec.bottom_margin = Cm(1.8)
        if self.rtl:
            _set(sec._sectPr, "w:bidi")
        for name in ("Normal", "Heading 1", "Heading 2", "Heading 3", "Title", "List Bullet", "List Number"):
            st = self.d.styles[name]
            rpr = st.element.get_or_add_rPr()
            fonts = _set(rpr, "w:rFonts", **{"w:cs": "Arial"})
            if name == "Normal":
                fonts.set(qn("w:ascii"), "Calibri")
                fonts.set(qn("w:hAnsi"), "Calibri")
            if self.rtl:
                _set(rpr, "w:rtl")
                _set(st.element.get_or_add_pPr(), "w:bidi")
        normal = self.d.styles["Normal"]
        normal.font.size = Pt(10.5)
        _set(normal.element.get_or_add_rPr(), "w:szCs", **{"w:val": "22"})
        for h, size in (("Heading 1", 15), ("Heading 2", 12.5), ("Heading 3", 11)):
            st = self.d.styles[h]
            st.font.color.rgb = TEAL
            st.font.size = Pt(size)
            _set(st.element.get_or_add_rPr(), "w:szCs", **{"w:val": str(int(size * 2))})
            _set(st.element.get_or_add_rPr(), "w:bCs")

    # ------------------------------------------------------------ text
    def _fix(self, p, align_end: bool = False):
        if self.rtl:
            _set(p._p.get_or_add_pPr(), "w:bidi")
            for r in p.runs:
                _set(r._r.get_or_add_rPr(), "w:rtl")
        return p

    def para(self, text: str = "", bold: bool = False, italic: bool = False, size: float | None = None,
             colour: RGBColor | None = None, center: bool = False, style: str | None = None, space_after: float = 4):
        p = self.d.add_paragraph(style=style)
        if text:
            self._runs(p, text, bold, italic, size, colour)
        if center:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(space_after)
        return self._fix(p)

    def _runs(self, p, text: str, bold=False, italic=False, size=None, colour=None):
        parts = text.split("**")
        for i, part in enumerate(parts):
            if not part:
                continue
            r = p.add_run(part)
            r.bold = bold or (i % 2 == 1)
            r.italic = italic
            if size:
                r.font.size = Pt(size)
                _set(r._r.get_or_add_rPr(), "w:szCs", **{"w:val": str(int(size * 2))})
            if colour is not None:
                r.font.color.rgb = colour
            if r.bold:
                _set(r._r.get_or_add_rPr(), "w:bCs")

    def note(self, text: str):
        return self.para(text, italic=True, colour=GREY, size=9.5)

    def heading(self, text: str, level: int = 1):
        h = self.d.add_heading(level=level)
        self._runs(h, text)
        return self._fix(h)

    def bullets(self, items: list[str], numbered: bool = False):
        for it in items:
            self.para(it, style="List Number" if numbered else "List Bullet", space_after=2)

    def page_break(self):
        self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def image(self, path: Path, width_cm: float = 16):
        self.d.add_picture(str(path), width=Cm(width_cm))
        self.d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

    def placeholder_box(self, text: str):
        t = self.table([[text]], header=False)
        cell = t.cell(0, 0)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        tr = t.rows[0]._tr
        trpr = tr.get_or_add_trPr()
        _set(trpr, "w:trHeight", **{"w:val": "2200"})
        return t

    # ------------------------------------------------------------ tables
    def table(self, rows: list[list], header: bool = True, widths: list[float] | None = None,
              fills: dict[tuple[int, int], str] | None = None, size: float = 9.5):
        t = self.d.add_table(rows=len(rows), cols=len(rows[0]))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        if self.rtl:
            _set(t._tbl.tblPr, "w:bidiVisual")
        for r, row in enumerate(rows):
            for c, val in enumerate(row):
                cell = t.cell(r, c)
                p = cell.paragraphs[0]
                self._runs(p, "" if val is None else str(val), bold=(header and r == 0), size=size,
                           colour=RGBColor(0xFF, 0xFF, 0xFF) if (header and r == 0) else None)
                self._fix(p)
                if header and r == 0:
                    self._shade(cell, FILL_HEAD)
                if fills and (r, c) in fills:
                    self._shade(cell, fills[(r, c)])
                if widths:
                    cell.width = Cm(widths[c])
        if widths:
            t.autofit = False
            grid = t._tbl.tblGrid
            for gc, w in zip(grid.findall(qn("w:gridCol")), widths, strict=True):
                gc.set(qn("w:w"), str(int(w * 567)))
            _set(t._tbl.tblPr, "w:tblLayout", **{"w:type": "fixed"})
        for row in t.rows:  # never split a row across two pages
            _set(row._tr.get_or_add_trPr(), "w:cantSplit")
        if header:
            trpr = t.rows[0]._tr.get_or_add_trPr()
            _set(trpr, "w:tblHeader")
        self.para(space_after=2)
        return t

    @staticmethod
    def _shade(cell, colour: str):
        tcpr = cell._tc.get_or_add_tcPr()
        _set(tcpr, "w:shd", **{"w:val": "clear", "w:color": "auto", "w:fill": colour})

    def footer(self, text: str):
        p = self.d.sections[0].footer.paragraphs[0]
        p.text = text
        p.runs[0].font.size = Pt(8)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._fix(p)

    def save(self, out: Path):
        out.parent.mkdir(parents=True, exist_ok=True)
        self.d.save(out)


def T(lang: str, en: str, ar: str) -> str:
    return en if lang == "en" else ar


def lvl(lang: str, lv: dict | None) -> str:
    return "" if not lv else (lv["en"] if lang == "en" else lv["ar"])


def money(n: int) -> str:
    return f"{n:,}"


# ---------------------------------------------------------------- management report
def management_report(m: dict, lang: str, out: Path, ex: dict | None = None, images: dict | None = None) -> None:
    d = Doc(lang)
    f = ex["facility"] if ex else None
    k = "en" if lang == "en" else "ar"

    def fv(key: str, blank_en: str, blank_ar: str) -> str:
        if not f:
            return T(lang, blank_en, blank_ar)
        return str(f.get(f"{key}_{k}", f.get(key)))

    # cover
    d.para(T(lang, "Management report", "تقرير الإدارة"), size=12, colour=GREY, center=True, space_after=2)
    d.para(T(lang, "OT cybersecurity risk assessment", "تقييم مخاطر الأمن السيبراني للتقنية التشغيلية"), bold=True,
           size=20, colour=TEAL, center=True, space_after=10)
    d.para(fv("name", "[Facility name]", "[اسم المنشأة]"), bold=True, size=14, center=True)
    d.para(fv("owner", "[Company]", "[الجهة]"), center=True, space_after=12)
    d.table([
        [T(lang, "Item", "البند"), T(lang, "Value", "القيمة")],
        [T(lang, "Workshop dates", "تواريخ الورشة"), fv("workshop_dates", "[dates]", "[التواريخ]")],
        [T(lang, "Report date", "تاريخ التقرير"), fv("report_date", "[date]", "[التاريخ]")],
        [T(lang, "Version", "الإصدار"), fv("version", "[1.0]", "[1.0]")],
        [T(lang, "OTCC facility level", "مستوى المنشأة حسب OTCC"), fv("otcc_level", "[1, 2 or 3]", "[1 أو 2 أو 3]")],
        [T(lang, "Method", "المنهجية"), T(lang, "Steps of IEC 62443-3-2 (ZCR 1-7), kit " + REPO,
                                           "خطوات IEC 62443-3-2 (ZCR 1-7)، حقيبة " + REPO)],
        [T(lang, "Classification", "التصنيف"), T(lang, "Confidential - internal use", "سري - للاستخدام الداخلي")],
    ], widths=[5.5, 10])
    if ex:
        d.note(T(lang, "EXAMPLE: the facility, numbers and costs are invented to show what a finished report looks "
                       "like.", "مثال: المنشأة والأرقام والتكاليف افتراضية لتوضيح شكل التقرير المكتمل."))
    else:
        d.note(T(lang, "How to use: replace every [bracket] with your results from the workbook. Delete these grey "
                       "notes before you send the report.",
                 "طريقة الاستخدام: استبدل كل [قوس] بنتائجك من ملف التقييم، واحذف هذه الملاحظات الرمادية قبل الإرسال."))
    d.page_break()

    risks = risk_rows(m, ex) if ex else []
    zones = zone_summary(m, ex) if ex else []
    before = counts_by_level(m, risks, "level_before") if ex else {}
    after = counts_by_level(m, risks, "level_after") if ex else {}
    not_tol = [r for r in risks if not r["tolerable"]]
    total_cost = sum(a[8] for a in ex["actions"]) if ex else 0

    # 1 summary
    d.heading(T(lang, "1. Summary for management", "1. الملخص التنفيذي"))
    if ex:
        n_detail = len([z for z in zones if z["risks"]])
        d.para(T(lang,
                 f"The team assessed **{len(zones)} zones** of the {f['name_en']} and studied **{len(risks)} realistic "
                 f"attack scenarios** in {n_detail} of them. Today **{before['Critical']} risk is critical** and "
                 f"**{before['High']} are high**. If the action plan is completed, no risk stays high or critical, "
                 f"and **{len(not_tol)} risk** stays above the tolerable level ({f['tolerable']}) and needs your "
                 f"signed acceptance.",
                 f"قيّم الفريق **{len(zones)} مناطق** في {f['name_ar']}، ودرس **{len(risks)} سيناريو هجوم واقعي** "
                 f"في {n_detail} منها. اليوم يوجد **{before['Critical']} خطر حرج** و**{before['High']} خطراً مرتفعاً**. "
                 f"وعند إكمال خطة المعالجة لا يبقى أي خطر مرتفع أو حرج، ويبقى **{len(not_tol)} خطر** فوق حد المخاطر "
                 f"المقبولة ({f['tolerable']}) ويحتاج قبولكم الموقّع."))
        d.table([
            [T(lang, "Measure", "المؤشر"), T(lang, "Today", "اليوم"), T(lang, "After the plan", "بعد الخطة")],
            [T(lang, "Critical risks", "مخاطر حرجة"), before["Critical"], after["Critical"]],
            [T(lang, "High risks", "مخاطر مرتفعة"), before["High"], after["High"]],
            [T(lang, "Medium risks", "مخاطر متوسطة"), before["Medium"], after["Medium"]],
            [T(lang, "Low risks", "مخاطر منخفضة"), before["Low"], after["Low"]],
            [T(lang, "Above tolerable level", "فوق الحد المقبول"),
             len([r for r in risks if r["before"] > f["tolerable"]]), len(not_tol)],
            [T(lang, "Rough cost of the plan (SAR)", "التكلفة التقديرية للخطة (ريال)"), "-", money(total_cost)],
        ], widths=[8, 4, 4],
            fills={(1, 1): LEVEL_FILL["Critical"], (2, 1): LEVEL_FILL["High"], (3, 1): LEVEL_FILL["Medium"],
                   (4, 1): LEVEL_FILL["Low"], (1, 2): LEVEL_FILL["Critical"], (2, 2): LEVEL_FILL["High"],
                   (3, 2): LEVEL_FILL["Medium"], (4, 2): LEVEL_FILL["Low"]})
        d.heading(T(lang, "Decisions we ask you to take", "القرارات المطلوبة منكم"), 2)
        d.bullets([
            T(lang, f"Approve the action plan in section 7 and its budget of about SAR {money(total_cost)}.",
              f"اعتماد خطة المعالجة في القسم 7 وميزانيتها التقديرية نحو {money(total_cost)} ريال."),
            T(lang, "Approve the target security level (SL-T) of each zone in section 6. Projects and suppliers will "
                    "be held to them.",
              "اعتماد مستوى الأمان المستهدف لكل منطقة في القسم 6، وسيُلزَم بها المشاريع والمورّدون."),
            T(lang, f"Accept or reject the {len(not_tol)} remaining risk in section 8 (form RA-01).",
              f"قبول أو رفض الخطر المتبقي ({len(not_tol)}) في القسم 8 (النموذج RA-01)."),
            T(lang, f"Enter these risks in the company risk register and review them by {f['next_review']}.",
              f"تسجيل هذه المخاطر في سجل مخاطر الجهة ومراجعتها قبل {f['next_review']}."),
        ], numbered=True)
    else:
        d.note(T(lang, "Write 3-4 sentences a manager can read in one minute: how many zones and scenarios, how "
                       "many critical and high risks today and after the plan, and what you ask for.",
                 "اكتب 3 إلى 4 جمل يقرؤها المدير في دقيقة: عدد المناطق والسيناريوهات، وعدد المخاطر الحرجة والمرتفعة "
                 "اليوم وبعد الخطة، وما المطلوب منه."))
        d.para(T(lang, "[Summary]", "[الملخص]"))
        d.table([[T(lang, "Measure", "المؤشر"), T(lang, "Today", "اليوم"), T(lang, "After the plan", "بعد الخطة")],
                 [T(lang, "Critical risks", "مخاطر حرجة"), "[ ]", "[ ]"],
                 [T(lang, "High risks", "مخاطر مرتفعة"), "[ ]", "[ ]"],
                 [T(lang, "Medium risks", "مخاطر متوسطة"), "[ ]", "[ ]"],
                 [T(lang, "Low risks", "مخاطر منخفضة"), "[ ]", "[ ]"],
                 [T(lang, "Above tolerable level", "فوق الحد المقبول"), "[ ]", "[ ]"],
                 [T(lang, "Rough cost of the plan (SAR)", "التكلفة التقديرية للخطة (ريال)"), "-", "[ ]"]],
                widths=[8, 4, 4])
        d.heading(T(lang, "Decisions we ask you to take", "القرارات المطلوبة منكم"), 2)
        d.bullets([T(lang, "Approve the action plan and budget.", "اعتماد خطة المعالجة والميزانية."),
                   T(lang, "Approve the SL-T of each zone.", "اعتماد مستوى الأمان المستهدف لكل منطقة."),
                   T(lang, "Accept or reject each remaining risk (risk acceptance forms).",
                     "قبول أو رفض كل خطر متبقٍ (نماذج قبول المخاطر)."),
                   T(lang, "Enter the risks in the company risk register; set the next review date.",
                     "تسجيل المخاطر في سجل مخاطر الجهة وتحديد موعد المراجعة القادمة.")], numbered=True)

    # 2 top risks
    d.heading(T(lang, "2. The most serious risks today", "2. أخطر المخاطر اليوم"))
    head = [T(lang, "ID", "الرقم"), T(lang, "Risk", "الخطر"), T(lang, "Today", "اليوم"),
            T(lang, "After", "بعد"), T(lang, "Main action", "الإجراء الرئيسي")]
    if ex:
        acts = {}
        for a in ex["actions"]:
            for rid in a[2].split(", "):
                acts.setdefault(rid, a)
        top = sorted(risks, key=lambda r: (-r["before"], r["id"]))[:5]
        rows, fills = [head], {}
        for i, r in enumerate(top, start=1):
            a = acts.get(r["id"])
            rows.append([r["id"], r[f"scenario_{k}"], f"{r['before']} {lvl(lang, r['level_before'])}",
                         f"{r['after']} {lvl(lang, r['level_after'])}",
                         f"{a[0]}: {a[3] if lang == 'en' else a[4]}" if a else ""])
            fills[(i, 2)] = LEVEL_FILL[r["level_before"]["id"]]
            fills[(i, 3)] = LEVEL_FILL[r["level_after"]["id"]]
        d.table(rows, widths=[1.5, 6.0, 2.2, 2.2, 5.4], fills=fills)
    else:
        d.table([head] + [["[R..]", "[ ]", "[ ]", "[ ]", "[ ]"] for _ in range(5)], widths=[1.5, 6.0, 2.2, 2.2, 5.4])

    # 3 scope and method
    d.heading(T(lang, "3. Scope and method", "3. النطاق والمنهجية"))
    d.table([
        [T(lang, "Scope", "النطاق"), T(lang, "Details", "التفاصيل")],
        [T(lang, "Facility", "المنشأة"), fv("description", "[What the facility does]", "[وصف المنشأة]")],
        [T(lang, "Inside the assessment", "داخل التقييم"), fv("in_scope", "[systems]", "[الأنظمة]")],
        [T(lang, "Outside the assessment", "خارج التقييم"), fv("out_scope", "[systems]", "[الأنظمة]")],
        [T(lang, "Assumptions", "الافتراضات"), fv("assumptions", "[assumptions]", "[الافتراضات]")],
        [T(lang, "Team", "الفريق"),
         ("; " if lang == "en" else "؛ ").join(p[k] for p in ex["participants"]) if ex else T(lang, "[roles]", "[الأدوار]")],
    ], widths=[4.5, 11.5])
    d.para(T(lang, "The workshop followed these steps:", "سارت الورشة على الخطوات التالية:"))
    d.bullets([f"{s['id']}. {s[k]}" + (f" ({s['zcr']})" if s["zcr"] else "") for s in m["steps"]])
    tol = f["tolerable"] if ex else T(lang, "[n]", "[رقم]")
    d.para(T(lang, f"Risk score = likelihood (1-5) x consequence (1-5). The consequence is the worst of five categories: "
                   f"safety, environment, service, financial, regulatory and reputation. Management set the tolerable "
                   f"risk score at **{tol}**: higher scores must be lowered or formally accepted.",
             f"درجة المخاطر = الاحتمالية (1-5) × الأثر (1-5). والأثر هو الأسوأ بين خمس فئات: السلامة والبيئة والخدمة "
             f"والمال والتنظيم والسمعة. وحددت الإدارة حد المخاطر المقبولة عند **{tol}**، وما زاد عنه يجب خفضه أو قبوله "
             f"رسمياً."))

    # 4 zones
    d.heading(T(lang, "4. Zones and conduits", "4. المناطق والقنوات"))
    if ex and images:
        d.image(images[f"zones_{lang}"], 16)
        names = zone_names(ex)
        rows = [[T(lang, "Zone", "المنطقة"), T(lang, "Purpose", "الغرض"), T(lang, "Worst case", "أسوأ احتمال"),
                 T(lang, "Initial risk", "المخاطر الأولية"), T(lang, "SL-T", "المستوى المستهدف")]]
        purpose = {z[0]: (z[3], z[4]) for z in ex["zones"]}
        for z in zones:
            ini = z["initial"]
            rows.append([f"{z['id']} {names[z['id']][0 if lang == 'en' else 1]}",
                         purpose[z["id"]][0 if lang == "en" else 1],
                         ini[k] if ini else "", f"{ini['score']} {lvl(lang, ini['level'])}" if ini else "",
                         z["final"]])
        d.table(rows, widths=[3.4, 3.8, 4.2, 2.4, 2.4])
        d.para(T(lang, f"{len(ex['conduits'])} conduits connect the zones; each one lists the only traffic allowed "
                       "(workbook sheet 5b).",
                 f"تربط {len(ex['conduits'])} قنوات بين المناطق، ولكل قناة قائمة بالاتصالات المسموحة فقط "
                 "(الورقة 5b في ملف التقييم)."))
    else:
        d.placeholder_box(T(lang, "[Insert your zone and conduit drawing]", "[أدرج مخطط المناطق والقنوات]"))
        d.table([[T(lang, "Zone", "المنطقة"), T(lang, "Purpose", "الغرض"), T(lang, "Worst case", "أسوأ احتمال"),
                  T(lang, "Initial risk", "المخاطر الأولية"), T(lang, "SL-T", "المستوى المستهدف")]] +
                [["[ ]"] * 5 for _ in range(4)], widths=[3.4, 3.8, 4.2, 2.4, 2.4])

    # 5 results
    d.heading(T(lang, "5. Risk results", "5. نتائج المخاطر"))
    if ex and images:
        d.image(images[f"heat_{lang}"], 16)
        d.para(T(lang, "Left: today, if none of the new countermeasures existed. Right: once the action plan is done. "
                       "Each number is how many risks fall in that cell.",
                 "اليسار: الوضع اليوم دون الضوابط الجديدة. اليمين: بعد تنفيذ خطة المعالجة. وكل رقم يمثل عدد المخاطر في "
                 "تلك الخانة."))
    else:
        d.placeholder_box(T(lang, "[Insert the two heat maps from workbook sheet 11]",
                            "[أدرج خريطتي المخاطر من الورقة 11 في ملف التقييم]"))

    # 6 SL-T
    d.heading(T(lang, "6. Target security levels (SL-T)", "6. مستويات الأمان المستهدفة"))
    d.para(T(lang, "SL-T says how strong an attacker each zone must resist, from 1 (mistakes) to 4 (state-backed "
                   "groups), for each of the seven foundational requirements (FR). SL-A is our estimate of today.",
             "يبيّن مستوى الأمان المستهدف قوة المهاجم الذي يجب أن تصمد أمامه كل منطقة، من 1 (الأخطاء) إلى 4 (مجموعات "
             "مدعومة من دول)، لكل متطلب من المتطلبات الأساسية السبعة. والمستوى الحالي تقديرنا للوضع اليوم."))
    frs = [fr["id"] for fr in m["foundational_requirements"]]
    head = [T(lang, "Zone", "المنطقة"), "SL-T"] + frs + [T(lang, "Biggest gap", "أكبر فجوة")]
    if ex:
        rows, fills = [head], {}
        for i, z in enumerate(zones, start=1):
            rows.append([z["id"], z["final"]] + [f"{t}/{a}" for t, a in zip(z["t"], z["a"], strict=True)]
                        + [z["max_gap"]])
            for j, g in enumerate(z["gap"]):
                if g:
                    fills[(i, 2 + j)] = {1: "FFEB9C", 2: "F8CBAD"}.get(g, "FF8F8F")
        d.table(rows, widths=[1.6, 1.4] + [1.7] * 7 + [1.8], fills=fills, size=9)
        d.note(T(lang, "Each FR cell shows target / today. Coloured = gap of 1 (yellow), 2 (orange) or 3+ (red).",
                 "كل خانة تعرض المستهدف / الحالي. الملوّن = فجوة 1 (أصفر) أو 2 (برتقالي) أو 3 فأكثر (أحمر)."))
        changed = [z for z in zones if z["final"] != z["suggested"] and z["suggested"]]
        for z in changed:
            d.para(T(lang, f"**{z['id']}:** suggested {z['suggested']}, final {z['final']}. {z['reason_en']}",
                     f"**{z['id']}:** المقترح {z['suggested']} والنهائي {z['final']}. {z['reason_ar']}"))
    else:
        d.table([head] + [["[Z..]", "[ ]"] + ["[ / ]"] * 7 + ["[ ]"] for _ in range(4)],
                widths=[1.6, 1.4] + [1.7] * 7 + [1.8], size=9)

    # 7 action plan
    d.heading(T(lang, "7. Action plan", "7. خطة المعالجة"))
    head = [T(lang, "ID", "الرقم"), T(lang, "Action", "الإجراء"), T(lang, "Owner", "المسؤول"),
            T(lang, "Due", "التاريخ"), T(lang, "Cost (SAR)", "التكلفة (ريال)"), T(lang, "Risks", "المخاطر")]
    if ex:
        rows = [head]
        for a in sorted(ex["actions"], key=lambda a: (a[7], a[0])):
            rows.append([a[0], a[3] if lang == "en" else a[4], a[5] if lang == "en" else a[6], a[7], money(a[8]),
                         a[2]])
        rows.append(["", T(lang, "Total", "الإجمالي"), "", "", money(total_cost), ""])
        d.table(rows, widths=[1.5, 6.2, 3.3, 2.3, 2.1, 2], size=9)
        d.note(T(lang, "Costs are rough estimates for budgeting; get quotes before you buy.",
                 "التكاليف تقديرية للميزانية فقط؛ اطلب عروض أسعار قبل الشراء."))
    else:
        d.table([head] + [["[A..]", "[ ]", "[ ]", "[ ]", "[ ]", "[ ]"] for _ in range(6)],
                widths=[1.5, 6.2, 3.3, 2.3, 2.1, 2])

    # 8 acceptance
    d.heading(T(lang, "8. Risks that need your acceptance", "8. مخاطر تحتاج قبولكم"))
    head = [T(lang, "Form", "النموذج"), T(lang, "Risk", "الخطر"), T(lang, "Score after plan", "الدرجة بعد الخطة"),
            T(lang, "Why it cannot be lowered now", "لماذا يتعذر خفضه الآن"),
            T(lang, "Compensating controls", "الضوابط التعويضية"), T(lang, "Valid until", "صالح حتى")]
    if ex:
        byid = {r["id"]: r for r in risks}
        rows = [head]
        for a in ex["acceptances"]:
            r = byid[a["risk"]]
            rows.append([a["id"], f"{r['id']}: {r[f'scenario_{k}']}", f"{r['after']} {lvl(lang, r['level_after'])}",
                         a[f"why_{k}"], a[f"compensating_{k}"], a["until"]])
        d.table(rows, widths=[1.6, 3.4, 2, 3.6, 3.6, 2.4], size=9)
    else:
        d.table([head] + [["[RA-..]", "[ ]", "[ ]", "[ ]", "[ ]", "[ ]"] for _ in range(2)],
                widths=[1.6, 3.4, 2, 3.6, 3.6, 2.4])
    d.para(T(lang, "Each accepted risk has a signed risk acceptance form (OTCC 1-3-1-6 and 1-3-1-7).",
             "لكل خطر مقبول نموذج قبول موقّع (ضوابط OTCC 1-3-1-6 و1-3-1-7)."))

    # 9 OTCC
    d.heading(T(lang, "9. How this supports NCA OTCC", "9. كيف يدعم هذا ضوابط OTCC"))
    rows = [[T(lang, "OTCC", "الضابط"), T(lang, "Control (paraphrase)", "الضابط (بتصرف)"),
             T(lang, "Evidence in this assessment", "الدليل في هذا التقييم")]]
    for o in m["otcc_links"][:8]:
        rows.append([o["id"], o[k], o[f"kit_{k}"]])
    d.table(rows, widths=[1.8, 7, 7.2], size=9)
    d.note(T(lang, "Control titles are paraphrased. The official Arabic NCA text is binding.",
             "عناوين الضوابط مختصرة بتصرف، والنص العربي الرسمي من الهيئة هو المرجع الملزم."))

    # 10 approval
    d.heading(T(lang, "10. Approval", "10. الاعتماد"))
    d.table([[T(lang, "Role", "الدور"), T(lang, "Name", "الاسم"), T(lang, "Signature", "التوقيع"), T(lang, "Date", "التاريخ")],
             [T(lang, "Prepared by (OT security lead)", "أعدّه (مسؤول أمن التقنية التشغيلية)"), "", "", ""],
             [T(lang, "Reviewed by (cybersecurity function)", "راجعه (إدارة الأمن السيبراني)"), "", "", ""],
             [T(lang, "Approved by (risk owner)", "اعتمده (مالك المخاطر)"), "", "", ""]],
            widths=[6, 4, 3.5, 2.5], size=10)
    for row in d.d.tables[-1].rows[1:]:
        _set(row._tr.get_or_add_trPr(), "w:trHeight", **{"w:val": "620"})

    # appendix
    if ex:
        d.page_break()
        d.heading(T(lang, "Appendix A. All risks", "الملحق أ. جميع المخاطر"))
        rows, fills = [[T(lang, "ID", "الرقم"), T(lang, "Zone", "المنطقة"), T(lang, "Scenario", "السيناريو"),
                        T(lang, "Today", "اليوم"), T(lang, "After", "بعد"), T(lang, "Countermeasures", "الضوابط")]], {}
        for i, r in enumerate(risks, start=1):
            rows.append([r["id"], r["zone"], r[f"scenario_{k}"], r["before"], r["after"], ", ".join(r["cms"])])
            fills[(i, 3)] = LEVEL_FILL[r["level_before"]["id"]]
            fills[(i, 4)] = LEVEL_FILL[r["level_after"]["id"]]
        d.table(rows, widths=[1.5, 1.7, 7.2, 1.5, 1.5, 3.4], fills=fills, size=9)
        d.para(T(lang, "Full details (weakness, existing controls, scores per category, owners) are in the workbook.",
                 "التفاصيل الكاملة (الثغرة والضوابط الحالية ودرجات كل فئة والمالكون) موجودة في ملف التقييم."))
    d.footer(T(lang, f"Made with {REPO} - {REPO_URL}", f"أُعدّ باستخدام {REPO} - {REPO_URL}"))
    d.save(out)


# ---------------------------------------------------------------- risk acceptance form
def risk_acceptance(m: dict, lang: str, out: Path, ex: dict | None = None) -> None:
    d = Doc(lang)
    k = "en" if lang == "en" else "ar"
    d.para(T(lang, "Risk acceptance form", "نموذج قبول المخاطر"), bold=True, size=18, colour=TEAL, center=True)
    d.para(T(lang, "For a risk that stays above the tolerable level (OTCC 1-3-1-6 and 1-3-1-7)",
             "لخطر يبقى فوق حد المخاطر المقبولة (ضوابط OTCC 1-3-1-6 و1-3-1-7)"), colour=GREY, center=True,
           space_after=10)
    if ex:
        a = ex["acceptances"][0]
        r = next(x for x in risk_rows(m, ex) if x["id"] == a["risk"])
        f = ex["facility"]
        vals = [a["id"], f[f"name_{k}"], f"{r['id']}: {r[f'scenario_{k}']}", r["zone"],
                f"{r['before']} ({lvl(lang, r['level_before'])})", f"{r['after']} ({lvl(lang, r['level_after'])})",
                str(f["tolerable"]), a[f"why_{k}"], a[f"compensating_{k}"], a["until"], a["review"],
                T(lang, "Any new vulnerability for these HMIs, any incident, or any change to the SCADA upgrade date.",
                  "أي ثغرة جديدة في هذه الشاشات، أو أي حادث، أو أي تغيير في موعد ترقية SCADA.")]
    else:
        vals = ["[RA-..]"] + ["" for _ in range(11)]
    labels = [("Form number", "رقم النموذج"), ("Facility", "المنشأة"), ("Risk (ID and short description)", "الخطر (الرقم والوصف)"),
              ("Zone", "المنطقة"), ("Risk score today", "درجة المخاطر اليوم"),
              ("Risk score after the action plan", "درجة المخاطر بعد خطة المعالجة"), ("Tolerable level", "حد المخاطر المقبولة"),
              ("Why the risk cannot be lowered now", "لماذا يتعذر خفض الخطر الآن"),
              ("Compensating controls in place", "الضوابط التعويضية المطبّقة"),
              ("Acceptance valid until", "صلاحية القبول حتى"), ("Review date", "تاريخ المراجعة"),
              ("Re-assess earlier if", "يعاد التقييم قبل ذلك إذا")]
    rows = [[T(lang, "Item", "البند"), T(lang, "Details", "التفاصيل")]]
    rows += [[T(lang, en, ar), v] for (en, ar), v in zip(labels, vals, strict=True)]
    d.table(rows, widths=[5.5, 10.5])
    for row in d.d.tables[-1].rows[1:]:
        _set(row._tr.get_or_add_trPr(), "w:trHeight", **{"w:val": "520"})
    d.heading(T(lang, "Decision", "القرار"), 2)
    d.para(T(lang, "☐ Accepted with the compensating controls above     ☐ Not accepted: treat the risk",
             "☐ مقبول مع الضوابط التعويضية أعلاه     ☐ غير مقبول: يجب معالجة الخطر"))
    d.heading(T(lang, "Signatures", "التوقيعات"), 2)
    d.table([[T(lang, "Role", "الدور"), T(lang, "Name", "الاسم"), T(lang, "Signature", "التوقيع"), T(lang, "Date", "التاريخ")],
             [T(lang, "Risk owner", "مالك المخاطر"), "", "", ""],
             [T(lang, "Cybersecurity function", "إدارة الأمن السيبراني"), "", "", ""],
             [T(lang, "Facility manager", "مدير المنشأة"), "", "", ""]], widths=[5, 4.5, 4, 2.5])
    for row in d.d.tables[-1].rows[1:]:
        _set(row._tr.get_or_add_trPr(), "w:trHeight", **{"w:val": "620"})
    d.note(T(lang, "Keep the signed form with the risk register. An acceptance is never permanent: review it on the "
                   "date above.", "احفظ النموذج الموقّع مع سجل المخاطر. القبول ليس دائماً، فراجعه في التاريخ المحدد."))
    if ex:
        d.note(T(lang, "EXAMPLE for a fictional facility. Names and signatures are left blank on purpose.",
                 "مثال لمنشأة افتراضية. تُركت الأسماء والتوقيعات فارغة عمداً."))
    d.footer(T(lang, f"Made with {REPO}", f"أُعدّ باستخدام {REPO}"))
    d.save(out)


# ---------------------------------------------------------------- zone requirements
def zone_requirements(m: dict, lang: str, out: Path, ex: dict | None = None) -> None:
    d = Doc(lang)
    k = "en" if lang == "en" else "ar"
    d.para(T(lang, "Zone cybersecurity requirements", "متطلبات الأمن السيبراني للمناطق"), bold=True, size=18,
           colour=TEAL, center=True)
    d.para(T(lang, "Step 6 (ZCR 6). Give this to projects, integrators and suppliers who work in a zone.",
             "الخطوة 6 (ZCR 6). تُسلَّم للمشاريع والمتكاملين والمورّدين الذين يعملون في المنطقة."), colour=GREY,
           center=True, space_after=10)
    frs = m["foundational_requirements"]
    cms = cm_map(m)
    if not ex:
        zones = [None]
    else:
        zones = zone_summary(m, ex)
        d.para(T(lang, f"Facility: **{ex['facility']['name_en']}**", f"المنشأة: **{ex['facility']['name_ar']}**"))
    for z in zones:
        if z is None:
            d.heading(T(lang, "Zone [ID and name]", "المنطقة [الرقم والاسم]"))
            d.table([[T(lang, "Item", "البند"), T(lang, "Details", "التفاصيل")],
                     [T(lang, "Purpose", "الغرض"), ""], [T(lang, "Assets", "الأصول"), ""],
                     [T(lang, "Owner", "المالك"), ""], [T(lang, "Conduits (allowed traffic)", "القنوات (الاتصالات المسموحة)"), ""]],
                    widths=[5, 11])
            d.table([[T(lang, "Foundational requirement", "المتطلب الأساسي"), "SL-T"]] +
                    [[f"{f['id']} {f[k]}", ""] for f in frs], widths=[11, 3])
            d.heading(T(lang, "Required countermeasures", "الضوابط المطلوبة"), 2)
            d.table([[T(lang, "ID", "الرقم"), T(lang, "Countermeasure", "الضابط"), "IEC 62443-3-3", "OTCC"]] +
                    [["", "", "", ""] for _ in range(5)], widths=[1.5, 9.5, 3, 2])
            d.heading(T(lang, "Assumptions and limits the operator must keep", "افتراضات وقيود يجب أن يلتزم بها التشغيل"), 2)
            d.bullets([T(lang, "[assumption]", "[افتراض]"), T(lang, "[limit]", "[قيد]")])
            continue
        zinfo = next(x for x in ex["zones"] if x[0] == z["id"])
        d.heading(f"{z['id']} {z[k]}")
        conduits = [c for c in ex["conduits"] if z["id"] in (c[1], c[2])]
        cond_txt = ("; " if lang == "en" else "؛ ").join(f"{c[0]} ({c[1]}-{c[2]}): {c[5] if lang == 'en' else c[6]}"
                                                           for c in conduits)
        d.table([[T(lang, "Item", "البند"), T(lang, "Details", "التفاصيل")],
                 [T(lang, "Purpose", "الغرض"), zinfo[3] if lang == "en" else zinfo[4]],
                 [T(lang, "Assets", "الأصول"), zinfo[5]],
                 [T(lang, "Final SL-T", "المستوى المستهدف النهائي"), z["final"]],
                 [T(lang, "Conduits (allowed traffic)", "القنوات (الاتصالات المسموحة)"), cond_txt]], widths=[5, 11])
        d.table([[T(lang, "Foundational requirement", "المتطلب الأساسي"), "SL-T", T(lang, "Today (SL-A)", "الحالي")]] +
                [[f"{f['id']} {f[k]}", t, a] for f, t, a in zip(frs, z["t"], z["a"], strict=True)],
                widths=[10, 2.5, 2.5])
        zr = [r for r in risk_rows(m, ex) if r["zone"] == z["id"]]
        ids = sorted({c for r in zr for c in r["cms"]})
        if ids:
            d.heading(T(lang, "Required countermeasures", "الضوابط المطلوبة"), 2)
            d.table([[T(lang, "ID", "الرقم"), T(lang, "Countermeasure", "الضابط"), "IEC 62443-3-3", "OTCC"]] +
                    [[i, cms[i][k], cms[i]["sr"], cms[i]["otcc"]] for i in ids], widths=[1.5, 9.5, 3, 2], size=9)
        else:
            d.para(T(lang, "Initial risk was tolerable: keep the basic controls and the conduit rules.",
                     "المخاطر الأولية مقبولة: حافظ على الضوابط الأساسية وقواعد القنوات."))
    d.heading(T(lang, "Apply to every zone", "ينطبق على كل المناطق"), 2)
    d.bullets([
        T(lang, "New devices must reach the zone's SL-T capability (ask the supplier for IEC 62443-4-2 or an SL-C "
                "statement).", "يجب أن تصل قدرة الأجهزة الجديدة إلى مستوى المنطقة المستهدف (اطلب من المورّد شهادة "
                               "IEC 62443-4-2 أو بيان قدرة المستوى)."),
        T(lang, "No new link between zones without a change request and an update of the conduit list.",
          "لا اتصال جديد بين المناطق دون طلب تغيير وتحديث قائمة القنوات."),
        T(lang, "Re-assess the zone after any big change, incident or new threat.",
          "أعد تقييم المنطقة بعد أي تغيير كبير أو حادث أو تهديد جديد."),
    ])
    d.footer(T(lang, f"Made with {REPO}", f"أُعدّ باستخدام {REPO}"))
    d.save(out)


# ---------------------------------------------------------------- workshop pack
AGENDA = [
    ("Day 1", "اليوم الأول", "08:00", "Welcome, goals, how the day works", "الترحيب والأهداف وطريقة العمل", "0"),
    ("", "", "08:30", "Agree scales and tolerable risk (confirm what management approved)",
     "اعتماد المقاييس وحد المخاطر المقبولة (تأكيد ما اعتمدته الإدارة)", "0"),
    ("", "", "09:15", "Scope: draw the line, walk the network drawing", "النطاق: رسم الحدود ومراجعة مخطط الشبكة", "1"),
    ("", "", "10:30", "Break", "استراحة", ""),
    ("", "", "10:45", "Asset list: in or out, group similar devices", "قائمة الأصول: داخل أو خارج، وجمع المتشابه", "1"),
    ("", "", "11:30", "Initial risk: worst case per system group", "المخاطر الأولية: أسوأ احتمال لكل مجموعة أنظمة", "2"),
    ("", "", "12:30", "Prayer and lunch", "الصلاة والغداء", ""),
    ("", "", "13:30", "Zones and conduits: draft on the whiteboard", "المناطق والقنوات: مسودة على السبورة", "3"),
    ("", "", "15:00", "Which zones need a detailed assessment?", "أي المناطق تحتاج تقييماً تفصيلياً؟", "4"),
    ("", "", "15:30", "Close: open questions and homework", "الختام: الأسئلة المفتوحة والمهام", ""),
    ("Day 2", "اليوم الثاني", "08:00", "Threat scenarios: pick and adapt from sheet 6", "سيناريوهات التهديد: الاختيار والتكييف من الورقة 6", "5"),
    ("", "", "08:45", "Detailed risk, zone by zone (most critical zone first)", "التقييم التفصيلي منطقة منطقة (الأخطر أولاً)", "5"),
    ("", "", "10:30", "Break", "استراحة", ""),
    ("", "", "10:45", "Detailed risk continued; countermeasures and risk after", "إكمال التقييم؛ الضوابط والمخاطر بعدها", "5"),
    ("", "", "12:30", "Prayer and lunch", "الصلاة والغداء", ""),
    ("", "", "13:30", "SL-T per zone and conduit; SL-A estimate", "المستوى المستهدف لكل منطقة وقناة؛ وتقدير الحالي", "5"),
    ("", "", "14:30", "Action plan: owners, dates, rough cost", "خطة المعالجة: المسؤولون والتواريخ والتكلفة", "5"),
    ("", "", "15:15", "Risks above tolerable: treat or prepare acceptance", "المخاطر فوق الحد: معالجة أو تجهيز قبول", "5"),
    ("", "", "15:45", "Close: next steps to report and approval", "الختام: الخطوات التالية للتقرير والاعتماد", "6-7"),
]


def workshop_pack(m: dict, lang: str, out: Path) -> None:
    d = Doc(lang)
    k = "en" if lang == "en" else "ar"
    d.para(T(lang, "Workshop pack", "حقيبة الورشة"), bold=True, size=18, colour=TEAL, center=True)
    d.para(T(lang, "Agenda, attendance sheet and facilitator checklist. Print before the workshop.",
             "جدول الأعمال وكشف الحضور وقائمة تحقق الميسّر. اطبعها قبل الورشة."), colour=GREY, center=True,
           space_after=10)
    d.heading(T(lang, "Two-day agenda", "جدول أعمال يومين"))
    rows = [[T(lang, "Day", "اليوم"), T(lang, "Time", "الوقت"), T(lang, "Session", "الجلسة"), T(lang, "Step", "الخطوة")]]
    for day_en, day_ar, time, en, ar, step in AGENDA:
        rows.append([day_en if lang == "en" else day_ar, time, en if lang == "en" else ar, step])
    d.table(rows, widths=[2.4, 1.8, 10, 1.8], size=9.5)
    d.note(T(lang, "Small site? The one-day version in workshop/README.md skips the asset walk and uses the starting "
                   "threat list as is.", "منشأة صغيرة؟ النسخة ذات اليوم الواحد في workshop/README.ar.md تختصر مراجعة "
                                       "الأصول وتستخدم قائمة التهديدات كما هي."))
    d.heading(T(lang, "Attendance", "كشف الحضور"))
    d.table([[T(lang, "Name", "الاسم"), T(lang, "Role", "الدور"), T(lang, "Department", "الإدارة"),
              T(lang, "Day 1", "اليوم 1"), T(lang, "Day 2", "اليوم 2")]] + [["", "", "", "", ""] for _ in range(10)],
            widths=[4.5, 4, 3.5, 2, 2])
    for row in d.d.tables[-1].rows[1:]:
        _set(row._tr.get_or_add_trPr(), "w:trHeight", **{"w:val": "480"})
    d.heading(T(lang, "Facilitator checklist", "قائمة تحقق الميسّر"))
    items = [
        ("Two weeks before: management agreed the scales and the tolerable risk score.",
         "قبل أسبوعين: اعتمدت الإدارة المقاييس وحد المخاطر المقبولة."),
        ("Network drawing, asset inventory, firewall rules and last audit findings collected.",
         "جُمعت مخططات الشبكة وسجل الأصول وقواعد الجدران النارية وملاحظات آخر تدقيق."),
        ("Process safety studies (HAZOP / PHA) available; process safety engineer invited.",
         "دراسات السلامة (HAZOP / PHA) متاحة، ومهندس السلامة مدعو."),
        ("Operations, control engineering, network, IT security and SOC invited; risk owner attends the close.",
         "دُعي التشغيل وهندسة التحكم والشبكات وأمن تقنية المعلومات ومركز العمليات، ويحضر مالك المخاطر الختام."),
        ("Workbook copied and renamed for this facility; projector and whiteboard ready.",
         "نُسخ ملف التقييم وسُمّي باسم المنشأة، والجهاز والسبورة جاهزان."),
        ("Ground rule: we score the risk, not the people. Write the reason next to every number.",
         "قاعدة: نقيّم المخاطر لا الأشخاص، ونكتب السبب بجانب كل رقم."),
        ("After: report drafted within a week; approval meeting booked.",
         "بعد الورشة: مسودة التقرير خلال أسبوع، وحجز اجتماع الاعتماد."),
        ("Files are confidential: they describe how to attack the plant. Share them only with the team.",
         "الملفات سرية لأنها تصف طرق مهاجمة المنشأة، فلا تشاركها إلا مع الفريق."),
    ]
    for en, ar in items:
        d.para("☐ " + (en if lang == "en" else ar), space_after=3)
    d.heading(T(lang, "The steps at a glance", "الخطوات باختصار"))
    d.table([[T(lang, "Step", "الخطوة"), T(lang, "Name", "الاسم"), T(lang, "Output", "الناتج")]] +
            [[s["id"], s[k], s[f"output_{k}"]] for s in m["steps"]], widths=[1.4, 6, 8.6], size=9)
    d.footer(T(lang, f"Made with {REPO}", f"أُعدّ باستخدام {REPO}"))
    d.save(out)


__all__ = ["management_report", "risk_acceptance", "zone_requirements", "workshop_pack", "initial_rows"]
