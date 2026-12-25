# The method in plain words

[بالعربي](method.ar.md)

This page explains each rule in the workbook and why it is there, so you can defend the result in front of management or an auditor, and change a rule knowingly.

## The process

The workbook follows the order of the IEC 62443-3-2 risk assessment process. The standard numbers its requirements ZCR 1 to ZCR 7; this kit adds a step 0 to prepare. The kit describes the steps in its own words. For the exact requirements, read the standard.

| Kit step | IEC 62443-3-2 | In one sentence |
|---|---|---|
| 0 | - | Agree the team, the scales and the tolerable risk before you start |
| 1 | ZCR 1 | Define the system under consideration and everything that crosses its boundary |
| 2 | ZCR 2 | Find the worst case of each system before counting any controls |
| 3 | ZCR 3 | Group assets into zones and list conduits between them |
| 4 | ZCR 4 | Stop early for zones whose worst case is already tolerable |
| 5 | ZCR 5 | Detailed risk: threats, weaknesses, consequence, likelihood, SL-T, countermeasures, residual risk |
| 6 | ZCR 6 | Write the cybersecurity requirements, assumptions and limits for each zone |
| 7 | ZCR 7 | Get the asset owner's approval |

## Risk score

**Risk = likelihood x consequence**, each from 1 to 5, so 1 to 25.

- A 5x5 matrix is the most common scale in Saudi risk registers, so the result fits into the company register (OTCC 1-3-1-3) without conversion.
- **Consequence is the worst of five categories**: health and safety, environment, production or service, financial, regulatory and reputation. Taking the worst, not the average, stops a safety outcome from being diluted by a low financial cost. Safety comes first because OTCC 1-3-1-1 asks you to join cyber risk with process safety.
- **Likelihood** uses plain time words (rare: not in 10+ years; almost certain: within months or already seen here). Engineers find these easier to agree on than percentages.

| Score | Level |
|---|---|
| 1-4 | Low |
| 5-9 | Medium |
| 10-16 | High |
| 17-25 | Critical (only 20 and 25 are possible) |

## Before and after

- **Before** (unmitigated): what the risk is if none of the *new* countermeasures existed. Controls you already have and trust (for example a hard-wired trip) are part of "before"; write them in the "existing controls" column.
- **After** (residual): once the action plan is done. Usually the likelihood drops. The consequence drops only when a countermeasure limits the damage, for example a practised manual fallback or offline backups that shorten an outage.

## Tolerable risk

One number on sheet `3 Scales`, set by management in step 0. A risk with a score above it must be lowered or formally accepted with a signed form (OTCC 1-3-1-6 and 1-3-1-7). The kit's default is **6**: all low risks and the lowest medium ones are tolerable. Pick lower for facilities where failures hurt many people.

## Security levels (SL)

An SL describes **how strong an attacker** a zone or conduit must resist:

| SL | Protects against |
|---|---|
| 0 | Nothing special |
| 1 | Mistakes and casual misuse |
| 2 | A deliberate attacker with simple tools and general IT skills |
| 3 | A skilled attacker who knows OT and has good tools and real motivation (for example a criminal group) |
| 4 | An attacker with large resources and deep OT knowledge (for example a state-backed group) |

- **SL-T** (target): what the zone needs. Decided in this workshop.
- **SL-A** (achieved): what the zone has today. Estimated in the workshop, measured later by audit or test.
- **SL-C** (capability): what a product can reach if configured well. Comes from the supplier (IEC 62443-4-2).

SL is set separately for each of the seven **foundational requirements** (FR): FR1 identification and authentication, FR2 use control, FR3 system integrity, FR4 data confidentiality, FR5 restricted data flow, FR6 timely response to events, FR7 resource availability. A control zone often needs high FR3 and FR7 and low FR4.

## Suggested SL-T

IEC 62443-3-2 asks you to set an SL-T for each zone and conduit but leaves the method to you. This kit suggests a starting value:

**Suggested SL-T = the attacker level of the scenario, capped by its consequence.**

| Consequence | Highest suggested SL-T |
|---|---|
| 1 Negligible, 2 Minor | 1 |
| 3 Moderate | 2 |
| 4 Major | 3 |
| 5 Catastrophic | 4 |

The reasoning: the SL definitions are written in terms of attackers, so the attacker you expect is the natural answer; but it is not worth defending against a state-backed group a system whose worst case is minor. The zone's suggestion is the highest of its scenarios.

This is **this kit's rule**, not part of the standard. The team writes the final value and the reason. Typical reasons to change it:

- **Raise** when an attacker who reaches a neighbouring zone can reach this one too (the example's pumping zone).
- **Lower** when independent protection that no network can touch limits the outcome, for example mechanical relief valves (the example's safety zone, with FR3 kept at 4).

A **conduit** usually takes the highest SL-T of the two zones it connects. The workbook marks a conduit red when its SL-T is lower.

## Countermeasures

Sheet `12 Countermeasures` has 22 common countermeasures, each linked to an FR, the IEC 62443-3-3 system requirement numbers (SR) it relates to, and an OTCC control. The SR numbers are identifiers only; the requirement text is in the standard. Add your own rows.

## Changing the method

You can change the words, amounts, tolerable score and SL-T caps (yellow cells on sheet `3`). Agree changes with management, note them in the report, and keep them the same between assessments so results stay comparable year to year.

## What this method does not do

- It does not give a quantitative (money-per-year) risk figure.
- It does not replace a penetration test or a vulnerability scan; it uses their results.
- It does not certify anything. Conformance to IEC 62443 or OTCC compliance is judged by an assessor.
