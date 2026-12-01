# Priority 1 acceptance status — 1 December 2026

**Application baseline:** v0.10.5 (28b7164). **Acceptance preparation:** v0.10.6. No production or public application deployment. Priority 2 remains on hold.

| Task | Engineering evidence completed | Remaining acceptance | Status |
|---|---|---|---|
| 1.7 Pilot calibration | Pinned all-28 blind pack and standalone offline review form; comparison tool and refusal checks; original three workbook fixtures independently verified against source workbook digest | Two distinct human assessor records, source/anchor reconciliation and accepted dispositions; real-world calibration separately authorised | In progress |
| 4.3 Scoring and calibration testing | 19 targeted tests passed; 252 criterion withholding subcases; independent Decimal arithmetic oracle for canonical plus 4 persona lenses; existing actual local AI evidence-only 28-document benchmark passed at v0.10.5 | Human semantic accuracy/consistency judgement, rounding/risk-cap/N/A decisions, independent calibration acceptance | In progress |
| 4.6 UAT | Blind form test, real OCR and source preview, recovery, partial and complete scripted scoring, keyboard and mobile reflow; complete scenario/record templates | Independent users, actual screen-reader review, issue resolution/retest and owner acceptance | In progress |

## Engineering evidence

- Original calibration workbook digest matches pinned fixture. Northstar 4.110, Aurora 3.090, Atlas 1.855 exact (workbook summary 1.85); do not assume a rounding rule.
- 28 individually tested criteria x 9 gate cases (= 252 assertions of withheld complete draft), plus all five weighted lenses and comparator outcomes. Scripted anchors are arithmetic fixtures, not human assessments.
- 19 targeted scoring/calibration regression tests passed; PRIORITY1-CALIBRATION-REGRESSION.txt.
- Browser scenarios: offline form incomplete export rejection, all-28 scripted responses and restore; evidence real local OCR/PDF, compact plan, edits and CSV; scripted recovery and partial/full reviewed scoring; keyboard test initially timed out on pointer activation, then passed on explicit keyboard Space activation. No claim of VoiceOver or formal WCAG certification.
- Existing v0.10.5 live model benchmark: 26/28 candidate criteria, 94.5% covered canonical weight, full canonical and reviewed results withheld. This is not validation of semantic correctness.
- Completed two actual local GPT-OSS 20B repeatability passes across all 28 criteria. Run 1: 27/28 (97.5% canonical weight). Run 2: 26/28 (94.5% canonical weight). All 26 jointly scored criteria agreed exactly; one withholding disagreement (Q28) requires human source/anchor reconciliation. Both passes retained production lock and no reviewed score. Repeatability is not semantic accuracy or human calibration. See PRIORITY1-MODEL-REPEATABILITY.json.
- Dedicated fictional UAT inputs generated and tested: five accepted, two refused; local two-slot restart recovery passed again.

## Handoff

Open PRIORITY1-BLIND-ASSESSOR.html separately for each assessor. Completed records stay private. See PRIORITY1-HUMAN-UAT.md and blank PRIORITY1-HUMAN-UAT-RECORD.json. Run comparison locally with two privately held JSON records. The owner must review unresolved differences and accept documented independent UAT. No Priority 2 work authorised until all three Priority 1 tasks have actual acceptance evidence.
