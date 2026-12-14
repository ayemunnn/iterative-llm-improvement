# Does refreshing preference data help?

A reproducible CPU experiment on a one-digit policy, plus a separate data generator for a proposed Qwen study. The CPU model is a lookup table with 2,000 trainable logits. It learns from actual samples using direct preference optimization. It cannot process natural language.

**Finding**  ·  On 300 test questions across three seeds, the updated sampler averaged 92.67% versus 94.56% for the frozen sampler. The updated sampler generated more correct digits but allocated fewer updates to existing errors. Grouping questions by lookup row left the winner uncertain.

[Research report](reports/results.md) · [Protocol](reports/protocol.md) · [Raw results](artifacts/cpu/results.md) · [Reproduction record](reports/reproduction.md)

![Greedy test accuracy and sampled training reward](artifacts/cpu/curves.svg)

## Run it on a Mac

Open Terminal at the project root. Use Python 3.11 or newer. The recorded run used Python 3.12.14. No package installation or secrets are needed for the CPU experiment.

```sh
sh scripts/run_smoke.sh
```

This runs the tests, trains a small fixture and writes runs/smoke/results.md. The smoke output is only a software check. For the three-seed experiment run the following in the same folder.

```sh
export PYTHONPATH=src
python3 -m rsi.loop --config configs/cpu.yaml --out runs/cpu
python3 -m rsi.loop --config configs/cpu.yaml --out runs/cpu --final
python3 -m rsi.report --run-dir runs/cpu
python3 scripts/diagnose.py runs/cpu
```

The first command after setup trains and validates. The second resumes, checks checkpoint lineage and evaluates all retained policies on sealed data. Repeat a command to recover a missing round. Use a new output folder when changing settings. Compare runs/cpu/summary.json with artifacts/cpu/summary.json. Run IDs include the platform and Python version. The saved IDs are cpu-a867a765c35d and smoke-21e78bad819f.

## How the comparison works

The generator partitions operand pairs before sampling. The model observes only the operation and operand residues. It draws four digits per prompt. Exact feedback prefers a correct digit over an incorrect one. A fixed initial policy anchors all updates. B3 samples again from the updated weights, B4 resamples from the initial weights, and B5 takes a plurality vote on B3 pools. B0 is the baseline and B2 stops after one exact round. See [limitations](reports/limitations.md) before interpreting the scores.

## Prepare the separate language-model task

```sh
export PYTHONPATH=src
python3 -m rsi.data --config configs/main.yaml --out runs/main-data
python3 -m rsi.loop --config configs/main.yaml --dry-run
```

Use a fresh data directory. These commands generate only 2,000 training and 400 validation problems and print the proposed budget. The Qwen backend remains unimplemented. The same CLI refuses to start main training. Configurations use JSON syntax, a subset of YAML 1.2.

## Provenance

The original synthetic data is generated locally. The private materials have [no public license selected](LICENSE). No model files or outside datasets are bundled. The proposed [Qwen checkpoint](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/commit/7ae557604adf67be50417f59c2c2f167def9a775) is listed as Apache 2.0 by its publisher. The [protocol](reports/protocol.md) cites the research that inspired the study.
