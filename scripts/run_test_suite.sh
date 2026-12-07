#!/usr/bin/env bash
# Unified local/CI entry: unit+contract pytest (no live integration) + formal shell smokes.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"

PY=${PYTHON:-python3}
echo "== pytest (unit, contract, integration tests deselected) =="
"$PY" -m pytest -m "not integration" "$@"

echo "== formal Midspiral rules =="
bash "$ROOT/scripts/verify_midspiral_rules.sh" "$ROOT/formal/midspiral/rule-sandbox-lifecycle.yaml"
bash "$ROOT/scripts/verify_midspiral_rules.sh" "$ROOT/formal/midspiral/rule-claim-check.yaml"

echo "== Quint specs =="
bash "$ROOT/scripts/verify_quint_specs.sh"

echo TEST_SUITE_OK