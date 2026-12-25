# ot-risk-assessment-ksa

**A free, step-by-step workshop kit for OT cybersecurity risk assessment, following the IEC 62443-3-2 process and linked to the Saudi NCA OTCC controls. No coding needed.**

[![ci](https://github.com/abbashuss95/ot-risk-assessment-ksa/actions/workflows/ci.yml/badge.svg)](https://github.com/abbashuss95/ot-risk-assessment-ksa/actions/workflows/ci.yml)
![steps](https://img.shields.io/badge/IEC%2062443--3--2-ZCR%201--7-0F6E6E)
![languages](https://img.shields.io/badge/language-English%20%7C%20%D8%A7%D9%84%D8%B9%D8%B1%D8%A8%D9%8A%D8%A9-0F6E6E)
![no coding](https://img.shields.io/badge/coding-not%20needed-2E7D32)
![licence](https://img.shields.io/badge/licence-CC%20BY%204.0%20%2B%20MIT-lightgrey)

You run a two-day workshop with operations, control engineering, safety and IT. You come out with **zones and conduits**, a **risk score for every realistic attack scenario**, a **target security level (SL-T) for every zone**, an **action plan with costs**, and a **management report in Arabic or English** ready to sign.

[اقرأ بالعربي](README.ar.md)

> **Unofficial.** Not made or endorsed by the NCA, ISA or IEC. IEC 62443 is a paid, copyrighted standard: this kit follows its steps in its own words and uses only its identifiers (ZCR, FR, SR, SL). The official Arabic OTCC text from the NCA is the binding version.

![The filled detailed-risk sheet of the example water plant: scenario, weakness, scores before and after, suggested SL-T](docs/images/workbook-detailed-risk.png)

## Contents

- [What you get](#what-you-get)
- [How the workshop works](#how-the-workshop-works)
- [Start in 5 steps (no coding)](#start-in-5-steps-no-coding)
- [See a finished example](#see-a-finished-example)
- [How risk and SL-T are worked out](#how-risk-and-sl-t-are-worked-out)
- [Link to NCA OTCC](#link-to-nca-otcc)
- [Screenshots](#screenshots)
- [Questions people ask](#questions-people-ask)
- [For maintainers](#for-maintainers)
- [Licence](#licence)

## What you get

| File | What it is for |
|---|---|
| [`templates/OT-Risk-Assessment-Workbook.xlsx`](templates/OT-Risk-Assessment-Workbook.xlsx) | **Start here.** One Excel file with 17 sheets: scope, assets, scales, initial risk, zones, conduits, threats, detailed risk, SL-T, actions, risk register, dashboard, countermeasures, OTCC links, glossary. Every score is a formula. Headings in English and Arabic |
| [`templates/word/ar/`](templates/word/ar/) and [`templates/word/en/`](templates/word/en/) | Word templates: **management report**, **risk acceptance form**, **zone requirements** (for projects and suppliers), **workshop pack** (agenda, attendance, facilitator checklist) |
| [`workshop/`](workshop/README.md) | The facilitator guide: what to do in each step, who must be in the room, how long it takes, common mistakes, and a one-day version for small sites |
| [`examples/sample-water-plant/`](examples/sample-water-plant/) | A **finished assessment** of a made-up water treatment plant: filled workbook, Arabic and English reports, acceptance form, zone requirements |
| [`web/index.html`](web/index.html) | A one-page **calculator**: score one scenario and see the risk level and suggested SL-T. Works offline and on a phone |
| [`docs/method.md`](docs/method.md) | The method in plain words, with the reasons behind each rule |
| [`docs/catalog.md`](docs/catalog.md) | All scales, the 15 threat scenarios and 22 countermeasures on one page |

## How the workshop works

The kit follows the order of the IEC 62443-3-2 process (steps ZCR 1 to ZCR 7), with a step 0 to prepare.

```mermaid
flowchart TD
    P["0. Prepare<br/>team, scales, tolerable risk"] --> S1
    S1["1. Scope (ZCR 1)<br/>draw the line, list assets"] --> S2
    S2["2. Initial risk (ZCR 2)<br/>worst case per system"] --> S3
    S3["3. Zones and conduits (ZCR 3)"] --> S4{"4. Worst case already<br/>tolerable? (ZCR 4)"}
    S4 -- "Yes" --> D["Document and stop<br/>for that zone"]
    S4 -- "No" --> S5
    S5["5. Detailed risk (ZCR 5)<br/>threats, likelihood, consequence,<br/>SL-T, countermeasures"] --> C{"Residual risk<br/>tolerable?"}
    C -- "No" --> A["Add countermeasures<br/>or prepare a risk acceptance"]
    A --> S5
    C -- "Yes" --> S6["6. Zone requirements (ZCR 6)"]
    D --> S6
    S6 --> S7["7. Management approval (ZCR 7)<br/>signed report, risk register"]
```

| Step | What happens | Sheet or file | Time |
|---|---|---|---|
| 0 Prepare | Management agrees the scales and the tolerable risk score | `3 Scales` | 1-2 weeks before |
| 1 Scope | Draw the line around what you assess; list assets | `1 Scope`, `2 Assets` | 2 hours |
| 2 Initial risk | Worst case per system group, before any controls | `4 Initial risk` | 2-3 hours |
| 3 Zones and conduits | Group assets into zones; list every link | `5a Zones`, `5b Conduits` | 3-4 hours |
| 4 Tolerable already? | Zones with a tolerable worst case are documented and skipped | `4`, `5a` | 30 minutes |
| 5 Detailed risk | Scenarios, scores before and after, SL-T, action plan | `6`-`9` | 1-2 days |
| 6 Requirements | Requirements per zone for projects and suppliers | Word: zone requirements | half a day |
| 7 Approval | Report, acceptance forms, company risk register | `10`, Word: report, acceptance form | 1 hour |

The full guide, with who must attend and what usually goes wrong, is in [`workshop/README.md`](workshop/README.md).

## Start in 5 steps (no coding)

```mermaid
flowchart LR
    A["Download the<br/>workbook"] --> B["Fill sheet 3<br/>with management"]
    B --> C["Run the workshop<br/>sheets 1 to 9"]
    C --> D["Check the<br/>dashboard (11)"]
    D --> E["Fill the Word report<br/>and get it signed"]
```

1. **Download.** Open [`templates/OT-Risk-Assessment-Workbook.xlsx`](templates/OT-Risk-Assessment-Workbook.xlsx) on GitHub and press the download button (top right of the file view). It works in Excel, LibreOffice and Google Sheets. Nothing to install. Do the same for the Word templates you need from [`templates/word/`](templates/word/).
2. **Agree the scales first.** Before the workshop, sit with the risk owner and fill sheet `3 Scales`: check the consequence words fit your facility (for example the SAR amounts) and set the **tolerable risk score** (the kit starts at 6). Everything else depends on it.
3. **Run the workshop.** Work through the sheets in order. **Yellow cells are for you to type in; grey cells calculate themselves.** Dropdowns stop typing mistakes. Print the workshop pack for the room.
4. **Read the dashboard.** Sheet `11 Dashboard` shows how many risks are critical, high, medium and low before and after your plan, two heat maps, the cost of the plan, and the SL-T and biggest gap of each zone.
5. **Write the report.** Copy the numbers into the Word management report (Arabic or English), add the zone drawing and the heat maps, fill a risk acceptance form for each risk that stays above the line, and take it to the risk owner for signature. Copy sheet `10 Risk register` into your company register.

Want to see the finished files before you start? Open the example below.

## See a finished example

[`examples/sample-water-plant/`](examples/sample-water-plant/) is a complete assessment of a **made-up** water treatment plant that serves 600,000 people, with a chlorine safety system and six unmanned reservoirs.

| Level | Today | After the plan |
|---|---:|---:|
| Critical | 1 | 0 |
| High | 11 | 0 |
| Medium | 3 | 12 |
| Low | 0 | 3 |

7 zones, 15 risk scenarios, 15 actions costing about SAR 3.03 million. After the plan, one risk (old Windows 7 operator screens the vendor will not let you patch until 2028) stays above the tolerable score, so it has a [signed-acceptance form](examples/sample-water-plant/risk-acceptance-RA-01-en.docx) with compensating controls and a review date.

![Heat maps before and after the action plan](examples/sample-water-plant/images/heatmaps-en.png)

The zones the team drew, with the final target security level of each:

```mermaid
flowchart TB
    INT["Internet (vendors)"] -- "C6 VPN + MFA" --> Z1
    Z0["Z0 Enterprise<br/>(outside scope)"] -- "C1" --> Z1["Z1 OT DMZ<br/>SL-T 3"]
    Z1 -- "C2" --> Z2["Z2 Supervisory<br/>SCADA, HMIs, EWS<br/>SL-T 3"]
    Z2 -- "C3" --> Z3["Z3 Treatment control<br/>SL-T 3"]
    Z2 -- "C4" --> Z4["Z4 Pumping control<br/>SL-T 2"]
    Z2 -- "C5 private cellular" --> Z6["Z6 Remote reservoirs<br/>SL-T 2"]
    Z3 -- "C7 read-only" --> Z5["Z5 Safety (SIS)<br/>SL-T 3, FR3 = 4"]
    Z7["Z7 Laboratory<br/>SL-T 1"] -- "C8" --> Z0
```

The management report as it comes out of the kit (Arabic, pages 1 and 2):

![Arabic management report, cover and summary](docs/images/report-ar.png)

All results on one page: [`examples/sample-water-plant/README.md`](examples/sample-water-plant/README.md).

## How risk and SL-T are worked out

```mermaid
flowchart LR
    L["Likelihood<br/>1-5"] --> R["Risk score<br/>= L x C<br/>(1-25)"]
    C1["Consequence per category<br/>safety, environment, service,<br/>financial, regulatory"] --> C["Consequence<br/>= worst category"]
    C --> R
    R --> LV["Level<br/>Low 1-4, Medium 5-9,<br/>High 10-16, Critical 17-25"]
    R --> T{"Score at or below<br/>tolerable?"}
    ATT["Attacker who could do it<br/>1 mistake ... 4 state-backed"] --> SLT["Suggested SL-T<br/>= attacker level,<br/>capped by consequence"]
    C --> SLT
```

- **Risk score** = likelihood (1-5) x consequence (1-5). The consequence is the **worst** of five categories, so a scenario that harms people is never hidden by a small financial cost.
- **Before and after.** "Before" assumes none of the new countermeasures exist. "After" is once the action plan is done. Existing controls you already trust are part of "before".
- **Tolerable risk** is one number management sets in step 0. Above it, a risk must be lowered or accepted in writing.
- **Suggested SL-T** is the attacker level (1 = mistakes, 2 = simple attacker, 3 = skilled attacker who knows OT, 4 = state-backed), capped by the consequence (consequence 1-2 caps at 1, 3 at 2, 4 at 3, 5 at 4). This rule is **this kit's starting point for the discussion**, not a rule of IEC 62443. The team writes the final value and the reason, then sets each of the seven foundational requirements (FR1-FR7) separately.

The reasons behind every rule, and how to change the scales, are in [`docs/method.md`](docs/method.md). Try it on one scenario in the [calculator](web/index.html) (download the file and open it in any browser).

## Link to NCA OTCC

The kit gives evidence for the OTCC risk management subdomain (1-3) and the zone design controls:

| OTCC | What it asks (paraphrase) | Where in this kit |
|---|---|---|
| 1-3-1 | A risk management method for OT and regular assessments | The whole kit |
| 1-3-1-1 | Join cyber risk with process safety risk | Step 0 and 2, safety scale, safety engineer in the team |
| 1-3-1-2 | Assess periodically and after changes | Next-review date; re-assessment triggers |
| 1-3-1-3 | Put OT risks in the company risk register | Sheet `10 Risk register` |
| 1-3-1-4 | Give each facility a level | Facility level on `1 Scope` |
| 1-3-1-6, 1-3-1-7 | Approve exceptions and compensating controls | Risk acceptance form |
| 2-4-1-1, 2-4-1-3, 2-4-1-6 | Segment OT, separate safety systems, limit links between zones | Zones and conduits |

Full table on sheet `13 OTCC` and in [`docs/catalog.md`](docs/catalog.md). Control titles are paraphrased; read the [official NCA OTCC](https://nca.gov.sa/en/regulatory-documents/controls-list/otcc/). Pairs well with [otcc-mapping](https://github.com/abbashuss95/otcc-mapping) and [otcc-assessment-kit](https://github.com/abbashuss95/otcc-assessment-kit).

## Screenshots

All pictures are made from the example files by `tools/make_images.py`.

**Sheet 0, the steps and what each one produces:**

![Start sheet](docs/images/workbook-start.png)

**Sheet 3, scales agreed with management (likelihood, five consequence categories, risk matrix, SL table):**

![Scales sheet](docs/images/workbook-scales.png)

**Sheet 4, initial risk (the lab zone is tolerable and skips the detailed assessment):**

![Initial risk sheet](docs/images/workbook-initial-risk.png)

**Sheet 5a, zones with their initial risk, number of risks and final SL-T:**

![Zones sheet](docs/images/workbook-zones.png)

**Sheet 8, SL-T per foundational requirement, today's level and the gap:**

![SL-T sheet](docs/images/workbook-slt.png)

**Sheet 9, action plan:**

![Actions sheet](docs/images/workbook-actions.png)

**Sheet 11, dashboard:**

![Dashboard sheet](docs/images/workbook-dashboard.png)

**English management report, summary and results:**

![English management report](docs/images/report-en.png)

**Risk acceptance form (Arabic) and zone requirements (English):**

![Risk acceptance form](docs/images/risk-acceptance-ar.png)

![Zone requirements](docs/images/zone-requirements-en.png)

**Workshop pack (Arabic) and the calculator (desktop and phone):**

![Workshop pack](docs/images/workshop-pack-ar.png)

![Calculator on a desktop](docs/images/calculator-en.png)

<img src="docs/images/calculator-ar-mobile.png" alt="Calculator on a phone, in Arabic" width="300">

## Questions people ask

**Do I need the IEC 62443 standards?**
To run the workshop, no: the kit explains each step. To claim conformance, or to read the exact requirement behind an SR number, yes. Buy IEC 62443-3-2 and 62443-3-3 from IEC or ISA.

**Is this an official NCA template?**
No. It helps you produce evidence for OTCC risk management controls, but the NCA does not prescribe a format. Your auditor decides what is enough.

**Who should be in the room?**
At least operations, a control or SCADA engineer, a process safety engineer, a network engineer and someone from cybersecurity. The risk owner should join the close and the approval. See [`workshop/README.md`](workshop/README.md).

**Our site is small. Two days is too long.**
Use the one-day version in the workshop guide: group assets more, use the 15 threat scenarios as they are, and assess only the zones above the tolerable level.

**Can I change the scales or the SL-T rule?**
Yes. Change the words and amounts on sheet `3 Scales`, the tolerable score, and the SL-T caps (yellow cells). Agree the change with management first and note it in the report.

**The Arabic text shows as boxes or in the wrong order.**
Use a recent Excel or LibreOffice and a font with Arabic letters (Arial, Calibri, Noto Sans Arabic). In Google Sheets, set the sheet direction to right-to-left for Arabic-only sheets if you prefer.

**Are the example numbers real?**
No. The plant, its findings and the costs are invented.

**Is it safe to share our filled workbook?**
No. A filled workbook describes how to attack your plant. Classify it as confidential and share it only with the team.

## For maintainers

Everything people download is already built. If you change the data or the builders:

```bash
pip install -r tools/requirements.txt
python tools/build.py          # templates, calculator, docs/catalog.md
python tools/make_example.py   # the finished example
python tools/make_images.py    # screenshots; needs LibreOffice, pdftoppm and an Arabic font
pytest -q
```

Details, data rules and how CI checks the formulas with LibreOffice: [`docs/for-maintainers.md`](docs/for-maintainers.md).

## Licence

- Content (workbook, templates, guides, data): [CC BY 4.0](LICENSE-CONTENT). Free to use, change and share, also at work, if you credit "ot-risk-assessment-ksa by Abbas Alhamed".
- Code in `tools/`, `tests/` and `web/`: [MIT](LICENSE).
- Not covered: IEC 62443 (ISA/IEC) and the NCA OTCC text and identifiers, which belong to their publishers.
