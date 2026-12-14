# Evidence map

- checks.txt contains the local checks, smoke run, budget and pilot console output.
- main-data contains generated training and validation JSONL plus their canonical row-list SHA-256 hashes. The separate language-model test and challenge sets remain ungenerated.
- smoke and cpu are distinct. Each manifest includes UTC start, source hash, Git revision, configuration, seeds, platform and budget. evaluated.json binds data and prediction hashes. summary.json includes per-seed metrics by difficulty level. results.md and curves.svg are generated from these files.
- Each seed directory contains the initial checkpoint, every retained round, and predictions on each evaluated split. Round files include parent and sampler hashes, logits, losses, candidate pools, selected pairs and rejection reasons. Recreate the training rows with rsi.data using the matching configuration.
- cpu/diagnostics.json records an exploratory coverage replay and a bootstrap grouped by lookup row. Reproduce with scripts/diagnose.py.
- Treat these as reference outputs. For new runs write to runs/ and leave this directory intact. Hashes use compact UTF-8 JSON with sorted keys as implemented in src/rsi/common.py.
