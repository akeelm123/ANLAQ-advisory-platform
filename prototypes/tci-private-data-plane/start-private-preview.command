#!/bin/zsh
# Dedicated fictional UAT only; no shared existing vaults or remote listener.
set -e
cd -- "$(dirname -- "$0")"
export TCI_REGISTER="$PWD/methodology/register.json"
export TCI_SPEC="$PWD/methodology/specification.json"
export TCI_INTERVIEW_SPEC="$PWD/INTERVIEW-SPEC-v0.3-preparation.json"
export TCI_INTERVIEW_FIXTURES="$PWD/INTERVIEW-GOLDEN-FIXTURES.json"
PYTHON="${TCI_PYTHON:-python3}"
LOCAL_PYTHON="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3"
if [[ -z "${TCI_PYTHON:-}" && -x "$LOCAL_PYTHON" ]]; then PYTHON="$LOCAL_PYTHON"; fi
"$PYTHON" private_preview_preflight.py
echo "Integrity and local services verified. Fictional evidence only."
echo "Choose a dedicated cohort passphrase; keep credentials private."
ROOT="$HOME/Library/Application Support/ANLAQ-TCI-Private-Preview-v0.10.7"
if [[ ! -e "$ROOT" ]]; then
  exec "$PYTHON" cohort_launcher.py --data-dir "$ROOT" --initialize --slots 2 --confirm-synthetic
else
  exec "$PYTHON" cohort_launcher.py --data-dir "$ROOT" --confirm-synthetic
fi
