# Priority 2 — private preview and assurance v0.10.7

Date: 1 December 2026. Owner overrode the Priority 1 sequence after verifying the blind review form. PRIORITY1-OWNER-OVERRIDE.json documents permission to progress, not completed independent acceptance. No production, real-client use or public application deployment.

| Task | Engineering work completed | Outstanding acceptance |
|---|---|---|
| 2.5 Security and IP protection | Allowlisted local distribution, approved methodology hash binding, manifest preflight, owner-only cohort manifest and process lock, no data/credentials in package | Public GitHub repository is already publicly readable: source confidentiality cannot be claimed. Owner-controlled private source location/permissions and authorised disclosure need separate decision. FileVault deferred for fictional-only local use. |
| 4.5 Security and privacy testing | 50 defensive service/API regression tests passed, including local vaults, account rotation, backup/restore, audit receipts, intake refusal and two-slot separation. Actual runtime/preflight and package smoke passed. | Independent operational privacy/security review, real malware scanning assurance for this dashboard, independently witnessed backup custody, host encryption for real data. No operational assurance inferred. |
| 5.2 Private preview environment | Standalone 48-file package runs on owner's Mac independently of development directories. Local Ollama, OCR and encrypted slots verified. Launch on a separate authorised tester's Mac after its dependencies are installed. | Named testers, their machine/runtime preflight and actual acceptance; no central private network or remote workspace provisioned. |

## Local package verification

- Manifest SHA-256: e223bb25d7d413b495071c768a438fe53973e482e3ec209062f03139b14f6250
- Local zip SHA-256: 5c671a7ef44503f6c4d49db105642387ca6cce4e6479f9279a1fea7335c548c2
- 48 explicit files, excluding vaults, passwords, model weights, logs, actual evidence, private human acceptance records and machine evidence. Approved register and validation spec match already approved baseline hashes; no additional public disclosure by package creation. ZIP contains 49 entries including manifest. Hash is not an independent publisher signature. Keep distribution owner-controlled; no invitation sent.
- Preflight matched tested Python 3.12 and seven pinned dependency versions, SQLite 3.53.1, local model ready and OCR tooling available. Standalone encrypted slot authentication and methodology read passed. Browser test initially hit a nonunique test selector; fixed selector and reran successfully. No product failure claimed.
- 50 targeted defensive tests passed with no skips; source and package browser smoke passed. Scope is synthetic UAT, not a penetration test, security certification, legal compliance or production approval.

## Private access decision

Recommended next step for fictional private preview: each named tester uses a separate local installation and their own local model/vault, not a port-forwarded owner workstation. The package is prepared for owner-reviewed distribution but not sent to anyone. If centralised shared remote preview is needed, separately confirm named users and a private authenticated network/identity architecture; no LAN/public binding, tunnel, cloud provisioning or change to existing workstation setup. Do not expose the Ollama endpoint. No real data.

## IP governance

The existing authoritative GitHub repository is public. Public Pages only republishes programme metadata, but public repository visibility independently exposes tracked source and working methodology. Do not mistake a private localhost application for confidential source storage. Recommend an owner-approved private source repository and a separate public status-only Pages repository; preserve Git history and do not change visibility, delete files or rewrite history without an explicit decision. Existing public copies cannot be retroactively made confidential.

## Release gate

Priority 1 human acceptance remains deferred. Priority 2 engineering preparation has advanced, but named independent testers, IP decision and operational assurance remain open. Do not claim task closure or advance production/pilot acceptance until scope-specific evidence/owner decisions recorded. No client evidence or production access.
