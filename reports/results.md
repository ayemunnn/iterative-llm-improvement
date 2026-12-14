# Better candidates did not lead to higher test accuracy

**CPU experiment cpu-a867a765c35d · 14 December 2026**

## Abstract

On a synthetic last-digit task, sampling from an updated policy produced more correct candidates in round two. The policy trained on those samples nevertheless averaged 92.67% test accuracy, compared with 94.56% for a policy trained on fresh samples from the frozen starting model. Repeated questions shared lookup rows. Accounting for that dependence left the direction of the difference uncertain. The study supports a working experiment pipeline and identifies a sampling problem worth testing with a language model.

## Design

The question was whether refreshing candidates improves accuracy when both models receive exactly 800 updates and 12,000 one-digit samples per seed. A small policy maps the operation and the last digits of two operands to ten output probabilities. Direct preference optimization raises the relative probability of the preferred digit against a fixed initial policy. Every arm starts from the same weights within each seed.

The comparison uses one fixed dataset with 1,500 training, 300 validation, 300 test and 300 challenge items. Seeds 11, 23 and 37 vary initialization, candidates and optimizer order. During training, four sampled responses per prompt supply preferences. The exact verifier needs one correct and one wrong digit. A separate comparison instead selects the unique most common digit against a least frequent one, reusing the same candidate pools as the refreshed policy. This tests a voting rule. A language-model judge remains untested.

## Test results

| Training condition | Seed 11 | Seed 23 | Seed 37 | Mean |
|---|---:|---:|---:|---:|
| Initial policy | 12.33% | 7.00% | 4.00% | 7.78% |
| One round of exact feedback | 76.67% | 79.33% | 69.67% | 75.22% |
| Two rounds, updated sampler | 90.67% | 96.00% | 91.33% | 92.67% |
| Two rounds, frozen sampler | 96.00% | 95.33% | 92.33% | 94.56% |
| Two rounds, plurality vote on updated pools | 19.00% | 23.67% | 10.67% | 17.78% |

The primary difference was −1.89 percentage points. The prespecified 95% paired item bootstrap interval was −3.33 to −0.56 points. All 300 test items mapped to just 138 lookup rows, all observed in training. Predictions within a row are dependent. An exploratory 5,000-resample bootstrap that kept each row together gave a wider interval of −4.20 to +0.32 points. Both intervals condition on these three training seeds. The updated sampler led on one seed. The evidence does not establish a reliable winner.

## What went wrong

**Candidate correctness and usefulness diverged.** In round two, the updated sampler produced 17.84% correct digits and 2,358 usable pairs across the three seeds. The frozen sampler produced 10.02% correct digits and 1,532 pairs. Both had more than enough for the 400 updates per seed. With more pairs to choose from, the updated sampler often reinforced answers it already knew.

An exploratory replay of the shuffle order found that 179 of 1,200 second-round updates from the updated sampler went to rows the first-round policy answered incorrectly. The frozen sampler allocated 241 of 1,200 updates to those rows. This is a plausible mechanism. A new experiment controlling row coverage would be needed to isolate its effect.

**Voting reinforced mistakes.** In round two the vote selected an incorrect winner in 1,629 of 2,258 accepted pools. Even among 1,144 accepted pools containing the correct digit, only 629 chose it. This result depends on four draws and a weak starting model.

**There was no transfer to unseen rows.** All arms scored 7.44% on the reserved challenge. The lookup policy cannot change a row it never updates. For example, the first seed still predicted 4 for the last digit of 69 minus 13 on the ordinary test, where the correct answer was 6. The challenge is a check on isolation, and high ordinary accuracy illustrates reuse of known rows.

## Reproduction and scope

The source revision was 9674e70bad6bb91345231860d7a2015ff7405b5c. The run used CPython 3.12.14 on an arm64 Mac, with no external training dependencies. The archive includes the protocol, configurations, exact commands, data hashes, checkpoints, candidate logs, per-item predictions, curves and the coverage diagnostic. No predictions were missing. The output vocabulary guarantees a valid digit. Free-form formatting, token costs, clinical applications, online reinforcement learning and language-model self-judging were outside the experiment.

The fixed-reference objective follows [Direct Preference Optimization](https://arxiv.org/abs/2305.18290). [Self-Rewarding Language Models](https://arxiv.org/abs/2401.10020) motivates examining feedback quality. This small study neither reproduces those papers nor demonstrates autonomous recursive self-improvement.
