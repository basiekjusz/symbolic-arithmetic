# Stress test

Long addition, 50 pairs per operand length; accuracy over complete pairs with 95% Wilson intervals. Gap = remapped − regular; exact McNemar p, Holm over the tested lengths of each model; floor = both arms ≤ 10%.

| Model | Digits | Remapped % | Regular % | Gap (pp) | p / Holm p | Usable pairs |
|---|---:|---:|---:|---:|---:|---:|
| GPT-4o | 4 | 0 [0, 7] | 96 [87, 99] | -96 | 7.1e-15 / 2.1e-14 | 50 |
| GPT-4o | 20 | 0 [0, 7] | 48 [35, 61] | -48 | 1.2e-07 / 2.4e-07 | 50 |
| GPT-4o | 60 | 0 [0, 7] | 26 [16, 40] | -26 | 0.00024 / 0.00024 | 50 |
| GPT-4o | 120 | 0 [0, 7] | 6 [2, 16] | floor | – / – | 50 |
| GPT-4o | 240 | 0 [0, 7] | 0 [0, 7] | floor | – / – | 50 |
| GPT-4.1 | 4 | 22 [13, 35] | 100 [93, 100] | -78 | 3.6e-12 / 1.1e-11 | 50 |
| GPT-4.1 | 20 | 10 [4, 21] | 58 [44, 71] | -48 | 3e-06 / 6.1e-06 | 50 |
| GPT-4.1 | 60 | 0 [0, 7] | 32 [21, 46] | -32 | 3.1e-05 / 3.1e-05 | 50 |
| GPT-4.1 | 120 | 0 [0, 7] | 6 [2, 16] | floor | – / – | 50 |
| GPT-4.1 | 240 | 0 [0, 7] | 0 [0, 7] | floor | – / – | 50 |
| GPT-5.6 | 4 | 100 [93, 100] | 100 [93, 100] | +0 | 1 / 1 | 50 |
| GPT-5.6 | 20 | 98 [90, 100] | 100 [93, 100] | -2 | 1 / 1 | 50 |
| GPT-5.6 | 60 | 70 [56, 81] | 100 [93, 100] | -30 | 6.1e-05 / 0.00018 | 50 |
| GPT-5.6 | 120 | 66 [52, 78] | 100 [93, 100] | -34 | 1.5e-05 / 6.1e-05 | 50 |
| GPT-5.6 | 240 | 36 [24, 50] | 98 [90, 100] | -62 | 9.3e-10 / 4.7e-09 | 50 |
| GPT-6.1 | 4 | 100 [93, 100] | 100 [93, 100] | +0 | 1 / 1 | 50 |
| GPT-6.1 | 20 | 92 [81, 97] | 100 [93, 100] | -8 | 0.12 / 0.38 | 50 |
| GPT-6.1 | 60 | 96 [87, 99] | 100 [93, 100] | -4 | 0.5 / 1 | 50 |
| GPT-6.1 | 120 | 72 [58, 83] | 98 [90, 100] | -26 | 0.00098 / 0.0039 | 50 |
| GPT-6.1 | 240 | 62 [48, 74] | 96 [87, 99] | -34 | 7.6e-05 / 0.00038 | 50 |
| GPT-6.2 | 4 | 100 [93, 100] | 100 [93, 100] | +0 | 1 / 1 | 50 |
| GPT-6.2 | 20 | 96 [87, 99] | 98 [90, 100] | -2 | 1 / 1 | 50 |
| GPT-6.2 | 60 | 62 [48, 74] | 94 [84, 98] | -32 | 0.00086 / 0.0043 | 50 |
| GPT-6.2 | 120 | 78 [65, 87] | 82 [69, 90] | -4 | 0.81 / 1 | 50 |
| GPT-6.2 | 240 | 66 [52, 78] | 88 [76, 94] | -22 | 0.019 / 0.077 | 50 |
| GPT-6.1 through OpenRouter | 120 | 80 [67, 89] | 100 [93, 100] | -20 | 0.002 / 0.0039 | 50 |
| GPT-6.1 through OpenRouter | 240 | 80 [67, 89] | 96 [87, 99] | -16 | 0.039 / 0.039 | 50 |

## Wrong remapped answers

Complete responses, all lengths. Adjacent value: the decoded digit is the correct one ± 1 (a carry error); encoded backwards: the written symbol is the correct digit encoded through the table read backwards. Chance for a random wrong digit: about 22% and 11%.

| Model | Wrong | No numeral | Other length | Same length | Wrong positions 1 / 2 / 3 / 4+ | Wrong digits | Adjacent value % | Encoded backwards % |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| GPT-4o | 250 | 13 | 154 | 83 | 1 / 3 / 11 / 68 | 4765 | 23 | 12 |
| GPT-4.1 | 234 | 11 | 155 | 68 | 3 / 6 / 13 / 46 | 3326 | 24 | 11 |
| GPT-5.6 | 65 | 0 | 0 | 65 | 14 / 19 / 18 / 14 | 281 | 31 | 12 |
| GPT-6.1 | 39 | 0 | 1 | 38 | 10 / 5 / 10 / 13 | 154 | 70 | 8 |
| GPT-6.2 | 49 | 0 | 3 | 46 | 16 / 16 / 9 / 5 | 110 | 39 | 12 |

## Direction of the table lookup (GPT-4o, GPT-4.1)

Complete remapped responses: final answers equal to the answer of backwards decoding (or of another reading), and operands whose first 4 decoded digits appear in the visible working.

| Model | Digits | Responses | Answer of backwards decoding | Answer of another reading | Operands | Working decodes backwards | Working decodes correctly |
|---|---:|---:|---:|---:|---:|---:|---:|
| GPT-4o | 4 | 50 | 24 | 0 | 100 | 65 | 2 |
| GPT-4o | 20 | 50 | 1 | 0 | 100 | 63 | 2 |
| GPT-4o | 60 | 50 | 0 | 0 | 100 | 44 | 4 |
| GPT-4o | 120 | 50 | 0 | 0 | 100 | 32 | 9 |
| GPT-4o | 240 | 50 | 0 | 0 | 100 | 37 | 7 |
| GPT-4.1 | 4 | 50 | 23 | 11 | 100 | 47 | 30 |
| GPT-4.1 | 20 | 50 | 1 | 5 | 100 | 27 | 57 |
| GPT-4.1 | 60 | 50 | 0 | 0 | 100 | 18 | 57 |
| GPT-4.1 | 120 | 50 | 0 | 0 | 100 | 11 | 60 |
| GPT-4.1 | 240 | 50 | 0 | 0 | 100 | 26 | 55 |

## GPT-6.2 against GPT-6.1

Same prompts; exact McNemar, unadjusted.

| GPT-6.1 run | Digits | Arm | Both | GPT-6.2 only | GPT-6.1 only | Neither | p |
|---|---:|---|---:|---:|---:|---:|---:|
| Azure | 4 | remapped | 50 | 0 | 0 | 0 | 1 |
| Azure | 4 | regular | 50 | 0 | 0 | 0 | 1 |
| Azure | 20 | remapped | 44 | 4 | 2 | 0 | 0.69 |
| Azure | 20 | regular | 49 | 0 | 1 | 0 | 1 |
| Azure | 60 | remapped | 29 | 2 | 19 | 0 | 0.00022 |
| Azure | 60 | regular | 47 | 0 | 3 | 0 | 0.25 |
| Azure | 120 | remapped | 28 | 11 | 8 | 3 | 0.65 |
| Azure | 120 | regular | 40 | 1 | 9 | 0 | 0.021 |
| Azure | 240 | remapped | 21 | 12 | 10 | 7 | 0.83 |
| Azure | 240 | regular | 42 | 2 | 6 | 0 | 0.29 |
| OpenRouter | 120 | remapped | 30 | 9 | 10 | 1 | 1 |
| OpenRouter | 120 | regular | 41 | 0 | 9 | 0 | 0.0039 |
| OpenRouter | 240 | remapped | 28 | 5 | 12 | 5 | 0.14 |
| OpenRouter | 240 | regular | 43 | 1 | 5 | 1 | 0.22 |

## Output tokens per response (mean)

| Model | Arm | 4 | 20 | 60 | 120 | 240 | Max |
|---|---|---:|---:|---:|---:|---:|---:|
| GPT-4o | remapped | 288 | 625 | 1,111 | 1,064 | 1,293 | 4,493 |
| GPT-4o | regular | 215 | 377 | 522 | 554 | 561 | 2,366 |
| GPT-4.1 | remapped | 330 | 1,008 | 2,750 | 2,864 | 2,516 | 9,140 |
| GPT-4.1 | regular | 118 | 1,197 | 498 | 634 | 676 | 3,205 |
| GPT-5.6 | remapped | 113 | 515 | 1,919 | 3,138 | 4,751 | 6,101 |
| GPT-5.6 | regular | 22 | 148 | 591 | 1,400 | 2,919 | 4,149 |
| GPT-6.1 | remapped | 88 | 382 | 925 | 1,662 | 3,023 | 4,003 |
| GPT-6.1 | regular | 12 | 133 | 384 | 917 | 1,733 | 2,665 |
| GPT-6.2 | remapped | 77 | 263 | 601 | 1,194 | 2,336 | 3,160 |
| GPT-6.2 | regular | 10 | 116 | 282 | 661 | 1,252 | 1,947 |
| GPT-6.1 through OpenRouter | remapped | – | – | – | 1,676 | 3,145 | 4,721 |
| GPT-6.1 through OpenRouter | regular | – | – | – | 895 | 1,726 | 2,831 |

Cut-off or empty responses: 0.

## Repeated prompts (GPT-6.1)

Five 120-digit problems, four calls per prompt, the reported call first. C correct, W wrong, X incomplete.

| Problem | Arm | Outcomes | Distinct answers |
|---:|---|---|---:|
| 1 | regular | CCCC | 1 |
| 1 | remapped | CCWC | 2 |
| 2 | regular | WCWC | 2 |
| 2 | remapped | CCWW | 3 |
| 3 | regular | CCCC | 1 |
| 3 | remapped | CCCC | 1 |
| 4 | regular | CCCC | 1 |
| 4 | remapped | CCCC | 1 |
| 5 | regular | CCCC | 1 |
| 5 | remapped | WCCW | 3 |
