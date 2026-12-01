# Priority 1 — independent fictional UAT and scoring calibration

Candidate: v0.10.5 application + v0.10.6 acceptance tooling. **The following are human acceptance tasks, not already completed tests.** No real evidence, shared credentials, production access or names in GitHub. Priority 2 remains paused.

## Assessor calibration (1.7 / 4.3)

Two distinct human assessors each open PRIORITY1-BLIND-ASSESSOR.html locally. It is an offline standalone form and contains all 28 fictional criterion cases, sources and canonical anchor descriptions, not AI outputs or expected scores. Use different private pseudonyms, review independently, optionally export/restore draft, and export completed JSON. Never commit filled records. The owner retains records privately and compares them locally using priority1_calibration.py with the two JSON paths. The comparator rejects incomplete, same-pseudonym and mismatched-case records; reports condition agreement, scored coverage, exact/within-one anchor agreement, mean absolute difference, source differences and missing/withheld disagreements. It does not approve scores. The seven-dimension calibration workbook remains arithmetic-only; Atlas 1.855 exact versus workbook 1.85 requires an explicit rounding decision before production. No N/A, threshold or risk-cap assumptions are introduced.

Review every disagreement with a third independent reviewer or owner, confirm exact citations and anchor semantics, reconcile with the approved methodology, record disposition and any unresolved gaps. Do not use numerical agreement alone as acceptance. Real-world calibration remains a separate gate; do not introduce real client material in this UAT.

## Independent usability (4.6)

Use start-dashboard-uat.command for a temporary fictional session or start-priority1-cohort.command for new dedicated persistent fictional slots; two separate testers may run on their own machines or separately on the owner workstation. Do not enable external network access yet. Testers should execute independently without coaching; document observed results. Use the provided fictional evidence pack only. Run build_priority1_uat_files.py to generate the ready-to-upload directory (already created on the owner Mac). The manifest identifies expected accept/refuse cases.

| ID | Scenario | Acceptance observation |
|---|---|---|
| P1-U01 | First sign-in with a wrong password, then correct credentials | Inline recovery; no lost state; workspace shows local readiness and temporary/persistent mode |
| P1-U02 | Use evidence guide; bulk upload a text file and unsupported/oversized mock file | Optional guide; clear limits; failed item can be removed/retried; accepted items retained |
| P1-U03 | Upload a fictional scanned PDF, view original page and OCR passage | Correct source locator; transcription uncertainty visible; no automatic verification |
| P1-U04 | Review three files using next/previous/skip; flag an unmatched source | Progress and flags preserved; suggestion distinct from approval |
| P1-U05 | Generate draft without interviews | Provisional score, coverage, withhold reasons; full canonical not produced for incomplete criteria |
| P1-U06 | Enter stakeholder answer or Unknown; navigate dimensions | Progress, contextual evidence, and clear next action without invented responses |
| P1-U07 | Pause scoring after a dimension; retry remaining dimensions | Completed candidates persist during the session; no claim of instantaneous cancellation |
| P1-U08 | Review source, rationale and anchor, withhold conflicting or missing evidence | Human controls remain explicit; no score forced for insufficient evidence |
| P1-U09 | Edit owner/action/output, update interview, reopen action plan, export CSV/PDF | Human edits retained with reconfirmation; report provisional; current filters respected |
| P1-U10 | Restart dedicated persistent local slot | Saved fictional evidence and action edits recovered, session renewed |
| P1-U11 | Keyboard-only, 200% text zoom and mobile 390px | Tab flow, visible focus, no hidden primary action; dialog closes with Escape |
| P1-U12 | Use actual screen reader (VoiceOver or equivalent) with keyboard | Labels, heading hierarchy, status messages, dialog focus, actionable control names and score explanations understood |

For each scenario use PASS / FAIL / NOT RUN with observed evidence, impact, severity, issue identifier, remediation/retest. Record completion privately in PRIORITY1-HUMAN-UAT-RECORD.json (template); do not publish named participant records. Owner verifies independent participation, closes applicable material issues, and expressly accepts the fictional UAT gate. Formal independent accessibility certification is not inferred from scripted checks. Do not progress Priority 2 until all three Priority 1 task closures have actual acceptance evidence.

## Current blockers

Independent human assessors, independent UAT testers and real-world calibration evidence are not supplied. Scripted technical tests and repeated model runs do not establish human agreement, semantic accuracy, or real-client acceptance. The task remains open until the required evidence is received and accepted.
