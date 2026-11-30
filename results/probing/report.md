# Probing

Activations of `Qwen/Qwen3.5-9B`@`c20223623576` (bfloat16), 2004 transcripts, teacher-forced token agreement 0.9967. Value layer 16, backwards-value layer 26. 5-fold CV grouped by problem; 95% cluster-bootstrap intervals over problems.

## Data

- 6012 remapped operand digits in 1002 problems.
- Later decoding of each digit in the chain of thought: correct 3232, backwards 2074, copied 104, other 142, missing 460.
- Label-noise check: 879 items (5246 digits) where the local model's greedy token matches the transcript at every decoded digit.

## H1: the true value at the operand-digit tokens

| Probe or baseline | Accuracy [95% CI] |
|---|---|
| value probe, layer 16 | 0.871 [0.862, 0.880] (n=6012) |
| value probe, layer 0 (embeddings) | 0.105 [0.095, 0.115] (n=6012) |
| shuffled labels, layer 16 | 0.102 [0.094, 0.110] (n=6012) |
| majority class | 0.101 |
| value from the displayed symbol | 0.104 |

Value probe minus layer-0 probe: +0.765 [+0.752, +0.779]. By operand length: 2 digits 0.901 [0.884, 0.917] (n=1336), 3 digits 0.883 [0.870, 0.897] (n=2004), 4 digits 0.847 [0.832, 0.861] (n=2672).

## H2: unseen (symbol, value) pairs

90 pairs present, 20% held out, problems split in halves, 10 repeats. Mean (SD over repeats):

| Features | Unseen pairs | Seen pairs |
|---|---|---|
| raw | 0.333 (0.063) | 0.847 (0.008) |
| centred | 0.743 (0.044) | 0.823 (0.009) |

## H3: encoding and later decoding (all items)

| Digits | Value-probe accuracy [95% CI] |
|---|---|
| decoded correctly later | 0.881 [0.869, 0.892] (n=3232) |
| decoded wrongly later | 0.857 [0.843, 0.872] (n=2320) |
| … decoded backwards | 0.859 [0.844, 0.874] (n=2074) |
| … decoded copied | 0.817 [0.730, 0.897] (n=104) |
| … decoded other | 0.859 [0.796, 0.918] (n=142) |
| in items answered correctly | 0.869 [0.851, 0.886] (n=1582) |
| in items answered wrongly | 0.872 [0.862, 0.882] (n=4430) |

Decoded correctly minus wrongly: +0.023 [+0.005, +0.042]; items correct minus wrong: -0.003 [-0.023, +0.018]. A probe trained only on correctly decoded digits, tested on mis-decoded ones: true value 0.778 [0.762, 0.795] (n=2320), written value 0.033 [0.026, 0.040] (n=2320).

## H4: the backwards value f(symbol), layer 26 (all items)

All digits whose backwards value differs from the true value: 0.694 [0.683, 0.705] (n=6012); shuffled 0.094 [0.087, 0.102] (n=6012); majority 0.096; from the symbol 0.098.

| Later decoding | Backwards-probe accuracy | Value probe outputs the backwards value |
|---|---|---|
| correct | 0.682 [0.666, 0.696] (n=3232) | 0.020 [0.015, 0.026] (n=3232) |
| backwards | 0.715 [0.695, 0.734] (n=2074) | 0.026 [0.019, 0.033] (n=2074) |
| copied | 0.663 [0.578, 0.747] (n=104) | 0.038 [0.009, 0.079] (n=104) |
| other | 0.690 [0.605, 0.769] (n=142) | 0.042 [0.014, 0.077] (n=142) |

Decoded backwards minus correctly: +0.033 [+0.008, +0.059].

## H3: encoding and later decoding (label-noise check: clean items only)

| Digits | Value-probe accuracy [95% CI] |
|---|---|
| decoded correctly later | 0.881 [0.869, 0.893] (n=3036) |
| decoded wrongly later | 0.856 [0.841, 0.871] (n=2210) |
| … decoded backwards | 0.857 [0.841, 0.873] (n=1995) |
| … decoded copied | 0.818 [0.722, 0.904] (n=88) |
| … decoded other | 0.858 [0.789, 0.921] (n=127) |
| in items answered correctly | 0.868 [0.850, 0.886] (n=1510) |
| in items answered wrongly | 0.871 [0.860, 0.883] (n=3736) |

Decoded correctly minus wrongly: +0.025 [+0.006, +0.044]; items correct minus wrong: -0.003 [-0.025, +0.020]. A probe trained only on correctly decoded digits, tested on mis-decoded ones: true value 0.776 [0.759, 0.794] (n=2210), written value 0.034 [0.027, 0.042] (n=2210).

## H4: the backwards value f(symbol), layer 26 (label-noise check: clean items only)

| Later decoding | Backwards-probe accuracy | Value probe outputs the backwards value |
|---|---|---|
| correct | 0.682 [0.666, 0.697] (n=3036) | 0.020 [0.015, 0.025] (n=3036) |
| backwards | 0.715 [0.696, 0.735] (n=1995) | 0.027 [0.019, 0.034] (n=1995) |
| copied | 0.670 [0.576, 0.755] (n=88) | 0.023 [0.000, 0.056] (n=88) |
| other | 0.685 [0.594, 0.771] (n=127) | 0.039 [0.008, 0.075] (n=127) |

Decoded backwards minus correctly: +0.033 [+0.009, +0.059].

## Learning curves

| Training problems per fold | Value probe | Backwards probe |
|---:|---|---|
| 100 | 0.636 (SD 0.004) | 0.528 (SD 0.002) |
| 200 | 0.752 (SD 0.007) | 0.600 (SD 0.006) |
| 401 | 0.823 (SD 0.001) | 0.650 (SD 0.003) |
| 802 | 0.871 (SD 0.000) | 0.694 (SD 0.000) |

## Per layer

C fixed; * = output of a full-attention block.

| Layer | Value | Backwards | Symbol | Shuffled |
|---:|---:|---:|---:|---:|
| 0 | 0.105 | 0.096 | 1.000 | 0.098 |
| 1 | 0.176 | 0.116 | 1.000 | 0.097 |
| 2 | 0.252 | 0.119 | 1.000 | 0.095 |
| 3 | 0.241 | 0.126 | 1.000 | 0.098 |
| 4* | 0.387 | 0.154 | 1.000 | 0.098 |
| 5 | 0.355 | 0.142 | 1.000 | 0.097 |
| 6 | 0.387 | 0.138 | 1.000 | 0.095 |
| 7 | 0.357 | 0.132 | 1.000 | 0.093 |
| 8* | 0.635 | 0.200 | 1.000 | 0.094 |
| 9 | 0.607 | 0.208 | 1.000 | 0.095 |
| 10 | 0.588 | 0.198 | 1.000 | 0.096 |
| 11 | 0.551 | 0.188 | 1.000 | 0.099 |
| 12* | 0.851 | 0.427 | 1.000 | 0.100 |
| 13 | 0.841 | 0.407 | 1.000 | 0.094 |
| 14 | 0.829 | 0.372 | 1.000 | 0.095 |
| 15 | 0.811 | 0.344 | 1.000 | 0.097 |
| 16* | 0.871 | 0.599 | 1.000 | 0.101 |
| 17 | 0.858 | 0.569 | 1.000 | 0.099 |
| 18 | 0.847 | 0.530 | 1.000 | 0.104 |
| 19 | 0.834 | 0.490 | 1.000 | 0.098 |
| 20* | 0.818 | 0.584 | 1.000 | 0.099 |
| 21 | 0.807 | 0.561 | 1.000 | 0.100 |
| 22 | 0.796 | 0.537 | 1.000 | 0.096 |
| 23 | 0.783 | 0.506 | 1.000 | 0.094 |
| 24* | 0.759 | 0.689 | 1.000 | 0.097 |
| 25 | 0.756 | 0.694 | 1.000 | 0.091 |
| 26 | 0.741 | 0.694 | 1.000 | 0.095 |
| 27 | 0.735 | 0.691 | 1.000 | 0.090 |
| 28* | 0.721 | 0.695 | 1.000 | 0.092 |
| 29 | 0.714 | 0.686 | 1.000 | 0.094 |
| 30 | 0.702 | 0.685 | 1.000 | 0.092 |
| 31 | 0.688 | 0.683 | 1.000 | 0.093 |
| 32* | 0.684 | 0.690 | 1.000 | 0.092 |

## Exploratory: the last prompt token

1002 problems; best layer chosen on the same data.

| Target | Best layer | Accuracy [95% CI] | Majority |
|---|---:|---|---:|
| op1_units | 20 | 0.175 [0.152, 0.199] | 0.094 |
| op2_units | 2 | 0.122 [0.103, 0.142] | 0.081 |
| op1_leading | 19 | 0.374 [0.345, 0.404] | 0.115 |
| op2_leading | 25 | 0.173 [0.150, 0.197] | 0.119 |

## Exploratory: decoding steps in the chain of thought

3561 steps (2137 written correctly, 1424 wrongly). Probes trained on correctly written steps, tested on mis-written ones:

| Layer | All steps: true value | Mis-written: true value | Mis-written: written value |
|---:|---:|---:|---:|
| 0 | 0.106 | 0.081 | 0.108 |
| 1 | 0.120 | 0.098 | 0.104 |
| 2 | 0.128 | 0.094 | 0.105 |
| 3 | 0.140 | 0.102 | 0.111 |
| 4* | 0.139 | 0.107 | 0.111 |
| 5 | 0.254 | 0.178 | 0.088 |
| 6 | 0.294 | 0.216 | 0.079 |
| 7 | 0.275 | 0.202 | 0.091 |
| 8* | 0.238 | 0.166 | 0.091 |
| 9 | 0.224 | 0.140 | 0.105 |
| 10 | 0.212 | 0.129 | 0.091 |
| 11 | 0.199 | 0.126 | 0.105 |
| 12* | 0.170 | 0.113 | 0.110 |
| 13 | 0.200 | 0.112 | 0.118 |
| 14 | 0.196 | 0.121 | 0.098 |
| 15 | 0.222 | 0.116 | 0.093 |
| 16* | 0.204 | 0.117 | 0.100 |
| 17 | 0.270 | 0.138 | 0.095 |
| 18 | 0.495 | 0.253 | 0.074 |
| 19 | 0.621 | 0.307 | 0.066 |
| 20* | 0.694 | 0.326 | 0.178 |
| 21 | 0.708 | 0.334 | 0.202 |
| 22 | 0.720 | 0.310 | 0.272 |
| 23 | 0.750 | 0.350 | 0.241 |
| 24* | 0.756 | 0.232 | 0.525 |
| 25 | 0.754 | 0.223 | 0.534 |
| 26 | 0.749 | 0.216 | 0.550 |
| 27 | 0.749 | 0.214 | 0.554 |
| 28* | 0.764 | 0.191 | 0.659 |
| 29 | 0.785 | 0.136 | 0.777 |
| 30 | 0.787 | 0.118 | 0.823 |
| 31 | 0.799 | 0.100 | 0.857 |
| 32* | 0.796 | 0.123 | 0.841 |

## Screening: working vs. answer-only

210 base-10 additions, thinking off. Digits: share of answer digits right; bare: share of responses that are only a boxed answer.

| Model | Digits | Prompt | Accuracy [Wilson 95% CI] | Answer digits right | Bare |
|---|---|---|---|---:|---:|
| Qwen3.5-9B | regular | working | 210/210 (100.0%) [98.2, 100.0] | 100.0% | 0.0% |
| Qwen3.5-9B | regular | answer_only | 185/210 (88.1%) [83.0, 91.8] | 90.4% | 100.0% |
| Qwen3.5-9B | digit | working | 70/210 (33.3%) [27.3, 40.0] | 56.0% | 0.0% |
| Qwen3.5-9B | digit | answer_only | 0/210 (0.0%) [0.0, 1.8] | 7.0% | 95.2% |
| Qwen3.5-27B | regular | working | 210/210 (100.0%) [98.2, 100.0] | 100.0% | 0.0% |
| Qwen3.5-27B | regular | answer_only | 210/210 (100.0%) [98.2, 100.0] | 100.0% | 100.0% |
| Qwen3.5-27B | digit | working | 98/210 (46.7%) [40.0, 53.4] | 60.3% | 0.0% |
| Qwen3.5-27B | digit | answer_only | 0/210 (0.0%) [0.0, 1.8] | 10.1% | 100.0% |

| Model | Comparison | Only first correct | Only second correct | Exact McNemar p |
|---|---|---:|---:|---:|
| Qwen3.5-9B | digit/working vs digit/answer_only | 70 | 0 | 1.7e-21 |
| Qwen3.5-9B | regular/working vs regular/answer_only | 25 | 0 | 6e-08 |
| Qwen3.5-9B | regular/answer_only vs digit/answer_only | 185 | 0 | 4.1e-56 |
| Qwen3.5-27B | digit/working vs digit/answer_only | 98 | 0 | 6.3e-30 |
| Qwen3.5-27B | regular/working vs regular/answer_only | 0 | 0 | 1 |
| Qwen3.5-27B | regular/answer_only vs digit/answer_only | 210 | 0 | 1.2e-63 |
