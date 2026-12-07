#!/usr/bin/env bash
# Typecheck every Quint executable spec under formal/quint/.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
shopt -s nullglob
files=("$ROOT"/formal/quint/*.qnt)
if (( ${#files[@]} == 0 )); then
  echo "No .qnt files under formal/quint/" >&2
  exit 1
fi
if command -v quint >/dev/null; then
  for qnt in "${files[@]}"; do
    quint typecheck "$qnt"
  done
else
  for qnt in "${files[@]}"; do
    npx --yes @informalsystems/quint@0.32.0 typecheck "$qnt"
  done
fi
echo QUINT_SPECS_OK