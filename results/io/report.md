# Input/output experiment

240 problems (120 each at bases 10 and 36; DeepSeek V4 Pro: the first 60 per base). Decode-numeral counts both operands of every problem.

## Accuracy (%), pooled

| Model | Regular | Input | Output | Digit | Decode-numeral | Decode-expression | Encode-numeral |
|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen3.5-9B | 85 | 40 | 71 | 30 | 42 | 34 | 98 |
| Qwen3.5-27B | 96 | 85 | 75 | 56 | 99 | 94 | 100 |
| DeepSeek V4 Pro | 98 | 97 | 92 | 92 | 98 | 99 | 100 |

## Paired costs against Regular (pp)

Exact McNemar p; **bold**: significant after Holm over the nine pooled tests. Interaction A − B − C + D with a 95% problem-level bootstrap interval.

| Model | Scope | Input | Output | Digit | Interaction |
|---|---|---:|---:|---:|---:|
| Qwen3.5-9B | pooled | **-44.6** (p=2.6e-23) | **-13.3** (p=2.1e-05) | **-54.6** (p=4.9e-36) | +3.3 [-7.1, +14.2] |
| Qwen3.5-9B | base 10 | -55.0 | -0.8 | -59.2 | -3.3 [-15.8, +9.2] |
| Qwen3.5-9B | base 36 | -34.2 | -25.8 | -50.0 | +10.0 [-7.5, +26.7] |
| Qwen3.5-27B | pooled | **-11.7** (p=4.3e-06) | **-21.7** (p=3.1e-12) | **-40.4** (p=1.4e-24) | -7.1 [-17.1, +3.3] |
| Qwen3.5-27B | base 10 | +0.0 | -0.8 | -51.7 | -50.8 [-60.0, -41.7] |
| Qwen3.5-27B | base 36 | -23.3 | -42.5 | -29.2 | +36.7 [+22.5, +50.8] |
| DeepSeek V4 Pro | pooled | -0.8 (p=1) | -5.8 (p=0.039) | -5.0 (p=0.11) | +1.7 [-5.0, +7.5] |
| DeepSeek V4 Pro | base 10 | +0.0 | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| DeepSeek V4 Pro | base 36 | -1.7 | -11.7 | -10.0 | +3.3 [-8.3, +15.0] |

## Per base

Correct of n (%); cut off at the token limit / empty / invalid.

| Model | Base | Regular | Input | Output | Digit | Decode-numeral | Decode-expression | Encode-numeral |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen3.5-9B | 10 | 119/120 (99%); 0/0/0 | 53/120 (44%); 3/0/0 | 118/120 (98%); 0/0/0 | 48/120 (40%); 0/0/0 | 116/240 (48%); 0/0/0 | 45/120 (38%); 0/0/0 | 119/120 (99%); 0/0/0 |
| Qwen3.5-9B | 36 | 84/120 (70%); 2/0/0 | 43/120 (36%); 15/0/0 | 53/120 (44%); 9/0/0 | 24/120 (20%); 10/0/0 | 85/240 (35%); 0/0/0 | 36/120 (30%); 0/0/0 | 116/120 (97%); 0/0/0 |
| Qwen3.5-27B | 10 | 120/120 (100%); 0/0/0 | 120/120 (100%); 0/0/0 | 119/120 (99%); 0/0/0 | 58/120 (48%); 0/0/0 | 240/240 (100%); 0/0/0 | 120/120 (100%); 0/0/0 | 120/120 (100%); 0/0/0 |
| Qwen3.5-27B | 36 | 111/120 (92%); 0/0/0 | 83/120 (69%); 0/0/1 | 60/120 (50%); 0/0/0 | 76/120 (63%); 0/0/0 | 237/240 (99%); 0/0/0 | 106/120 (88%); 0/0/1 | 120/120 (100%); 0/0/0 |
| DeepSeek V4 Pro | 10 | 60/60 (100%); 0/0/0 | 60/60 (100%); 0/0/0 | 60/60 (100%); 0/0/0 | 60/60 (100%); 0/0/0 | 116/120 (97%); 0/0/0 | 60/60 (100%); 0/0/0 | 60/60 (100%); 0/0/0 |
| DeepSeek V4 Pro | 36 | 57/60 (95%); 3/0/1 | 56/60 (93%); 5/0/3 | 50/60 (83%); 15/0/6 | 51/60 (85%); 14/0/4 | 120/120 (100%); 0/0/0 | 59/60 (98%); 0/0/0 | 60/60 (100%); 0/0/0 |

## Controls: share of digits written correctly

| Model | Decode-numeral | Decode-expression | Encode-numeral |
|---|---:|---:|---:|
| Qwen3.5-9B | 53.6% | 70.3% | 99.3% |
| Qwen3.5-27B | 99.5% | 98.6% | 100.0% |
| DeepSeek V4 Pro | 98.3% | 99.9% | 100.0% |

## Wrong answers by named misreading

`decode=ok|none|backwards|spurious, encode=…`; controls: `copy`, `backwards`, `computed` (the expression was evaluated). `other`: no named misreading.

**Qwen3.5-9B**

- Regular: pooled: `other` 37; base 10: `other` 1; base 36: `other` 36
- Input: pooled: `other` 109, `decode=backwards,encode=ok` 34, `decode=none,encode=ok` 1; base 10: `other` 37, `decode=backwards,encode=ok` 29, `decode=none,encode=ok` 1; base 36: `other` 72, `decode=backwards,encode=ok` 5
- Output: pooled: `other` 62, `decode=spurious,encode=ok` 7; base 10: `other` 2; base 36: `other` 60, `decode=spurious,encode=ok` 7
- Digit: pooled: `other` 142, `decode=backwards,encode=ok` 23, `decode=backwards,encode=none` 1, `decode=ok,encode=backwards` 1, `decode=none,encode=ok` 1; base 10: `other` 54, `decode=backwards,encode=ok` 17, `decode=backwards,encode=none` 1; base 36: `other` 88, `decode=backwards,encode=ok` 6, `decode=ok,encode=backwards` 1, `decode=none,encode=ok` 1
- Decode-numeral: pooled: `backwards` 154, `other` 125; base 10: `backwards` 98, `other` 26; base 36: `other` 99, `backwards` 56
- Decode-expression: pooled: `other` 139, `backwards` 20; base 10: `other` 62, `backwards` 13; base 36: `other` 77, `backwards` 7
- Encode-numeral: pooled: `other` 5; base 10: `other` 1; base 36: `other` 4

**Qwen3.5-27B**

- Regular: pooled: `other` 9; base 36: `other` 9
- Input: pooled: `other` 32, `decode=backwards,encode=ok` 4, `decode=ok,encode=spurious` 1; base 36: `other` 32, `decode=backwards,encode=ok` 4, `decode=ok,encode=spurious` 1
- Output: pooled: `decode=spurious,encode=ok` 37, `other` 24; base 10: `other` 1; base 36: `decode=spurious,encode=ok` 37, `other` 23
- Digit: pooled: `other` 72, `decode=backwards,encode=ok` 33, `ambiguous` 1; base 10: `other` 33, `decode=backwards,encode=ok` 28, `ambiguous` 1; base 36: `other` 39, `decode=backwards,encode=ok` 5
- Decode-numeral: pooled: `other` 2, `backwards` 1; base 36: `other` 2, `backwards` 1
- Decode-expression: pooled: `other` 14; base 36: `other` 14

**DeepSeek V4 Pro**

- Regular: pooled: `other` 3; base 36: `other` 3
- Input: pooled: `other` 4; base 36: `other` 4
- Output: pooled: `other` 10; base 36: `other` 10
- Digit: pooled: `other` 9; base 36: `other` 9
- Decode-numeral: pooled: `backwards` 4; base 10: `backwards` 4
- Decode-expression: pooled: `other` 1; base 36: `other` 1

## Flipped table

Same items and mappings with the table written DISPLAYED -> ORDINARY; pooled accuracy and the exact McNemar p of the paired change.

| Model | Regular | Input | Output | Digit | Decode-numeral | Encode-numeral |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3.5-9B | 85% → 84% (p=0.87) | 40% → 77% (p=4.8e-18) | 71% → 26% (p=3e-27) | 30% → 37% (p=0.15) | 42% → 94% (p=7.5e-65) | 98% → 29% (p=1.9e-47) |
| Qwen3.5-27B | 96% → 98% (p=0.39) | 85% → 93% (p=0.0022) | 75% → 30% (p=7.3e-23) | 56% → 91% (p=1.7e-19) | 99% → 100% (p=0.5) | 100% → 95% (p=0.00049) |

## Writing out the reversed table

Responses with at least 3 distinct single-symbol pairs `x -> y` in the direction opposite to the prompt's table.

| Model | Table | Condition | Base | Reversed among correct | Reversed among wrong |
|---|---|---|---:|---:|---:|
| Qwen3.5-9B | benchmark | Input | 10 | 39 / 53 | 19 / 67 |
| Qwen3.5-9B | benchmark | Output | 10 | 0 / 118 | 0 / 2 |
| Qwen3.5-9B | benchmark | Digit | 10 | 35 / 48 | 29 / 72 |
| Qwen3.5-9B | benchmark | Decode-numeral | 10 | 9 / 116 | 1 / 124 |
| Qwen3.5-9B | benchmark | Encode-numeral | 10 | 0 / 119 | 0 / 1 |
| Qwen3.5-9B | benchmark | Input | 36 | 13 / 43 | 19 / 77 |
| Qwen3.5-9B | benchmark | Output | 36 | 1 / 53 | 16 / 67 |
| Qwen3.5-9B | benchmark | Digit | 36 | 13 / 24 | 27 / 96 |
| Qwen3.5-9B | benchmark | Decode-numeral | 36 | 15 / 85 | 15 / 155 |
| Qwen3.5-9B | benchmark | Encode-numeral | 36 | 0 / 116 | 1 / 4 |
| Qwen3.5-27B | benchmark | Input | 10 | 109 / 120 | 0 / 0 |
| Qwen3.5-27B | benchmark | Output | 10 | 0 / 119 | 0 / 1 |
| Qwen3.5-27B | benchmark | Digit | 10 | 43 / 58 | 12 / 62 |
| Qwen3.5-27B | benchmark | Decode-numeral | 10 | 129 / 240 | 0 / 0 |
| Qwen3.5-27B | benchmark | Encode-numeral | 10 | 0 / 120 | 0 / 0 |
| Qwen3.5-27B | benchmark | Input | 36 | 35 / 83 | 16 / 37 |
| Qwen3.5-27B | benchmark | Output | 36 | 22 / 60 | 31 / 60 |
| Qwen3.5-27B | benchmark | Digit | 36 | 29 / 76 | 9 / 44 |
| Qwen3.5-27B | benchmark | Decode-numeral | 36 | 24 / 237 | 2 / 3 |
| Qwen3.5-27B | benchmark | Encode-numeral | 36 | 0 / 120 | 0 / 0 |
| Qwen3.5-9B | flipped | Input | 10 | 0 / 118 | 0 / 2 |
| Qwen3.5-9B | flipped | Output | 10 | 23 / 36 | 7 / 84 |
| Qwen3.5-9B | flipped | Digit | 10 | 37 / 59 | 10 / 61 |
| Qwen3.5-9B | flipped | Decode-numeral | 10 | 0 / 240 | 0 / 0 |
| Qwen3.5-9B | flipped | Encode-numeral | 10 | 0 / 4 | 0 / 116 |
| Qwen3.5-9B | flipped | Input | 36 | 2 / 66 | 1 / 54 |
| Qwen3.5-9B | flipped | Output | 36 | 12 / 26 | 30 / 94 |
| Qwen3.5-9B | flipped | Digit | 36 | 11 / 29 | 28 / 91 |
| Qwen3.5-9B | flipped | Decode-numeral | 36 | 0 / 211 | 1 / 29 |
| Qwen3.5-9B | flipped | Encode-numeral | 36 | 36 / 65 | 10 / 55 |
| Qwen3.5-27B | flipped | Input | 10 | 0 / 120 | 0 / 0 |
| Qwen3.5-27B | flipped | Output | 10 | 12 / 19 | 0 / 101 |
| Qwen3.5-27B | flipped | Digit | 10 | 78 / 118 | 0 / 2 |
| Qwen3.5-27B | flipped | Decode-numeral | 10 | 0 / 240 | 0 / 0 |
| Qwen3.5-27B | flipped | Encode-numeral | 10 | 51 / 113 | 0 / 7 |
| Qwen3.5-27B | flipped | Input | 36 | 1 / 103 | 0 / 17 |
| Qwen3.5-27B | flipped | Output | 36 | 33 / 53 | 44 / 67 |
| Qwen3.5-27B | flipped | Digit | 36 | 49 / 101 | 8 / 19 |
| Qwen3.5-27B | flipped | Decode-numeral | 36 | 0 / 239 | 0 / 1 |
| Qwen3.5-27B | flipped | Encode-numeral | 36 | 65 / 115 | 3 / 5 |
