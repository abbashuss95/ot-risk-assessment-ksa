# Facilitator guide / دليل الميسّر

[بالعربي](README.ar.md)

How to run the OT risk assessment workshop with the workbook, step by step. You need no coding and no earlier risk workshop experience. Print the [workshop pack](../templates/word/en/workshop-pack.docx) (agenda, attendance, checklist) for the room.

## Who must be in the room

| Role | Why they are needed | Must attend |
|---|---|---|
| Facilitator | Runs the steps, keeps time, writes in the workbook | All |
| Operations supervisor | Knows what really happens on shift and what manual fallback exists | All |
| Control or SCADA engineer | Knows the controllers, HMIs, engineering access and vendor links | All |
| Process safety engineer | Brings the HAZOP / PHA results and judges safety consequences (OTCC 1-3-1-1) | Steps 2 and 5 |
| Network engineer | Knows firewalls, switches, remote links | Steps 1, 3 and 5 |
| Cybersecurity (IT security or SOC) | Brings threat information, vulnerability scans and monitoring | Steps 3 and 5 |
| Risk owner (facility manager) | Agrees the scales; signs the result | Step 0, the close, step 7 |

Six to eight people is ideal. More than ten slows every decision.

## Before the workshop (step 0)

1. **Agree the scales with the risk owner.** Open sheet `3 Scales`. Read the five consequence categories and change the words so they fit your facility. A water utility talks about districts without water; a gas plant talks about export volume. Change the SAR amounts to fit your size.
2. **Set the tolerable risk score.** This one number decides which risks need action. The kit starts at 6 (low risks and the lowest medium ones). A critical national facility may choose 4; a small site may choose 8. Write the decision and the date.
3. **Collect the inputs:** the network drawing, the asset inventory, firewall rules, the last audit or vulnerability scan, and the process safety studies.
4. **Copy the workbook** and rename it for the facility, for example `OT-Risk-Assessment-PlantA-2027.xlsx`. Fill sheet `1 Scope` as far as you can.

## Step 1: scope (ZCR 1)

**Goal:** a clear line around what you assess.

- Put the network drawing on the screen. Draw the line with the team.
- List what is **inside** and what is **outside** on sheet `1 Scope`. Write the reason for anything left out.
- Every connection that crosses the line will become a conduit in step 3. Mark them on the drawing now.
- On sheet `2 Assets`, list assets. Group identical devices ("6 reservoir RTUs") so the list stays short. You will add the zone column in step 3.

**Common mistakes:** leaving out vendor remote access, cellular links or laptops that connect "only sometimes". These are often the easiest way in.

## Step 2: initial risk (ZCR 2)

**Goal:** know the worst case of each system before any controls.

- On sheet `4 Initial risk`, add one row per system group (you can use the draft zones).
- Ask: "If an attacker fully controlled this, what is the worst that could happen?" Score each of the five categories 0-5. Ask the safety engineer to use the HAZOP / PHA results.
- **Assumed likelihood:** if you have no better information, use 4. Attackers target critical infrastructure, so "rare" is not a safe assumption at this stage.
- The sheet shows the initial risk and whether it is already tolerable.

**Tip:** do not argue about controls here. That is step 5.

## Step 3: zones and conduits (ZCR 3)

**Goal:** group assets that need the same protection, and list every link between groups.

Rules of thumb:

1. Keep the **safety system (SIS)** in its own zone. Always (OTCC 2-4-1-3).
2. Keep corporate IT out of OT. Put anything shared (historian copy, patch server, jump host) in an **OT DMZ**.
3. Split by **purpose and consequence**: treatment and pumping, or production and utilities, become separate zones when their worst case differs.
4. **Remote sites** and **wireless** links are usually their own zone.
5. Do not make too many zones. Five to ten is normal for one plant.

Fill sheet `5a Zones`, then sheet `5b Conduits`: one row per link, with the **only** traffic allowed. Anything not listed should be blocked. Go back to sheet `2 Assets` and fill the zone column.

## Step 4: already tolerable? (ZCR 4)

Sheet `5a Zones` shows "Detailed assessment? No" for zones whose worst case is within the tolerable score. Document them and move on. In the example, only the laboratory zone is skipped.

## Step 5: detailed risk and SL-T (ZCR 5)

**Goal:** for each remaining zone, realistic scenarios, scores, a target security level and the actions.

Work **one zone at a time, the most critical first**. For each zone:

1. **Pick scenarios** from sheet `6 Threats` and adapt them. Write each as a short story: who, how, what happens. Three to six scenarios per zone is enough.
2. **Write the weakness** the scenario uses (for example "no PLC password").
3. **Score the consequence** in the five categories, and the **likelihood before** (as if none of the new countermeasures existed; controls you already trust count).
4. **Pick the attacker** who could realistically do it (1-4). The sheet suggests an SL-T.
5. **Choose countermeasures** from sheet `12 Countermeasures` (write their IDs), then score the **likelihood after** and, if it changes, the **consequence after**.
6. If the risk after is still **not tolerable**, add countermeasures or note that it needs a risk acceptance form.

Then, on sheet `8 SL-T`:

- Each zone shows the **suggested SL-T** (the highest from its scenarios). Write the **final SL-T** and a reason if you change it. In the example the team raised the pumping zone (attackers who reach supervisory can reach the pumps) and lowered the safety zone (hard-wired trips stay independent) but kept FR3 integrity at 4.
- The seven FR columns copy the final value. Change any FR that needs more or less (for example FR4 confidentiality is often lower in control zones).
- Estimate today's level (**SL-A**) per FR. The gap tells you where the work is.
- Set each conduit's SL-T on sheet `5b`. A conduit is red when it is lower than a zone it connects.

Last, group countermeasures into projects on sheet `9 Actions` with an owner, date and rough cost.

**Ground rules for scoring:** score the risk, not the people; write a reason next to every number; when the room disagrees by one point, take the higher score and move on; park long debates in a list and come back at the end.

## Step 6: zone requirements (ZCR 6)

Fill the [zone requirements](../templates/word/en/zone-requirements.docx) document for each zone: purpose, assets, SL-T per FR, required countermeasures, allowed conduit traffic, and assumptions the operator must keep. Give it to projects, integrators and suppliers. New devices should reach the zone's SL-T (ask for IEC 62443-4-2 or an SL-C statement).

## Step 7: approval (ZCR 7)

1. Fill the [management report](../templates/word/en/management-report.docx) ([Arabic](../templates/word/ar/management-report.docx)). Copy numbers from sheet `11 Dashboard`, add the zone drawing and the heat maps.
2. Fill a [risk acceptance form](../templates/word/en/risk-acceptance-form.docx) for each risk still above the tolerable score: why it cannot be lowered now, compensating controls, valid-until and review dates (OTCC 1-3-1-6, 1-3-1-7).
3. Book a one-hour meeting with the risk owner. Ask for the four decisions on page 2 of the report.
4. Copy sheet `10 Risk register` into the company risk register (OTCC 1-3-1-3).
5. Set the next review date: at least yearly, and after any big change, incident or new threat (OTCC 1-3-1-2).

## One-day version for small sites

| Time | What |
|---|---|
| 08:00 | Scales and tolerable score already agreed; confirm in 15 minutes |
| 08:15 | Scope and a short asset list (groups only) |
| 09:30 | Initial risk and zones together, using the rules of thumb |
| 11:00 | Detailed risk only for zones above the tolerable score; use the threat list as is |
| 13:30 | SL-T per zone (final value only; FR detail later) |
| 14:30 | Action plan; risks to accept |
| 15:30 | Close |

## After the workshop

- Send the draft report within a week, while people remember.
- Classify the workbook and reports as **confidential**: they describe how to attack the facility.
- Track the actions on sheet `9` and update the status at each review.
