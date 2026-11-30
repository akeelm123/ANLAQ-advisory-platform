# ANLAQ TCI™ v0.10.5 — audit remediation (fictional UAT)

Consolidated implementation of v0.10.3–v0.10.5 roadmap (no production deployment). The previous v0.10.2 folder/vaults remain unchanged. The canonical register, scoring weights, approval requirements and action playbook are unchanged. No external providers introduced.

## Traceability to UI/UX audit

| Finding | Implemented change | Acceptance evidence / limitation |
|---|---|---|
| U01 | Inline accessible login error, focus and retry | Browser wrong login then successful login |
| U02 | Dynamic single next action and decision-oriented dashboard | Browser empty dashboard and next action; summary decisions |
| U03 | Desktop guide + upload columns, mobile upload first, disclosed limits | Browser upload first viewport and responsive 320–1440px |
| U04 | Preflight list, file size/format/possible duplicate, remove, progress, retry refused files | Browser removal and existing mixed-batch/session recovery. Processing phase is extraction/mapping combined; no fabricated granular progress. |
| U05 | Mobile full-width filename, action row, sticky footer, 44px goals | Actual 390px browser screenshot and assertions |
| U06 | Authenticated original TXT/image view and bounded local PDF page rendering; locator links; OCR-specific warning and previously established explicit original verification | Actual scanned PDF OCR + image rendering in browser; unsupported Office original layout uses download fallback; no remote OCR |
| U07 | Suggested links, source excerpts, retained review flag, explicit candidate vs reviewed language | Browser flag and service persistence, no forced manual mapping |
| U08 | Dimension progress, previous/next, explicit Unknown, suggested evidence context | Browser progress/Unknown; original canonical questions unchanged |
| U09 | Direct Scoring navigation and draft CTA from Evidence/dashboard | Browser direct navigation; incomplete score still withheld |
| U10 | Local readiness and progress, pause after dimension, resume/retry; successful dimensions retained in current session | Scripted pause and model failure recovery; no instant cancel of an in-flight model request or persistent job queue |
| U11 | Needs-review/reviewed/all queues, dimension and criterion accordions, source fingerprint disclosure and direct source viewer | Browser scoring and regression; one criterion expanded by default in each dimension |
| U12 | Top three actions, action-first expandable rows, existing filters, details and CSV/PDF | 19,938 → 4,725px (approximately 76% less vertical content) on comparable sparse fixture; measurable deliverables, actual CSV/PDF |
| U13 | Preserve stable criterion/horizon action edits across input changes and encrypted restart; inactive retained edits separate from current plan; edited proposals marked for reconfirmation | Service and browser preservation; no auto-confirming or silent reassignment |
| U14 | Autosave, saving/saved/failed state, navigation save, sign-out stops on failure and unsaved unload warning | Browser preserved edit and session recovery; no claims of atomic concurrent editing |
| U15 | Report title, settings disclosure, next executive decision and provisional profile/plan | Actual full fictional scripted report and PDF text check |
| U16 | Improved focus ring, skip link, route focus, mobile target size, progress status, reduced motion preference | Browser reflow, keyboard activation, route focus, modal containment and Escape, 44px visible wizard controls; full WCAG screen-reader audit remains independent UAT |
| U17 | Contextual non-overlay dismissible status, transient success | Browser no sticky overlay; error persists |
| U18 | Product/design documentation, semantic palette/tokens, locally available sans, numeric alignment, compact task rows | Mechanical detector 29 → 9 raw warnings (prior baseline vs initial final scan; not accessibility certification); residual brand/heuristic warnings |
| U19 | Persona lens only for dashboard/report, canonical explanation | Partial score persona test, complete report test |
| U20 | Local model readiness, English OCR and persistent vs temporary workspace status | Actual local model service detected, local OCR tested, two independent persistent slots |

## Test evidence

- 322 final service tests passed (includes actual English OCR and scanned PDF preview, retained edits/flags on restore).
- 21 API/integration tests passed, including two isolated persistent slots and restart recovery. Two remediation unit tests overlap the service count.
- Browser tests passed: new end-to-end remediation with actual OCR and PDF preview; full 28-document/28-interview scripted exact reviewed draft 3.00/5, summary/plan PDF export; dashboard smoke; 401/403 reauthentication; mixed batch larger file; evidence viewer; unequal-weight partial draft; scripted score pause/resume/retry. Keyboard activation and modal focus containment, Escape and mobile visible wizard touch targets also passed. No uncaught page errors in checked flows.
- Actual Ollama GPT-OSS 20B benchmark passed: 28 untagged fictional documents, no interviews; 26 candidate criteria, 94.5% canonical weight covered, 3.1667/5 assessed-scope diagnostic, two operating-evidence review withholds, full canonical candidate and reviewed score withheld, production locked. Independently recomputed mean and coverage and verified dashboard/sign-in recovery. See V0105-ACTUAL-DRAFT-UAT.json.
- Actual PDF text extracted from both exports; report labelled provisional and plan includes owner/priority, completion measures and criteria.
- No independent tester, screen reader, remote access, formal accessibility certification, production approval or real evidence.

## Local launch

Use start-dashboard-uat.command for a temporary fictional assessment or start-local-cohort.command for a new separate encrypted two-slot cohort. The cohort launcher uses a new data directory (v0.10.5); prior vaults remain unchanged. All local services remain loopback-only. Other tester computers require an approved private authenticated architecture; not publicly reachable.

## Remaining acceptance

Full keyboard-only/screen-reader and independent human usability acceptance, concurrent actual AI throughput benchmarking, real client privacy and production gating are not represented by scripted UAT. Granular OCR phase progress, Office original-layout previews and persistent cross-reload background job state are intentionally not claimed. Any cloud/public production remains out of scope.
