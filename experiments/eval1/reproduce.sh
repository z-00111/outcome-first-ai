#!/usr/bin/env bash
# Reproduce EVAL-1 from scratch: contract tests, full run, analysis, hash comparison.
set -euo pipefail
cd "$(dirname "$0")/../.."

python3 -m experiments.eval1.test_contract

python3 -m experiments.eval1.run \
  --seeds 1001-1010 --items 60 \
  --out /tmp/eval1_reproduce.json

python3 -m experiments.eval1.analyze /tmp/eval1_reproduce.json

echo
echo "Committed vs reproduced:"
sha256sum experiments/eval1/runs/eval1.json /tmp/eval1_reproduce.json
