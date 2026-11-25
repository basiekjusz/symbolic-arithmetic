# Error analysis: model-free tables

Computed from the problems and mappings only: no model answer is read. Seed 20261019; 5 injections per item and kind.

## Checks

- Level 1 engine's correct prediction vs. the dataset answer: {'checked': 1200, 'mismatched': 0, 'examples': []}

## Injected slips: how the composition step labels them

Each slip is applied to the correct ordinary result, which is then correctly encoded. A true slip should be labelled *slip*. Injected slips are near misses by construction, so a mapping hypothesis that fits one turns it into *overlap*: that share is what H2's primary measure (overlap not counted as slip) loses of true slips.

| Cond. | Slip kind | n | mapping | overlap | slip | procedure | unexplained |
|---|---|---:|---:|---:|---:|---:|---:|
| Both | deletion | 1440 | 0.0% | 3.3% | 96.7% | 0.0% | 0.0% |
| Both | insertion | 1500 | 0.0% | 0.8% | 99.2% | 0.0% | 0.0% |
| Both | substitution | 1500 | 0.0% | 11.5% | 88.5% | 0.0% | 0.0% |
| Both | transposition | 1430 | 0.0% | 3.9% | 96.1% | 0.0% | 0.0% |
| Digit | deletion | 1446 | 0.0% | 2.4% | 97.6% | 0.0% | 0.0% |
| Digit | insertion | 1500 | 0.0% | 0.5% | 99.5% | 0.0% | 0.0% |
| Digit | substitution | 1500 | 0.0% | 9.1% | 90.9% | 0.0% | 0.0% |
| Digit | transposition | 1430 | 0.0% | 4.1% | 95.9% | 0.0% | 0.0% |
| Operator | deletion | 1436 | 0.0% | 0.5% | 99.5% | 0.0% | 0.0% |
| Operator | insertion | 1500 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% |
| Operator | substitution | 1500 | 0.0% | 0.0% | 99.9% | 0.1% | 0.0% |
| Operator | transposition | 1430 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% |
| Regular | deletion | 1448 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% |
| Regular | insertion | 1500 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% |
| Regular | substitution | 1500 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% |
| Regular | transposition | 1430 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% |

Share claimed by a mapping hypothesis (mapping + overlap), per operation:

| Cond. | Slip kind | + | − | × | ÷ |
|---|---|---:|---:|---:|---:|
| Both | deletion | 3.8% | 8.4% | 0.0% | 1.6% |
| Both | insertion | 0.3% | 2.4% | 0.0% | 0.5% |
| Both | substitution | 15.2% | 17.3% | 0.0% | 13.6% |
| Both | transposition | 3.5% | 6.8% | 0.0% | 5.8% |
| Digit | deletion | 0.8% | 7.8% | 0.0% | 1.3% |
| Digit | insertion | 0.5% | 1.3% | 0.0% | 0.3% |
| Digit | substitution | 11.7% | 14.7% | 0.0% | 10.1% |
| Digit | transposition | 5.1% | 6.8% | 0.0% | 4.6% |
| Operator | deletion | 0.5% | 1.5% | 0.0% | 0.0% |
| Operator | insertion | 0.0% | 0.0% | 0.0% | 0.0% |
| Operator | substitution | 0.0% | 0.0% | 0.0% | 0.0% |
| Operator | transposition | 0.0% | 0.0% | 0.0% | 0.0% |
| Regular | deletion | 0.0% | 0.0% | 0.0% | 0.0% |
| Regular | insertion | 0.0% | 0.0% | 0.0% | 0.0% |
| Regular | substitution | 0.0% | 0.0% | 0.0% | 0.0% |
| Regular | transposition | 0.0% | 0.0% | 0.0% | 0.0% |

Substitution sub-labels of injected (uniformly random) substitutions = their chance rates:

| Cond. | n | encode-slip | adjacent value | other substitution |
|---|---:|---:|---:|---:|
| Both | 1500 | 13.1% | 9.4% | 77.5% |
| Digit | 1500 | 13.3% | 9.3% | 77.5% |
| Operator | 1500 | 0.0% | 11.4% | 88.6% |
| Regular | 1500 | 0.0% | 11.9% | 88.1% |

## Injected single-digit backwards decoding

One operand digit (among those whose two readings differ) decoded with f instead of f⁻¹, everything else correct; an inexact division gives its integer part. *overlap* = the true mapping error also looks like a near miss; skipped = no such digit, or the answer is unchanged.

| Cond. | Op | Base | n | skipped | mapping | overlap | slip | procedure | unexplained |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Both | * | all | 375 | 0 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Both | + | all | 375 | 0 | 33.6% | 66.4% | 0.0% | 0.0% | 0.0% |
| Both | - | all | 375 | 0 | 38.4% | 61.1% | 0.0% | 0.5% | 0.0% |
| Both | / | all | 308 | 67 | 59.1% | 40.9% | 0.0% | 0.0% | 0.0% |
| Both | all | 10 | 286 | 14 | 58.4% | 41.6% | 0.0% | 0.0% | 0.0% |
| Both | all | 14 | 284 | 16 | 56.7% | 43.3% | 0.0% | 0.0% | 0.0% |
| Both | all | 17 | 285 | 15 | 57.9% | 41.4% | 0.0% | 0.7% | 0.0% |
| Both | all | 21 | 287 | 13 | 62.0% | 38.0% | 0.0% | 0.0% | 0.0% |
| Both | all | 36 | 291 | 9 | 53.6% | 46.4% | 0.0% | 0.0% | 0.0% |
| Digit | * | all | 375 | 0 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Digit | + | all | 375 | 0 | 32.5% | 67.5% | 0.0% | 0.0% | 0.0% |
| Digit | - | all | 375 | 0 | 37.3% | 62.1% | 0.0% | 0.5% | 0.0% |
| Digit | / | all | 309 | 66 | 56.0% | 44.0% | 0.0% | 0.0% | 0.0% |
| Digit | all | 10 | 287 | 13 | 57.8% | 42.2% | 0.0% | 0.0% | 0.0% |
| Digit | all | 14 | 282 | 18 | 53.5% | 45.7% | 0.0% | 0.7% | 0.0% |
| Digit | all | 17 | 286 | 14 | 58.0% | 42.0% | 0.0% | 0.0% | 0.0% |
| Digit | all | 21 | 289 | 11 | 58.8% | 41.2% | 0.0% | 0.0% | 0.0% |
| Digit | all | 36 | 290 | 10 | 54.1% | 45.9% | 0.0% | 0.0% | 0.0% |

## Identifiability of Level 1 hypotheses (model-free)

Identifiable = prediction differs from the correct answer; unique = also differs from every other hypothesis.

| Cond. | Hypothesis | items | applicable | = correct | identifiable | unique |
|---|---|---:|---:|---:|---:|---:|
| Regular | base=decimal-operands | 300 | 11 | 1.3% | 2.3% | 2.3% |
| Regular | base=decimal-result | 300 | 240 | 1.0% | 79.0% | 79.0% |
| Regular | sign=dropped | 300 | 45 | 0.0% | 15.0% | 15.0% |
| Operator | base=decimal-operands | 300 | 11 | 1.3% | 2.3% | 2.3% |
| Operator | base=decimal-result | 300 | 240 | 1.0% | 79.0% | 79.0% |
| Operator | operator=backwards | 300 | 300 | 0.0% | 100.0% | 99.7% |
| Operator | operator=none | 300 | 300 | 0.0% | 100.0% | 99.7% |
| Operator | sign=dropped | 300 | 45 | 0.0% | 15.0% | 15.0% |
| Operator | sign=operator-mapped | 300 | 45 | 0.0% | 15.0% | 15.0% |
| Digit | base=decimal-operands | 300 | 11 | 1.3% | 2.3% | 2.3% |
| Digit | base=decimal-result | 300 | 240 | 1.0% | 79.0% | 79.0% |
| Digit | decode=backwards,encode=backwards | 300 | 300 | 0.0% | 100.0% | 99.7% |
| Digit | decode=backwards,encode=none | 300 | 300 | 0.0% | 100.0% | 99.7% |
| Digit | decode=backwards,encode=ok | 300 | 300 | 0.0% | 100.0% | 99.0% |
| Digit | decode=none,encode=backwards | 300 | 300 | 0.0% | 100.0% | 99.3% |
| Digit | decode=none,encode=none | 300 | 300 | 0.0% | 100.0% | 99.7% |
| Digit | decode=none,encode=ok | 300 | 300 | 0.0% | 100.0% | 99.7% |
| Digit | decode=ok,encode=backwards | 300 | 300 | 0.0% | 100.0% | 100.0% |
| Digit | decode=ok,encode=none | 300 | 300 | 0.0% | 100.0% | 100.0% |
| Digit | sign=dropped | 300 | 45 | 0.0% | 15.0% | 14.7% |
| Both | base=decimal-operands | 300 | 11 | 1.3% | 2.3% | 2.3% |
| Both | base=decimal-result | 300 | 240 | 1.0% | 79.0% | 79.0% |
| Both | decode=backwards,operator=backwards,encode=backwards | 300 | 299 | 0.3% | 99.3% | 83.3% |
| Both | decode=backwards,operator=backwards,encode=none | 300 | 299 | 0.0% | 99.7% | 85.3% |
| Both | decode=backwards,operator=backwards,encode=ok | 300 | 299 | 0.0% | 99.7% | 85.0% |
| Both | decode=backwards,operator=none,encode=backwards | 300 | 300 | 0.0% | 100.0% | 84.0% |
| Both | decode=backwards,operator=none,encode=none | 300 | 300 | 0.0% | 100.0% | 84.7% |
| Both | decode=backwards,operator=none,encode=ok | 300 | 300 | 0.0% | 100.0% | 85.0% |
| Both | decode=backwards,operator=ok,encode=backwards | 300 | 300 | 0.0% | 100.0% | 99.0% |
| Both | decode=backwards,operator=ok,encode=none | 300 | 300 | 0.0% | 100.0% | 99.0% |
| Both | decode=backwards,operator=ok,encode=ok | 300 | 300 | 0.0% | 100.0% | 98.0% |
| Both | decode=none,operator=backwards,encode=backwards | 300 | 300 | 0.0% | 100.0% | 85.0% |
| Both | decode=none,operator=backwards,encode=none | 300 | 300 | 0.0% | 100.0% | 85.0% |
| Both | decode=none,operator=backwards,encode=ok | 300 | 300 | 0.0% | 100.0% | 84.7% |
| Both | decode=none,operator=none,encode=backwards | 300 | 300 | 0.0% | 100.0% | 82.3% |
| Both | decode=none,operator=none,encode=none | 300 | 300 | 0.0% | 100.0% | 83.3% |
| Both | decode=none,operator=none,encode=ok | 300 | 300 | 0.0% | 100.0% | 83.0% |
| Both | decode=none,operator=ok,encode=backwards | 300 | 300 | 0.0% | 100.0% | 99.3% |
| Both | decode=none,operator=ok,encode=none | 300 | 300 | 0.0% | 100.0% | 99.7% |
| Both | decode=none,operator=ok,encode=ok | 300 | 300 | 0.0% | 100.0% | 99.7% |
| Both | decode=ok,operator=backwards,encode=backwards | 300 | 300 | 0.0% | 100.0% | 84.7% |
| Both | decode=ok,operator=backwards,encode=none | 300 | 300 | 0.0% | 100.0% | 85.0% |
| Both | decode=ok,operator=backwards,encode=ok | 300 | 300 | 0.0% | 100.0% | 84.7% |
| Both | decode=ok,operator=none,encode=backwards | 300 | 300 | 0.0% | 100.0% | 83.3% |
| Both | decode=ok,operator=none,encode=none | 300 | 300 | 0.0% | 100.0% | 83.3% |
| Both | decode=ok,operator=none,encode=ok | 300 | 300 | 0.0% | 100.0% | 82.3% |
| Both | decode=ok,operator=ok,encode=backwards | 300 | 300 | 0.0% | 100.0% | 100.0% |
| Both | decode=ok,operator=ok,encode=none | 300 | 300 | 0.0% | 100.0% | 100.0% |
| Both | sign=dropped | 300 | 45 | 0.0% | 15.0% | 14.3% |
| Both | sign=operator-mapped | 300 | 45 | 0.0% | 15.0% | 15.0% |
