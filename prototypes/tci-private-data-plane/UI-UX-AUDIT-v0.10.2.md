# ANLAQ TCI™ — UI/UX audit v0.10.2

**30 November 2026 | UAT-only | Audit, not implementation**

## Executive verdict

**Technically functional for fictional UAT, not ready for broad independent UAT.** The strongest design is the evidence document reader on desktop. The biggest usability problem is not colour or layout polish: the platform exposes the assessment engine as a series of forms, rather than guiding an executive assessor to an evidence-led decision and a prioritised, usable action plan. Preserve ANLAQ navy, gold, warm neutral surfaces and editorial headings; simplify the workflow and information hierarchy.

Audit scope: current v0.10.2 HTML/CSS/JS, temporary fictional workspace in Chrome at 1440×900, 768×1024 and 390×844; login, empty dashboard, recommended evidence, three-file batch (two relevant, one unrelated), document reader, interview, scoring with AI controls enabled (no model inference in this audit), action plan and summary. 12 screenshots; browser reported zero uncaught page errors. No real evidence, no public deployment, no live vault changes. This is an expert inspection, not research with actual users; no screen-reader, full keyboard, print/export content, performance load, actual OCR image review or concurrent AI run was accepted in this audit. Existing service tests do not establish UX quality.

## Rubric

| Technical dimension | /4 | Basis |
|---|---:|---|
| Accessibility | 2 | Labels and native controls present; login feedback hidden, focus contrast, navigation focus and modal ergonomics gaps |
| Performance | 3 | Lightweight vanilla application; no page errors; pathological plan DOM and repeated rendering; no formal performance measurement |
| Responsive | 2 | No page horizontal overflow at sampled sizes; serious mobile wizard compression and action visibility |
| Theming | 2 | Coherent palette but hardcoded repeated colours and spacing, no documented tokens |
| Implementation integrity | 2 | Evidence-specific workflow exists; state changes, output distinction and information density need repair |
| **Total** | **11/20** | **Acceptable prototype; significant work before wider UAT** |

UX expert judgement (1–5): first-run clarity 3, task flow 2, status/recovery 2, evidence trust 3, decision usefulness 2, visual identity 4, accessibility/reflow 2, repeated-use efficiency 2. Total 20/40; qualitative, not a validated user-study score.

## Priority findings and recommendations

P0 = blocks a task; P1 = major before wider UAT; P2 = meaningful next improvement; P3 = finish. Source references are v0.10.2 dashboard.html (minified template lines), dashboard.css and dashboard.js.

| ID | Severity | Surface / evidence | Impact and recommended change |
|---|---|---|---|
| U01 | P1 | Login, HTML login and status inside hidden #work; JS 15 | Login failure writes to hidden status region. Add inline error adjacent to form, focus it, keep username and make retry clear. Verify invalid login then successful retry. Code-confirmed, not separately replayed. |
| U02 | P1 | Dashboard 02; JS 44–48 | Empty dashboard mostly zeros and 7 unassessed rows; four competing CTAs. Lead with “Start assessment” or “Continue assessment”, next incomplete step and 0/28 mapped criteria; keep example as tertiary. After evidence, show coverage, draft state, top two decisions and 3 actions. |
| U03 | P1 | Evidence 03, 2037px tall; 06 mobile 4175px (after 3 docs) | Guidance dominates; drag/drop is below fold. Retain nonmandatory 32 categories and five format groups, but show compact recommended checklist and prominent drop zone side by side desktop / immediately after overview mobile. Collapse limits into visible concise limits + disclosure. |
| U04 | P1 | Evidence batch, JS 18–23 | Outcomes appear after sequential processing; limited per-file control/recovery, no preflight list or individually retry rejected files. Add selectable queue with name/size, duplicate/unsupported/oversize warnings, remove/retry, stages (uploaded, extracting/OCR, mapped, needs attention), accepted/rejected counts. Keep partial successes and avoid re-uploading accepted files. |
| U05 | P1 | Wizard 04 vs 05; CSS wizard-head/wizard-body/mobile | At 390px filename “strategy.txt” breaks into four lines because two large header buttons consume width; next/skip absent from first viewport. On mobile use full-width filename & metadata, action menu or second row and fixed/sticky bottom prev/next within dialog; show document first, mapping optionally expandable. |
| U06 | P1 | Wizard 04; OCR source UI, HTML wizard | Extracted text is not original layout; download-only original comparison introduces context switching. Preserve provenance; add local side-by-side original image/PDF page and extracted quote where technically supported, page/line link, OCR warning only where applicable, explicit “verified against original” gate; never conflate viewed/mapped/verified. Provide accessible source links and fallback download. |
| U07 | P1 | Wizard detail, JS 20/33 | “Mapped by platform” candidate counts look authoritative; unrelated doc can be viewed without meaningful mapping. Show statuses “suggested”, “not mapped yet”, “confirmed for review”, “OCR check required”; explain reasons for candidate match and let assessor flag incorrect relevance (do not require manual mapping). |
| U08 | P1 | Interviews 07; JS 26 | Long full-width question text and free text only; no 1/7 dimension progress, unanswered/unknown tracking or question cues. Use compact dimension stepper (4 questions each), clear answered/unknown/skipped, one explicit Unknown button; show relevant extracted evidence and suggested clarification questions separately from human answers. Keep original canonical questions intact; draft evidence scoring may precede interview. |
| U09 | P1 | Scoring 08; JS 33,36 | Generate score CTA is only accessible through interviews, while evidence-only provisional scoring is allowed. Make a direct “Generate draft score” after upload and persistent “Scoring” navigation item; require interviews and reviewer gates only where methodology requires. Explain score vs coverage and partial vs complete reviewed separately, not only in long text. |
| U10 | P1 | Scoring, JS 36 | Progress by 7 dimensions exists, but no explicit cancel/retry/resume of failed dimension or health indicator. Provide local AI readiness, per-dimension queue and outcome, elapsed time (not fake ETA), retry failed/withheld dimensions, preserve completed candidate anchors and show causes. Do not indicate canonical score if methodology gates unmet. |
| U11 | P1 | Score review JS 33 | Every criterion potentially has nested details, full anchor descriptions, full SHA strings and multiple checkboxes. Default to “needs review” list sorted by materiality with evidence/rationale/anchor/gates in focused inspector. Keep full hashes in expandable provenance. Show reviewer checklist, conflict status and missing operating evidence explicitly. |
| U12 | P1 | Action plan 09, JS 50 | 28 task cards generated from sparse evidence; measured page height 19,938px at desktop. Tasks begin with criterion metadata and multiple muted paragraphs before editable action. Lead with actionable verb, specific deliverable, suggested accountable owner, horizon, priority and completion evidence. Default top 3–5 actions plus 30/90/180 tabs; show all 28 in filterable compact table/list with side inspector, dependencies and clear distinction evidence collection versus verified improvement. |
| U13 | P1 | Action edits, JS 10,26,33,50,61 | invalidate() clears state.edits on evidence/interview/review changes, including after previous human action edits. This is a code-confirmed data-preservation risk, not replayed. Store modifications by stable task ID and retain across recomputation; mark source-stale, offer compare/reconcile before replacing edits; warn if change affects edited plan. |
| U14 | P1 | Saving / navigation, JS 12,16,62–63 | Save before navigation and manual save exist but no visible unsaved/saving/saved timestamp; sign-out reloads in finally even if save fails. Add explicit save state and error recovery, confirm leaving with unsaved changes, preserve work; show persistent vs temporary workspace accurately. |
| U15 | P2 | Summary 10–12 and HTML step5; JS 51–52 | Duplicate titles and editing controls ahead of insight; mobile 5,293px. Distinguish report settings from read-only executive brief. Lead with score state + coverage, key decision, strengths/risks and 3 priority deliverables; include seven-dimension table/chart with text equivalents and optional target separate; export labelled provisional with exact snapshot/lens/version. |
| U16 | P1 | Accessibility mobile and CSS | Measured mobile nav 38px high; save/sign out 34px. Aim 44px touch controls (design target, not claim of automatic WCAG failure); gold #c6a15b on white contrast 2.43:1, weak focus indicator on light backgrounds; use dark focus ring with gold secondary accent. Text #66717d on white 4.97:1 and warm background 4.69:1; side light text on navy 11.32:1, pass ordinary contrast checks. Add route-focus heading, skip link, progress/status announcements and keyboard tests. |
| U17 | P2 | Global sticky #status, screenshots 08–10 | Old “Evidence mapped. Continue to interviews” persists on plan and summary and covers lower content. Use inline contextual feedback and dismissible transient success; errors persist until resolved. Reserve space for progress, avoid overlays hiding controls. |
| U18 | P2 | Theme, CSS | Repeated explicit navy/cream/borders, Inter name with system fallback, 5–10px varied radii; hierarchical distinction mostly by cards. Set documented semantic tokens for text, status, surfaces, accents, spacing, controls and focus; retain brand serif for executive summaries, use legible locally available sans for work surfaces and tabular numerals. Use list/inspector instead of repeated boxed forms. |
| U19 | P2 | Personas everywhere, JS 54 | Persona lens shows on Evidence and interviews but only updates dashboard/summary. Move to decision/report views, explain canonical weights remain unchanged and lens meaning. |
| U20 | P2 | Local UAT environment | User cannot see whether model/OCR/database are available or whether persistence is enabled without leaving dashboard. Add compact assessment-level environment indicator (local AI ready/queued/unavailable, OCR installed English, local encrypted slot, autosave), details in settings. Do not show secrets or other tester data. |

Count: 0 P0, 15 P1, 5 P2, 0 P3. P1 issues are important release gates, not claims that all user tasks are impossible.

## Mechanical detector verification

29 raw warnings: 15 cramped padding, 3 numbered labels, 2 uppercase, 2 shadow, 2 side-tab, 1 each gray-on-colour/font/kicker/cream/dark glow. These are design heuristics, not 29 actual defects. Gray on navy passes measured 11.32:1; warm cream and navy/gold are purposeful brand identity; numbered evidence stages and small uppercase captions support orientation, not long prose; desktop panels have 24px padding so blanket cramped-padding warning is not accepted. Mobile wizard compression, persistent all-caps labels, uniform panel grammar and fallback type merit specific changes. No invented compliance certification.

## Proposed product flow

1. **Start / resume assessment** — named assessment, one dominant next action, 7-dimension progress, draft/review state.
2. **Evidence** — brief optional guide + drag/drop on first screen; validate and process queue; automatically map; review documents with original/source excerpt, confidence and exceptions. Remain optional per document type.
3. **Draft score** — AI-generated provisional estimate when evidence mapped, evidence coverage/weights, reasons/withholds. No score for unassessed criteria and no final score if gate incomplete.
4. **Stakeholder input** — compact question stepper, human input or explicit Unknown, context from mapped evidence, progress/resume. Recalculate draft as needed.
5. **Review & approve** — material discrepancies/low evidence/required operating confirmation first; explicit human reviewer gates and audit trail.
6. **Action plan / executive summary** — top actions by impact/horizon, list/table and edit inspector; prioritise verification until evidence supports remediation; share provisional report/snapshot, never label it final without authorized approval.

## Proposed release plan (UAT only)

| Release | Scope | Acceptance criteria |
|---|---|---|
| v0.10.3 usability foundations | U01, U03–05, U09, U14, U16–17, U20 | Wrong login visible; dropzone in first viewport; per-file states/retry; wizard readable/next accessible 390px; direct draft CTA; saving state and preserved unsaved input; keyboard focus; model/OCR readiness and storage status |
| v0.10.4 assessor workflow | U06–08, U10–11, U13 | Source comparison from original/locator; clear suggested vs verified statuses; 7/28 interview progress; interrupt/retry partial draft; human edits retained and stale marked; unchanged approval rules |
| v0.10.5 decision outputs | U02, U12, U15, U18–19 | Dashboard shows one next action; action list/inspector with top 3–5, measurable completion and evidence references; no 20kpx scroll; outputs labeled partial/reviewed and lens/source provenance correct; local brand tokens |
| v0.10.6 controlled UAT acceptance | All fixes | Desktop/tablet/mobile (320,390,768,1024,1440); full keyboard-only, screen reader, text zoom, contrast, real OCR fictional fixture, no-model/error/loading/retry, all evidence states, partial score/complete review, preservation of manual edits after evidence/interview change, independent two-slot tests, PDF/CSV content checks. No real client data or public release. |

Do not redesign for decoration, change canonical TCI weights, force mandatory files, introduce animation or cloud dependencies, or make an unreviewed score appear final. Design system docs PRODUCT.md / DESIGN.md missing; establish them in next approved design iteration from user's existing brief and ANLAQ brand authority (do not overwrite unrelated repo docs). Keep existing vanilla stack and local services.

## Evidence archive

Locally saved: 01-login, 02-empty-dashboard, 03-evidence, 04-wizard, 05-mobile-wizard, 06-mobile-evidence, 07-interviews, 08-scoring, 09-action-plan, 10-summary, 11-tablet-summary, 12-mobile-summary (PNG); browser-probes.txt and detector.json. Only fictional content. The audit report is the durable project deliverable; no application code changed.
