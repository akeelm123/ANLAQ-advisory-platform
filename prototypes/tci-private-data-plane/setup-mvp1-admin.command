#!/bin/zsh
set -e
cd -- "$(dirname -- "$0")"
slot="${1:-tester-01}"
./start-mvp1.command --reset-admin "$slot"
exec ./start-mvp1.command
