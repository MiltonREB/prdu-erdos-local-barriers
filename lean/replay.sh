#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
sha256sum -c SHA256SUMS
data="$PWD/data"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cp -r lean/native lean/sharded "$tmp/"
unset PYTHONOPTIMIZE
cd "$tmp/native"
if [[ ${1:-} != --generate-only ]]; then
  lake build NegativeControls
fi
for seed in N80P1 N88P5 N88P4
do
  python3 generate.py --data "$data" --out Case.lean --case "$seed"
  if [[ ${1:-} != --generate-only ]]; then
    lake build Case
  fi
done
cd "$tmp/sharded"
python3 generate_shards.py --data "$data" --case N88P2 --parts 16
test -s Aggregate.lean
for k in {00..15}
do
  test -s "Shard$k.lean"
  if [[ ${1:-} != --generate-only ]]; then
    lake build "Shard$k"
  fi
done
if [[ ${1:-} == --generate-only ]]; then
  echo 'Generated Lean inputs only. No Lean proofs run.'
  exit 0
fi
lake env lean -o Aggregate.olean Aggregate.lean
