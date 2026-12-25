"""Build web/index.html: a one-page risk and SL-T calculator that works offline and on a phone.

The scales come from data/method.yaml, so the page always matches the workbook.
"""

from __future__ import annotations

import json
from pathlib import Path

from common import REPO_URL

PAGE = r"""<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OT risk and SL-T calculator | ot-risk-assessment-ksa</title>
<meta name="description" content="Score one OT cyber risk scenario and get a suggested target security level (SL-T). Free, works offline.">
<style>
:root{--teal:#0F6E6E;--bg:#f6f8f8;--card:#fff;--text:#1d2b2b;--muted:#5b6b6b;--line:#d5dede}
*{box-sizing:border-box}
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Tahoma,"Noto Sans Arabic",Arial,sans-serif;background:var(--bg);color:var(--text);line-height:1.5}
header{background:var(--teal);color:#fff;padding:14px 18px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
header h1{font-size:1.15rem;margin:0}
header button{background:#fff;color:var(--teal);border:0;border-radius:6px;padding:6px 12px;font-weight:600;cursor:pointer;font-size:.95rem}
main{max-width:980px;margin:0 auto;padding:16px;display:grid;grid-template-columns:1fr 1fr;gap:16px}
@media (max-width:760px){main{grid-template-columns:1fr}}
section{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px}
h2{font-size:1.05rem;margin:0 0 10px;color:var(--teal)}
label{display:block;font-weight:600;margin:12px 0 4px}
select{width:100%;max-width:100%;text-overflow:ellipsis;padding:8px;border:1px solid var(--line);border-radius:6px;font-size:1rem;background:#fff;color:var(--text)}
.hint{color:var(--muted);font-size:.88rem;margin:2px 0 0}
.result{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:6px}
.box{border-radius:8px;padding:12px;text-align:center;border:1px solid var(--line)}
.box .n{font-size:2rem;font-weight:700}
.box .t{font-size:.9rem;color:var(--muted)}
.verdict{margin-top:12px;padding:12px;border-radius:8px;font-weight:600}
.ok{background:#C6EFCE}.no{background:#FFC7CE}
table{border-collapse:collapse;width:100%;font-size:.9rem;margin-top:8px}
th,td{border:1px solid var(--line);padding:6px;text-align:center}
th{background:var(--teal);color:#fff;font-weight:600}
td.cur{outline:3px solid #222;outline-offset:-3px;font-weight:700}
.wide{grid-column:1/-1}
footer{max-width:980px;margin:0 auto;padding:8px 16px 28px;color:var(--muted);font-size:.85rem}
a{color:var(--teal)}
@page{size:A4;margin:15mm}
@media print{
  body{background:#fff}
  header{-webkit-print-color-adjust:exact;print-color-adjust:exact}
  header button{display:none}
  main{display:block;max-width:none;padding:0}
  section{break-inside:avoid;margin-bottom:10px}
  .box,td,.verdict{-webkit-print-color-adjust:exact;print-color-adjust:exact}
  footer{padding:8px 0 0}
}
</style>
</head>
<body>
<header>
  <h1 id="title"></h1>
  <button id="lang" type="button" aria-label="Switch language"></button>
</header>
<main>
  <section>
    <h2 id="h-inputs"></h2>
    <label for="lk" id="l-lk"></label>
    <select id="lk"></select>
    <p class="hint" id="lk-hint"></p>
    <div id="cats"></div>
    <label for="att" id="l-att"></label>
    <select id="att"></select>
    <p class="hint" id="att-hint"></p>
    <label for="tol" id="l-tol"></label>
    <select id="tol"></select>
    <p class="hint" id="tol-hint"></p>
  </section>
  <section>
    <h2 id="h-result"></h2>
    <div class="result">
      <div class="box" id="b-c"><div class="n" id="r-c"></div><div class="t" id="t-c"></div></div>
      <div class="box" id="b-score"><div class="n" id="r-score"></div><div class="t" id="t-score"></div></div>
      <div class="box" id="b-level"><div class="n" id="r-level" style="font-size:1.4rem"></div><div class="t" id="t-level"></div></div>
      <div class="box" id="b-slt"><div class="n" id="r-slt"></div><div class="t" id="t-slt"></div></div>
    </div>
    <div class="verdict" id="verdict"></div>
    <p class="hint" id="slt-text"></p>
    <table id="matrix" aria-label="Risk matrix"></table>
  </section>
  <section class="wide">
    <h2 id="h-sl"></h2>
    <table id="sl"></table>
    <p class="hint" id="note"></p>
  </section>
</main>
<footer id="foot"></footer>
<script>
const M = __DATA__;
const UI = {
  en:{title:"OT risk and SL-T calculator",lang:"العربية",inputs:"1. Score one scenario",lk:"Likelihood",
      att:"Who could do it? (attacker)",tol:"Tolerable risk score (set by management)",
      tolHint:"Scores at or below this are accepted. The kit's default is 6.",result:"2. Result",c:"Consequence (worst category)",
      score:"Risk score = likelihood x consequence",level:"Risk level",slt:"Suggested SL-T",
      ok:"Tolerable: document it and keep the controls working.",no:"Not tolerable: add countermeasures or ask the risk owner to accept it in writing.",
      sltText:"Suggested SL-T is the attacker level, capped by how bad the consequence is. It is this kit's starting point for discussion, not a rule of IEC 62443. Your team writes the final value and why.",
      hsl:"Security levels (SL) in plain words",slcol:"Protects against",
      note:"Unofficial. Scales and wording come from data/method.yaml in the repository. Use the Excel workbook for a full assessment.",
      foot:'Part of <a href="__REPO__">ot-risk-assessment-ksa</a>. Free, works offline, sends nothing anywhere.',matrix:"L \\ C"},
  ar:{title:"حاسبة المخاطر ومستوى الأمان المستهدف",lang:"English",inputs:"1. قيّم سيناريو واحداً",lk:"الاحتمالية",
      att:"من يستطيع تنفيذه؟ (المهاجم)",tol:"حد المخاطر المقبولة (تحدده الإدارة)",
      tolHint:"الدرجات المساوية له أو الأقل مقبولة. القيمة الافتراضية في الحقيبة 6.",result:"2. النتيجة",c:"الأثر (أسوأ فئة)",
      score:"درجة المخاطر = الاحتمالية × الأثر",level:"مستوى المخاطر",slt:"مستوى الأمان المقترح",
      ok:"مقبولة: وثّقها وحافظ على عمل الضوابط.",no:"غير مقبولة: أضف ضوابط، أو اطلب من مالك المخاطر قبولها كتابياً.",
      sltText:"المستوى المقترح = مستوى المهاجم، بحد أقصى حسب شدة الأثر. هذه نقطة بداية للنقاش من هذه الحقيبة، وليست قاعدة من IEC 62443. والفريق يكتب القيمة النهائية وسببها.",
      hsl:"مستويات الأمان بلغة بسيطة",slcol:"يحمي من",
      note:"غير رسمي. المقاييس والنصوص من ملف data/method.yaml في المستودع. استخدم ملف Excel للتقييم الكامل.",
      foot:'جزء من مشروع <a href="__REPO__">ot-risk-assessment-ksa</a>. مجاني، يعمل دون إنترنت، ولا يرسل أي بيانات.',matrix:"الاحتمالية \\ الأثر"}
};
let lang = (new URLSearchParams(location.search).get("lang") || (navigator.language||"").slice(0,2)) === "ar" ? "ar" : "en";
const state = {lk:3, cats:M.consequence_categories.map(()=>0), att:2, tol:M.tolerable_default};
const $ = id => document.getElementById(id);
function levelOf(s){return M.risk_levels.find(l=>s>=l.min && s<=l.max);}
function opt(sel, items, val){sel.innerHTML="";items.forEach(([v,t])=>{const o=document.createElement("option");o.value=v;o.textContent=t;if(String(v)===String(val))o.selected=true;sel.appendChild(o);});}
function render(){
  const u = UI[lang], k = lang;
  document.documentElement.lang = lang; document.documentElement.dir = lang==="ar"?"rtl":"ltr";
  document.title = u.title + " | ot-risk-assessment-ksa";
  $("title").textContent=u.title; $("lang").textContent=u.lang; $("h-inputs").textContent=u.inputs;
  $("l-lk").textContent=u.lk; $("l-att").textContent=u.att; $("l-tol").textContent=u.tol; $("tol-hint").textContent=u.tolHint;
  $("h-result").textContent=u.result; $("t-c").textContent=u.c; $("t-score").textContent=u.score; $("t-level").textContent=u.level;
  $("t-slt").textContent=u.slt; $("slt-text").textContent=u.sltText; $("h-sl").textContent=u.hsl; $("note").textContent=u.note;
  $("foot").innerHTML=u.foot;
  opt($("lk"), M.likelihood.map(x=>[x.score, x.score+" - "+x[k]]), state.lk);
  $("lk-hint").textContent = M.likelihood.find(x=>x.score==state.lk)["hint_"+k];
  const cats=$("cats"); cats.innerHTML="";
  M.consequence_categories.forEach((c,i)=>{
    const lab=document.createElement("label"); lab.textContent=c[k]; lab.htmlFor="cat"+i;
    const s=document.createElement("select"); s.id="cat"+i;
    opt(s, [[0, "0 - "+(k==="ar"?"لا ينطبق":"Not relevant")]].concat(M.consequence_names.map(n=>[n.score, n.score+" - "+n[k]])), state.cats[i]);
    s.onchange=()=>{state.cats[i]=+s.value;render();};
    const hint=document.createElement("p"); hint.className="hint"; hint.id="cat"+i+"-hint";
    hint.textContent = state.cats[i] ? c.levels[state.cats[i]-1][k] : "";
    cats.appendChild(lab); cats.appendChild(s); cats.appendChild(hint);
  });
  opt($("att"), M.attackers.map(a=>[a.level, a.level+" - "+a["short_"+k]]), state.att);
  $("att-hint").textContent = M.attackers.find(a=>a.level==state.att)[k];
  opt($("tol"), Array.from({length:25},(_,i)=>[i+1,String(i+1)]), state.tol);
  const c = Math.max(...state.cats), score = c*state.lk;
  $("r-c").textContent = c || "-";
  $("r-score").textContent = c ? score : "-";
  const lv = c ? levelOf(score) : null;
  $("r-level").textContent = lv ? lv[k] : "-";
  ["b-score","b-level"].forEach(id=>$(id).style.background = lv ? "#"+lv.colour : "");
  const slt = c ? Math.min(state.att, M.slt_cap_by_consequence[c]) : 0;
  $("r-slt").textContent = c ? slt : "-";
  const v=$("verdict");
  if(!c){v.className="verdict";v.textContent=k==="ar"?"اختر الأثر في فئة واحدة على الأقل.":"Pick a consequence in at least one category.";}
  else if(score<=state.tol){v.className="verdict ok";v.textContent=u.ok;}
  else{v.className="verdict no";v.textContent=u.no;}
  const mt=$("matrix"); let h="<tr><th>"+u.matrix+"</th>"+[1,2,3,4,5].map(x=>"<th>"+x+"</th>").join("")+"</tr>";
  for(let l=5;l>=1;l--){h+="<tr><th>"+l+"</th>";for(let x=1;x<=5;x++){const s=l*x;h+='<td class="'+(l==state.lk&&x==c?"cur":"")+'" style="background:#'+levelOf(s).colour+'">'+s+"</td>";}h+="</tr>";}
  mt.innerHTML=h;
  $("sl").innerHTML="<tr><th>SL</th><th>"+u.slcol+"</th></tr>"+M.security_levels.map(s=>"<tr><td>"+s.sl+"</td><td style='text-align:start'>"+s[k]+"</td></tr>").join("");
}
$("lk").onchange=e=>{state.lk=+e.target.value;render();};
$("att").onchange=e=>{state.att=+e.target.value;render();};
$("tol").onchange=e=>{state.tol=+e.target.value;render();};
$("lang").onclick=()=>{lang=lang==="ar"?"en":"ar";render();};
state.cats[2]=3;
render();
</script>
</body>
</html>
"""


def build(m: dict, out: Path) -> None:
    keep = {k: m[k] for k in ("likelihood", "consequence_categories", "consequence_names", "risk_levels",
                              "tolerable_default", "security_levels", "attackers")}
    keep["slt_cap_by_consequence"] = {str(k): v for k, v in m["slt_cap_by_consequence"].items()}
    data = json.dumps(keep, ensure_ascii=False, separators=(",", ":"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(PAGE.replace("__DATA__", data).replace("__REPO__", REPO_URL), encoding="utf-8")
