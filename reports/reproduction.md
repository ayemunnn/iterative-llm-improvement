# Reproduction record · 14 December 2026

Local macOS arm64, CPython 3.12.14, Git 2.55.0, Ruff 0.17.6. Package download attempts for Python 3.11 and the external ML and test stack failed at DNS resolution. The working experiment uses the installed Python standard library, unittest and a cached Ruff binary. No training dependencies were installed. No remote writes or hosted CI runs occurred.

## Commands and evidence

The original run used the following commands from the project root. The saved main-data files came from a separate output directory before being copied into artifacts. Training and test commands used the committed sources. The diagnostic was written after the main result.

```sh
export PYTHONPATH=src
ruff check src tests
ruff format --check src tests
sh scripts/run_smoke.sh artifacts/smoke
python3 -m rsi.data --config configs/main.yaml --out runs/main-data
python3 -m rsi.loop --config configs/main.yaml --dry-run
python3 -m rsi.loop --config configs/cpu.yaml --out artifacts/cpu
python3 -m rsi.loop --config configs/cpu.yaml --out artifacts/cpu --final
python3 -m rsi.report --run-dir artifacts/cpu
python3 scripts/diagnose.py artifacts/cpu
```

Use the README commands for reproduction so the archived evidence is preserved. The local checks passed all 16 tests. For training and validation data, the manifest hashes use canonical lists of parsed rows. The implementation deliberately prevents a main training run from being mistaken for the CPU path.

## Clean checkout

A second local clone was made without hard links after committing the results. These commands ran in that clean clone with PYTHONPATH set to src.

```sh
sh scripts/run_smoke.sh
python3 -m rsi.loop --config configs/cpu.yaml --out runs/cpu --final
python3 -m rsi.report --run-dir runs/cpu
python3 scripts/diagnose.py runs/cpu > runs/cpu/diagnostics.json
python3 -m rsi.data --config configs/main.yaml --out runs/main-data
diff -qr -x manifest.json runs/cpu artifacts/cpu
diff -qr -x manifest.json runs/smoke artifacts/smoke
diff -qr runs/main-data artifacts/main-data
```

All 16 tests passed again. The smoke and CPU run IDs matched. All three comparisons were clean. Run manifests were excluded because their start timestamps and Git revisions changed. The main-data manifest was included. The hardware and Python version were the same on both runs. Cross-platform behavior and hosted CI remain unverified.
