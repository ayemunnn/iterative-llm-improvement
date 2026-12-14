# Digit policy · cpu-a867a765c35d

CPU cpu run with seeds [11, 23, 37]. All percentages below describe a categorical model. No language model was used.

![Policy accuracy and training reward](curves.svg)

B3 and B5 share candidate pools. Their sampled rewards overlap exactly. Reward measures the fraction of sampled digits that match the answer before each update.

## Validation · 300 items per seed

| Model | Accuracy by seed | Mean | Seed SD | Mean negative log likelihood |
|---|---|---:|---:|---:|
| B0 | 12.00%, 11.67%, 5.00% | 9.56% | 3.95% | 2.3261 |
| B2.1 | 75.00%, 72.33%, 70.00% | 72.44% | 2.50% | 1.8676 |
| B3.1 | 75.00%, 72.33%, 70.00% | 72.44% | 2.50% | 1.8676 |
| B3.2 | 87.33%, 95.33%, 86.67% | 89.78% | 4.82% | 1.5144 |
| B4.1 | 75.00%, 72.33%, 70.00% | 72.44% | 2.50% | 1.8676 |
| B4.2 | 93.33%, 94.33%, 90.33% | 92.67% | 2.08% | 1.4769 |
| B5.1 | 8.33%, 10.00%, 9.67% | 9.33% | 0.88% | 2.3518 |
| B5.2 | 16.67%, 17.33%, 11.00% | 15.00% | 3.48% | 2.2767 |

## Test · 300 items per seed

| Model | Accuracy by seed | Mean | Seed SD | Mean negative log likelihood |
|---|---|---:|---:|---:|
| B0 | 12.33%, 7.00%, 4.00% | 7.78% | 4.22% | 2.3217 |
| B2.1 | 76.67%, 79.33%, 69.67% | 75.22% | 4.99% | 1.8323 |
| B3.1 | 76.67%, 79.33%, 69.67% | 75.22% | 4.99% | 1.8323 |
| B3.2 | 90.67%, 96.00%, 91.33% | 92.67% | 2.91% | 1.4675 |
| B4.1 | 76.67%, 79.33%, 69.67% | 75.22% | 4.99% | 1.8323 |
| B4.2 | 96.00%, 95.33%, 92.33% | 94.56% | 1.95% | 1.4555 |
| B5.1 | 10.67%, 14.33%, 6.67% | 10.56% | 3.83% | 2.3491 |
| B5.2 | 19.00%, 23.67%, 10.67% | 17.78% | 6.59% | 2.2843 |

- B3.2 minus B0 in percentage points, +84.89 (95% paired item interval +82.56 to +87.00).
- B3.2 minus B4.2 in percentage points, -1.89 (95% paired item interval -3.33 to -0.56).
- B5.2 minus B3.2 in percentage points, -74.89 (95% paired item interval -77.56 to -72.11).

## Challenge · 300 items per seed

| Model | Accuracy by seed | Mean | Seed SD | Mean negative log likelihood |
|---|---|---:|---:|---:|
| B0 | 9.67%, 8.67%, 4.00% | 7.44% | 3.02% | 2.3165 |
| B2.1 | 9.67%, 8.67%, 4.00% | 7.44% | 3.02% | 2.3165 |
| B3.1 | 9.67%, 8.67%, 4.00% | 7.44% | 3.02% | 2.3165 |
| B3.2 | 9.67%, 8.67%, 4.00% | 7.44% | 3.02% | 2.3165 |
| B4.1 | 9.67%, 8.67%, 4.00% | 7.44% | 3.02% | 2.3165 |
| B4.2 | 9.67%, 8.67%, 4.00% | 7.44% | 3.02% | 2.3165 |
| B5.1 | 9.67%, 8.67%, 4.00% | 7.44% | 3.02% | 2.3165 |
| B5.2 | 9.67%, 8.67%, 4.00% | 7.44% | 3.02% | 2.3165 |

- B3.2 minus B0 in percentage points, +0.00 (95% paired item interval +0.00 to +0.00).
- B3.2 minus B4.2 in percentage points, +0.00 (95% paired item interval +0.00 to +0.00).
- B5.2 minus B3.2 in percentage points, +0.00 (95% paired item interval +0.00 to +0.00).

## Candidate audit across seeds

| Round | Correct draws | Pairs / prompts | Unique per pool | Vote ties | Wrong vote winners / votes | Vote wins when gold present |
|---|---:|---:|---:|---:|---:|---:|
| B2.1 | 9.87% | 1544 / 4500 | 3.44 | 2391 | 1911 / 2101 | 190 / 600 |
| B3.1 | 9.87% | 1544 / 4500 | 3.44 | 2391 | 1911 / 2101 | 190 / 600 |
| B3.2 | 17.84% | 2358 / 4500 | 3.36 | 2231 | 1629 / 2258 | 629 / 1144 |
| B4.1 | 9.87% | 1544 / 4500 | 3.44 | 2391 | 1911 / 2101 | 190 / 600 |
| B4.2 | 10.02% | 1532 / 4500 | 3.42 | 2320 | 1946 / 2177 | 231 / 638 |
| B5.1 | 9.87% | 2101 / 4500 | 3.44 | 2391 | 1911 / 2101 | 190 / 600 |
| B5.2 | 17.84% | 2258 / 4500 | 3.36 | 2231 | 1629 / 2258 | 629 / 1144 |

## First success and failure in test order

- Seed 11, 5428729958eee8c49d84 · Return only the nonnegative remainder of (72 + 39) modulo 10. Expected 1, baseline 1, B3.2 1.
- Seed 11, c16864d8300334d69d15 · Return only the nonnegative remainder of (69 - 13) modulo 10. Expected 6, baseline 4, B3.2 4.
