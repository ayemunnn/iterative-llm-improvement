#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH=src
python3 -m unittest discover -s tests -v
out=${1:-runs/smoke}
python3 -m rsi.loop --config configs/smoke.yaml --out "$out" --final
python3 -m rsi.report --run-dir "$out"
echo "Read $out/results.md"
