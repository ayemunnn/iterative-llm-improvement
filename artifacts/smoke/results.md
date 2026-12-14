# Digit policy · smoke-21e78bad819f

CPU smoke run with seeds [11]. All percentages below describe a categorical model. No language model was used.

![Policy accuracy and training reward](curves.svg)

B3 and B5 share candidate pools. Their sampled rewards overlap exactly. Reward measures the fraction of sampled digits that match the answer before each update.

## Validation · 40 items per seed

| Model | Accuracy by seed | Mean | Seed SD | Mean negative log likelihood |
|---|---|---:|---:|---:|
| B0 | 7.50% | 7.50% | — | 2.3468 |
| B2.1 | 15.00% | 15.00% | — | 2.3089 |
| B3.1 | 15.00% | 15.00% | — | 2.3089 |
| B3.2 | 17.50% | 17.50% | — | 2.2647 |
| B4.1 | 15.00% | 15.00% | — | 2.3089 |
| B4.2 | 17.50% | 17.50% | — | 2.2762 |
| B5.1 | 5.00% | 5.00% | — | 2.3525 |
| B5.2 | 5.00% | 5.00% | — | 2.3585 |

## Test · 40 items per seed

| Model | Accuracy by seed | Mean | Seed SD | Mean negative log likelihood |
|---|---|---:|---:|---:|
| B0 | 5.00% | 5.00% | — | 2.3498 |
| B2.1 | 7.50% | 7.50% | — | 2.3390 |
| B3.1 | 7.50% | 7.50% | — | 2.3390 |
| B3.2 | 10.00% | 10.00% | — | 2.3173 |
| B4.1 | 7.50% | 7.50% | — | 2.3390 |
| B4.2 | 12.50% | 12.50% | — | 2.3174 |
| B5.1 | 5.00% | 5.00% | — | 2.3502 |
| B5.2 | 5.00% | 5.00% | — | 2.3504 |

- B3.2 minus B0 in percentage points, +5.00 (95% paired item interval +0.00 to +12.50).
- B3.2 minus B4.2 in percentage points, -2.50 (95% paired item interval -7.50 to +0.00).
- B5.2 minus B3.2 in percentage points, -5.00 (95% paired item interval -12.50 to +0.00).

## Challenge · 40 items per seed

| Model | Accuracy by seed | Mean | Seed SD | Mean negative log likelihood |
|---|---|---:|---:|---:|
| B0 | 7.50% | 7.50% | — | 2.3286 |
| B2.1 | 7.50% | 7.50% | — | 2.3286 |
| B3.1 | 7.50% | 7.50% | — | 2.3286 |
| B3.2 | 7.50% | 7.50% | — | 2.3286 |
| B4.1 | 7.50% | 7.50% | — | 2.3286 |
| B4.2 | 7.50% | 7.50% | — | 2.3286 |
| B5.1 | 7.50% | 7.50% | — | 2.3286 |
| B5.2 | 7.50% | 7.50% | — | 2.3286 |

- B3.2 minus B0 in percentage points, +0.00 (95% paired item interval +0.00 to +0.00).
- B3.2 minus B4.2 in percentage points, +0.00 (95% paired item interval +0.00 to +0.00).
- B5.2 minus B3.2 in percentage points, +0.00 (95% paired item interval +0.00 to +0.00).

## Candidate audit across seeds

| Round | Correct draws | Pairs / prompts | Unique per pool | Vote ties | Wrong vote winners / votes | Vote wins when gold present |
|---|---:|---:|---:|---:|---:|---:|
| B2.1 | 8.12% | 35 / 120 | 3.47 | 58 | 58 / 62 | 4 / 13 |
| B3.1 | 8.12% | 35 / 120 | 3.47 | 58 | 58 / 62 | 4 / 13 |
| B3.2 | 9.17% | 39 / 120 | 3.43 | 64 | 53 / 56 | 3 / 17 |
| B4.1 | 8.12% | 35 / 120 | 3.47 | 58 | 58 / 62 | 4 / 13 |
| B4.2 | 8.75% | 38 / 120 | 3.43 | 65 | 53 / 55 | 2 / 14 |
| B5.1 | 8.12% | 62 / 120 | 3.47 | 58 | 58 / 62 | 4 / 13 |
| B5.2 | 9.17% | 56 / 120 | 3.43 | 64 | 53 / 56 | 3 / 17 |

## First success and failure in test order

- Seed 11, 1068d2e6c15a6238f000 · Return only the nonnegative remainder of (976 - 330) modulo 10. Expected 6, baseline 6, B3.2 6.
- Seed 11, 7f7d58092a227320e215 · Return only the nonnegative remainder of (93 - 88) modulo 10. Expected 5, baseline 8, B3.2 8.
