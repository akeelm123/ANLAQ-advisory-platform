# Local and parallel UAT — v0.10.2

Fictional evidence only. No production or public deployment.

- Ollama local inference, gpt-oss:20b, on 127.0.0.1:11434. Shared model; concurrent requests may queue.
- Tesseract 5.5.4 English OCR and Poppler 26.10.0 local PDF rasterization on the tested Mac. PNG/JPEG and scanned PDFs (up to five pages; 1 MiB per file). OCR text is draft evidence; reviewed scoring requires explicit original comparison. No external OCR service.
- SQLite per slot with the existing encrypted checkpoint mechanism, distinct derived vault passphrases, separate accounts and processes. No shared assessment state. Owner unlocks each cohort; never share the master passphrase. The dashboard still uses the assessor role; independent reviewer acceptance remains a separate gate.
- Open start-local-cohort.command to create two slots and choose a strong owner passphrase. Save the printed assessor credentials securely; on restart the same credentials work, but URLs can change. Stop the launcher to stop all its workers. No changes to other vaults. Do not commit data, credentials or vaults.
- Testers on other Macs can install Ollama/model, Tesseract/Poppler and Python dependencies, clone the authorized prototyping source and run independently with the supplied register/specification. Mac installation: brew install tesseract poppler; ollama pull gpt-oss:20b. Use the tested requirements lock.
- Centralized remote testing is not enabled. Require named testers, private authenticated network access, TLS, per-slot routing and verified host/origin/session isolation before any remote access; do not bind the current loopback server to the LAN, expose the model or forward ports. No external testers verified.
- FileVault remains deferred; format validation is not production malware assurance. No production or real client evidence.

Actual checks: local OCR PNG/JPEG/scanned PDF plus malformed image rejection passed; two concurrent isolated processes uploaded different fictional evidence, rejected cross-slot session/source access, restored evidence from encrypted storage after restart and invalidated the old session.
