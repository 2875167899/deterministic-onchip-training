#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
echo "== validate"
python3 model/validate.py
for f in experiments/exp*.py; do
  echo "== $f"
  python3 "$f"
done
