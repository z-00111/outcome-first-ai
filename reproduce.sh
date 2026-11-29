#!/usr/bin/env bash
# Reproduce the deterministic experiments (EXP-2 .. EXP-8) and verify that the
# regenerated JSON matches the committed JSON byte-for-byte.
#
# The originals in spike/runs/ are backed up and restored, so this script is safe
# to run in a clean checkout. EXP-1 is excluded (it needs model weights).

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

PY="${PYTHON:-python3}"
BACKUP="$(mktemp -d)"
trap 'cp -f "$BACKUP"/*.json spike/runs/ 2>/dev/null || true; rm -rf "$BACKUP"' EXIT

cp -f spike/runs/*.json "$BACKUP"/

echo "== substrate self-test =="
"$PY" -m spike.tasks

echo
echo "== deterministic experiments =="
for e in exp2 exp3 exp4 exp5 exp6 exp7 exp8; do
  echo "-- $e"
  if ! "$PY" -m "spike.$e"; then
    echo "   [FAILED to run $e]"
  fi
done

echo
echo "== comparison against committed results =="
status=0
for e in exp2 exp3 exp4 exp5 exp6 exp7 exp8; do
  committed="$BACKUP/$e.json"
  regenerated="spike/runs/$e.json"
  if [ ! -f "$regenerated" ]; then
    echo "  $e  MISSING (not produced)"
    status=1
    continue
  fi
  a="$(sha256sum "$committed" | cut -d' ' -f1)"
  b="$(sha256sum "$regenerated" | cut -d' ' -f1)"
  if [ "$a" = "$b" ]; then
    echo "  $e  IDENTICAL  $b"
  else
    echo "  $e  DIFFERS"
    diff <(python3 -m json.tool "$committed") <(python3 -m json.tool "$regenerated") | head -20 || true
    status=1
  fi
done

echo
if [ "$status" -eq 0 ]; then
  echo "All deterministic experiments reproduced byte-identically."
else
  echo "Some results differed. See output above and REPRODUCIBILITY.md."
fi
exit "$status"
