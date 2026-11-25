# Error analysis

Placebo: 20 random-permutation draws per wrong answer (seed 20261019); 95% CIs by problem-cluster bootstrap (2000 reps). Cells with fewer than 20 analysable wrong answers show counts only. Model-free tables: `model-free.md`. Floor cases (digit-remapped accuracy below 1%): GPT-4o, Gemma 3 27B IT.

Check: the Level 1 engine's correct prediction vs. the dataset answer: {'checked': 1200, 'mismatched': 0, 'examples': []}

## Composition of wrong answers

Analysable wrong = scored wrong and not excluded (invalid / truncated / unboxed / format). Categories: mapping = a digit or operator mapping hypothesis matches and the answer is not a near miss; overlap = both; slip = near miss, no hypothesis; procedure = only base / sign hypotheses; unexplained = neither. Digits b. / operator b. = share of mapping + overlap with digits read backwards / with only the operator read backwards. Placebo = share of wrong answers a fake mapping would classify as mapping.

| Model | Cond. | n | correct | excluded | wrong | mapping | overlap | slip | procedure | unexplained | digits b. | operator b. | placebo |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-6.1 | Regular | 300 | 299 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | — | — | — |
| GPT-6.1 | Operator | 300 | 298 | 0 | 2 | 0 | 0 | 1 | 0 | 1 | — | — | — |
| GPT-6.1 | Digit | 300 | 300 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | — | — |
| GPT-6.1 | Both | 300 | 299 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | — | — | — |
| GPT-6.1 | digit-remapped | 600 | 599 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | — | — | — |
| GPT-6.1 | no digit remapping | 600 | 597 | 0 | 3 | 0 | 0 | 2 | 0 | 1 | — | — | — |
| Gemini 4 Carbon | Regular | 300 | 299 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | — | — | — |
| Gemini 4 Carbon | Operator | 300 | 300 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | — | — |
| Gemini 4 Carbon | Digit | 300 | 298 | 0 | 2 | 0 | 0 | 2 | 0 | 0 | — | — | — |
| Gemini 4 Carbon | Both | 300 | 299 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | — | — | — |
| Gemini 4 Carbon | digit-remapped | 600 | 597 | 0 | 3 | 0 | 0 | 3 | 0 | 0 | — | — | — |
| Gemini 4 Carbon | no digit remapping | 600 | 599 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | — | — | — |
| GPT-5.6 | Regular | 300 | 299 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | — | — | — |
| GPT-5.6 | Operator | 300 | 294 | 0 | 6 | 0 | 0 | 4 | 0 | 2 | — | — | — |
| GPT-5.6 | Digit | 300 | 293 | 0 | 7 | 0 | 0 | 3 | 0 | 4 | — | — | — |
| GPT-5.6 | Both | 300 | 298 | 0 | 2 | 0 | 0 | 1 | 0 | 1 | — | — | — |
| GPT-5.6 | digit-remapped | 600 | 591 | 0 | 9 | 0 | 0 | 4 | 0 | 5 | — | — | — |
| GPT-5.6 | no digit remapping | 600 | 593 | 0 | 7 | 0 | 0 | 5 | 0 | 2 | — | — | — |
| DeepSeek V4 Pro | Regular | 300 | 300 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | — | — |
| DeepSeek V4 Pro | Operator | 300 | 289 | 0 | 11 | 11 | 0 | 0 | 0 | 0 | — | — | — |
| DeepSeek V4 Pro | Digit | 300 | 297 | 0 | 3 | 2 | 1 | 0 | 0 | 0 | — | — | — |
| DeepSeek V4 Pro | Both | 300 | 297 | 0 | 3 | 2 | 0 | 1 | 0 | 0 | — | — | — |
| DeepSeek V4 Pro | digit-remapped | 600 | 594 | 0 | 6 | 4 | 1 | 1 | 0 | 0 | — | — | — |
| DeepSeek V4 Pro | no digit remapping | 600 | 589 | 0 | 11 | 11 | 0 | 0 | 0 | 0 | — | — | — |
| GPT-5 | Regular | 300 | 299 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | — | — | — |
| GPT-5 | Operator | 300 | 287 | 0 | 13 | 13 | 0 | 0 | 0 | 0 | — | — | — |
| GPT-5 | Digit | 300 | 297 | 0 | 3 | 0 | 2 | 0 | 0 | 1 | — | — | — |
| GPT-5 | Both | 300 | 294 | 0 | 6 | 5 | 1 | 0 | 0 | 0 | — | — | — |
| GPT-5 | digit-remapped | 600 | 591 | 0 | 9 | 5 | 3 | 0 | 0 | 1 | — | — | — |
| GPT-5 | no digit remapping | 600 | 586 | 0 | 14 | 13 | 0 | 1 | 0 | 0 | — | — | — |
| GPT-6.2 | Regular | 300 | 299 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | — | — | — |
| GPT-6.2 | Operator | 300 | 295 | 0 | 5 | 1 | 0 | 3 | 0 | 1 | — | — | — |
| GPT-6.2 | Digit | 300 | 293 | 0 | 7 | 0 | 0 | 5 | 0 | 2 | — | — | — |
| GPT-6.2 | Both | 300 | 288 | unboxed 2 | 10 | 0 | 0 | 6 | 0 | 4 | — | — | — |
| GPT-6.2 | digit-remapped | 600 | 581 | unboxed 2 | 17 | 0 | 0 | 11 | 0 | 6 | — | — | — |
| GPT-6.2 | no digit remapping | 600 | 594 | 0 | 6 | 1 | 0 | 4 | 0 | 1 | — | — | — |
| Claude Sonnet 5.5 | Regular | 300 | 299 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | — | — | — |
| Claude Sonnet 5.5 | Operator | 300 | 294 | 0 | 6 | 5 | 0 | 0 | 0 | 1 | — | — | — |
| Claude Sonnet 5.5 | Digit | 300 | 289 | 0 | 11 | 3 | 2 | 3 | 0 | 3 | — | — | — |
| Claude Sonnet 5.5 | Both | 300 | 261 | unboxed 2 | 37 | 19 (51.4%) | 1 (2.7%) | 13 (35.1%) | 0 (0.0%) | 4 (10.8%) | 20.0% | 80.0% | 32.3% |
| Claude Sonnet 5.5 | digit-remapped | 600 | 550 | unboxed 2 | 48 | 22 (45.8%) | 3 (6.2%) | 16 (33.3%) | 0 (0.0%) | 7 (14.6%) | 36.0% | 64.0% | 31.1% |
| Claude Sonnet 5.5 | no digit remapping | 600 | 593 | 0 | 7 | 5 | 0 | 1 | 0 | 1 | — | — | — |
| GLM 5.2 | Regular | 300 | 299 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | — | — | — |
| GLM 5.2 | Operator | 300 | 254 | 0 | 46 | 43 (93.5%) | 0 (0.0%) | 1 (2.2%) | 0 (0.0%) | 2 (4.3%) | 0.0% | 100.0% | 52.8% |
| GLM 5.2 | Digit | 300 | 272 | invalid 1, truncated 2 | 25 | 9 (36.0%) | 8 (32.0%) | 3 (12.0%) | 0 (0.0%) | 5 (20.0%) | 100.0% | 0.0% | 13.6% |
| GLM 5.2 | Both | 300 | 266 | invalid 1, truncated 6 | 27 | 18 (66.7%) | 5 (18.5%) | 2 (7.4%) | 0 (0.0%) | 2 (7.4%) | 60.9% | 30.4% | 27.2% |
| GLM 5.2 | digit-remapped | 600 | 538 | invalid 2, truncated 8 | 52 | 27 (51.9%) | 13 (25.0%) | 5 (9.6%) | 0 (0.0%) | 7 (13.5%) | 77.5% | 17.5% | 20.7% |
| GLM 5.2 | no digit remapping | 600 | 553 | 0 | 47 | 43 (91.5%) | 0 (0.0%) | 2 (4.3%) | 0 (0.0%) | 2 (4.3%) | 0.0% | 100.0% | 51.7% |
| DeepSeek R1-0528 | Regular | 300 | 288 | invalid 1, truncated 1 | 10 | 0 | 0 | 4 | 0 | 6 | — | — | — |
| DeepSeek R1-0528 | Operator | 300 | 273 | invalid 1 | 26 | 17 (65.4%) | 0 (0.0%) | 4 (15.4%) | 0 (0.0%) | 5 (19.2%) | 0.0% | 94.1% | 38.1% |
| DeepSeek R1-0528 | Digit | 300 | 277 | invalid 1 | 22 | 14 (63.6%) | 2 (9.1%) | 3 (13.6%) | 0 (0.0%) | 3 (13.6%) | 100.0% | 0.0% | 2.7% |
| DeepSeek R1-0528 | Both | 300 | 244 | unboxed 1 | 55 | 46 (83.6%) | 1 (1.8%) | 0 (0.0%) | 0 (0.0%) | 8 (14.5%) | 21.3% | 74.5% | 36.2% |
| DeepSeek R1-0528 | digit-remapped | 600 | 521 | invalid 1, unboxed 1 | 77 | 60 (77.9%) | 3 (3.9%) | 3 (3.9%) | 0 (0.0%) | 11 (14.3%) | 41.3% | 55.6% | 26.6% |
| DeepSeek R1-0528 | no digit remapping | 600 | 561 | invalid 2, truncated 1 | 36 | 17 (47.2%) | 0 (0.0%) | 8 (22.2%) | 0 (0.0%) | 11 (30.6%) | 0.0% | 94.1% | 27.5% |
| Claude Sonnet 5 | Regular | 300 | 295 | invalid 1 | 4 | 0 | 0 | 3 | 0 | 1 | — | — | — |
| Claude Sonnet 5 | Operator | 300 | 271 | invalid 2 | 27 | 24 (88.9%) | 0 (0.0%) | 1 (3.7%) | 0 (0.0%) | 2 (7.4%) | 0.0% | 100.0% | 54.8% |
| Claude Sonnet 5 | Digit | 300 | 237 | invalid 26 | 37 | 10 (27.0%) | 6 (16.2%) | 12 (32.4%) | 0 (0.0%) | 9 (24.3%) | 100.0% | 0.0% | 7.4% |
| Claude Sonnet 5 | Both | 300 | 234 | invalid 27 | 39 | 19 (48.7%) | 5 (12.8%) | 10 (25.6%) | 0 (0.0%) | 5 (12.8%) | 62.5% | 25.0% | 16.5% |
| Claude Sonnet 5 | digit-remapped | 600 | 471 | invalid 53 | 76 | 29 (38.2%) | 11 (14.5%) | 22 (28.9%) | 0 (0.0%) | 14 (18.4%) | 77.5% | 15.0% | 12.1% |
| Claude Sonnet 5 | no digit remapping | 600 | 566 | invalid 3 | 31 | 24 (77.4%) | 0 (0.0%) | 4 (12.9%) | 0 (0.0%) | 3 (9.7%) | 0.0% | 100.0% | 47.7% |
| Qwen4 Max | Regular | 300 | 300 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | — | — |
| Qwen4 Max | Operator | 300 | 164 | unboxed 1 | 135 | 123 (91.1%) | 2 (1.5%) | 0 (0.0%) | 0 (0.0%) | 10 (7.4%) | 0.0% | 97.6% | 56.6% |
| Qwen4 Max | Digit | 300 | 259 | 0 | 41 | 14 (34.1%) | 7 (17.1%) | 14 (34.1%) | 0 (0.0%) | 6 (14.6%) | 95.2% | 0.0% | 9.1% |
| Qwen4 Max | Both | 300 | 201 | unboxed 1 | 98 | 69 (70.4%) | 6 (6.1%) | 10 (10.2%) | 0 (0.0%) | 13 (13.3%) | 9.3% | 84.0% | 39.8% |
| Qwen4 Max | digit-remapped | 600 | 460 | unboxed 1 | 139 | 83 (59.7%) | 13 (9.4%) | 24 (17.3%) | 0 (0.0%) | 19 (13.7%) | 28.1% | 65.6% | 30.8% |
| Qwen4 Max | no digit remapping | 600 | 464 | unboxed 1 | 135 | 123 (91.1%) | 2 (1.5%) | 0 (0.0%) | 0 (0.0%) | 10 (7.4%) | 0.0% | 97.6% | 56.6% |
| MiniMax M3 | Regular | 300 | 264 | invalid 1 | 35 | 0 (0.0%) | 0 (0.0%) | 25 (71.4%) | 3 (8.6%) | 7 (20.0%) | — | — | 0.0% |
| MiniMax M3 | Operator | 300 | 164 | truncated 1, unboxed 1 | 134 | 86 (64.2%) | 2 (1.5%) | 16 (11.9%) | 2 (1.5%) | 28 (20.9%) | 0.0% | 97.7% | 37.9% |
| MiniMax M3 | Digit | 300 | 167 | invalid 1, unboxed 5 | 127 | 32 (25.2%) | 20 (15.7%) | 26 (20.5%) | 1 (0.8%) | 48 (37.8%) | 100.0% | 0.0% | 9.6% |
| MiniMax M3 | Both | 300 | 104 | invalid 4, unboxed 4 | 188 | 78 (41.5%) | 7 (3.7%) | 9 (4.8%) | 1 (0.5%) | 93 (49.5%) | 54.1% | 44.7% | 13.9% |
| MiniMax M3 | digit-remapped | 600 | 271 | invalid 5, unboxed 9 | 315 | 110 (34.9%) | 27 (8.6%) | 35 (11.1%) | 2 (0.6%) | 141 (44.8%) | 71.5% | 27.7% | 12.2% |
| MiniMax M3 | no digit remapping | 600 | 428 | invalid 1, truncated 1, unboxed 1 | 169 | 86 (50.9%) | 2 (1.2%) | 41 (24.3%) | 5 (3.0%) | 35 (20.7%) | 0.0% | 97.7% | 30.0% |
| DeepSeek V3-0324 | Regular | 300 | 266 | unboxed 2 | 32 | 0 (0.0%) | 0 (0.0%) | 10 (31.2%) | 0 (0.0%) | 22 (68.8%) | — | — | 0.0% |
| DeepSeek V3-0324 | Operator | 300 | 196 | invalid 1, truncated 1 | 102 | 93 (91.2%) | 2 (2.0%) | 2 (2.0%) | 0 (0.0%) | 5 (4.9%) | 0.0% | 88.4% | 54.7% |
| DeepSeek V3-0324 | Digit | 300 | 142 | unboxed 1 | 157 | 104 (66.2%) | 24 (15.3%) | 4 (2.5%) | 0 (0.0%) | 25 (15.9%) | 97.7% | 0.0% | 6.8% |
| DeepSeek V3-0324 | Both | 300 | 87 | unboxed 1 | 212 | 128 (60.4%) | 15 (7.1%) | 7 (3.3%) | 0 (0.0%) | 62 (29.2%) | 72.0% | 23.1% | 13.9% |
| DeepSeek V3-0324 | digit-remapped | 600 | 229 | unboxed 2 | 369 | 232 (62.9%) | 39 (10.6%) | 11 (3.0%) | 0 (0.0%) | 87 (23.6%) | 84.1% | 12.2% | 10.9% |
| DeepSeek V3-0324 | no digit remapping | 600 | 462 | invalid 1, truncated 1, unboxed 2 | 134 | 93 (69.4%) | 2 (1.5%) | 12 (9.0%) | 0 (0.0%) | 27 (20.1%) | 0.0% | 88.4% | 41.6% |
| Qwen3.5-9B | Regular | 300 | 267 | truncated 1 | 32 | 0 (0.0%) | 0 (0.0%) | 16 (50.0%) | 0 (0.0%) | 16 (50.0%) | — | — | 0.0% |
| Qwen3.5-9B | Operator | 300 | 141 | truncated 1 | 158 | 104 (65.8%) | 1 (0.6%) | 12 (7.6%) | 0 (0.0%) | 41 (25.9%) | 0.0% | 88.6% | 36.5% |
| Qwen3.5-9B | Digit | 300 | 88 | invalid 1, unboxed 2 | 209 | 89 (42.6%) | 10 (4.8%) | 15 (7.2%) | 3 (1.4%) | 92 (44.0%) | 96.0% | 0.0% | 4.5% |
| Qwen3.5-9B | Both | 300 | 42 | invalid 2, truncated 3, unboxed 2 | 251 | 102 (40.6%) | 12 (4.8%) | 5 (2.0%) | 0 (0.0%) | 132 (52.6%) | 45.6% | 41.2% | 15.1% |
| Qwen3.5-9B | digit-remapped | 600 | 130 | invalid 3, truncated 3, unboxed 4 | 460 | 191 (41.5%) | 22 (4.8%) | 20 (4.3%) | 3 (0.7%) | 224 (48.7%) | 69.0% | 22.1% | 10.3% |
| Qwen3.5-9B | no digit remapping | 600 | 408 | truncated 2 | 190 | 104 (54.7%) | 1 (0.5%) | 28 (14.7%) | 0 (0.0%) | 57 (30.0%) | 0.0% | 88.6% | 30.3% |
| GPT-4.1 | Regular | 300 | 203 | 0 | 97 | 0 (0.0%) | 0 (0.0%) | 21 (21.6%) | 0 (0.0%) | 76 (78.4%) | — | — | 0.0% |
| GPT-4.1 | Operator | 300 | 114 | unboxed 19 | 167 | 98 (58.7%) | 3 (1.8%) | 10 (6.0%) | 0 (0.0%) | 56 (33.5%) | 0.0% | 97.0% | 32.8% |
| GPT-4.1 | Digit | 300 | 32 | invalid 3, unboxed 7 | 258 | 108 (41.9%) | 21 (8.1%) | 6 (2.3%) | 2 (0.8%) | 121 (46.9%) | 96.1% | 0.0% | 4.2% |
| GPT-4.1 | Both | 300 | 16 | invalid 3, truncated 1, unboxed 11 | 269 | 117 (43.5%) | 8 (3.0%) | 6 (2.2%) | 1 (0.4%) | 137 (50.9%) | 64.8% | 28.8% | 10.3% |
| GPT-4.1 | digit-remapped | 600 | 48 | invalid 6, truncated 1, unboxed 18 | 527 | 225 (42.7%) | 29 (5.5%) | 12 (2.3%) | 3 (0.6%) | 258 (49.0%) | 80.7% | 14.2% | 7.3% |
| GPT-4.1 | no digit remapping | 600 | 317 | unboxed 19 | 264 | 98 (37.1%) | 3 (1.1%) | 31 (11.7%) | 0 (0.0%) | 132 (50.0%) | 0.0% | 97.0% | 20.7% |
| GPT-4o | Regular | 300 | 169 | unboxed 1 | 130 | 0 (0.0%) | 0 (0.0%) | 26 (20.0%) | 0 (0.0%) | 104 (80.0%) | — | — | 0.0% |
| GPT-4o | Operator | 300 | 70 | invalid 3, unboxed 9 | 218 | 84 (38.5%) | 2 (0.9%) | 13 (6.0%) | 0 (0.0%) | 119 (54.6%) | 0.0% | 96.5% | 22.2% |
| GPT-4o | Digit | 300 | 2 | unboxed 3 | 295 | 92 (31.2%) | 6 (2.0%) | 10 (3.4%) | 0 (0.0%) | 187 (63.4%) | 96.9% | 0.0% | 3.5% |
| GPT-4o | Both | 300 | 1 | invalid 4, unboxed 4 | 291 | 91 (31.3%) | 2 (0.7%) | 1 (0.3%) | 0 (0.0%) | 197 (67.7%) | 72.0% | 18.3% | 7.3% |
| GPT-4o | digit-remapped | 600 | 3 | invalid 4, unboxed 7 | 586 | 183 (31.2%) | 8 (1.4%) | 11 (1.9%) | 0 (0.0%) | 384 (65.5%) | 84.8% | 8.9% | 5.4% |
| GPT-4o | no digit remapping | 600 | 239 | invalid 3, unboxed 10 | 348 | 84 (24.1%) | 2 (0.6%) | 39 (11.2%) | 0 (0.0%) | 223 (64.1%) | 0.0% | 96.5% | 13.9% |
| Gemma 3 27B IT | Regular | 300 | 129 | invalid 11, truncated 7, unboxed 1 | 152 | 0 (0.0%) | 0 (0.0%) | 23 (15.1%) | 0 (0.0%) | 129 (84.9%) | — | — | 0.0% |
| Gemma 3 27B IT | Operator | 300 | 2 | invalid 4, truncated 12, unboxed 11 | 271 | 119 (43.9%) | 3 (1.1%) | 1 (0.4%) | 0 (0.0%) | 148 (54.6%) | 0.0% | 34.4% | 25.0% |
| Gemma 3 27B IT | Digit | 300 | 1 | truncated 10, unboxed 8 | 281 | 64 (22.8%) | 5 (1.8%) | 1 (0.4%) | 0 (0.0%) | 211 (75.1%) | 56.5% | 0.0% | 3.3% |
| Gemma 3 27B IT | Both | 300 | 0 | invalid 10, truncated 12, unboxed 7 | 271 | 87 (32.1%) | 0 (0.0%) | 1 (0.4%) | 0 (0.0%) | 183 (67.5%) | 47.1% | 3.4% | 6.5% |
| Gemma 3 27B IT | digit-remapped | 600 | 1 | invalid 10, truncated 22, unboxed 15 | 552 | 151 (27.4%) | 5 (0.9%) | 2 (0.4%) | 0 (0.0%) | 394 (71.4%) | 51.3% | 1.9% | 4.8% |
| Gemma 3 27B IT | no digit remapping | 600 | 131 | invalid 15, truncated 19, unboxed 12 | 423 | 119 (28.1%) | 3 (0.7%) | 24 (5.7%) | 0 (0.0%) | 277 (65.5%) | 0.0% | 34.4% | 16.0% |

## H1 — backwards reading above chance (Digit + Both pooled)

| Model | n wrong | Real | Placebo | Excess [95% CI] | H1 |
|---|---:|---:|---:|---|---|
| GPT-6.1 | 1 | — | — | — | not tested (n < 20) |
| Gemini 4 Carbon | 3 | — | — | — | not tested (n < 20) |
| GPT-5.6 | 9 | — | — | — | not tested (n < 20) |
| DeepSeek V4 Pro | 6 | — | — | — | not tested (n < 20) |
| GPT-5 | 9 | — | — | — | not tested (n < 20) |
| GPT-6.2 | 17 | — | — | — | not tested (n < 20) |
| Claude Sonnet 5.5 | 48 | 18.8% | 12.0% | 6.8% [-2.4%, 18.3%] | FAILS |
| GLM 5.2 | 52 | 59.6% | 10.3% | 49.3% [36.1%, 61.1%] | holds |
| DeepSeek R1-0528 | 77 | 33.8% | 1.6% | 32.2% [21.9%, 42.6%] | holds |
| Claude Sonnet 5 | 76 | 40.8% | 5.7% | 35.1% [23.9%, 46.8%] | holds |
| Qwen4 Max | 139 | 19.4% | 4.1% | 15.3% [9.9%, 21.2%] | holds |
| MiniMax M3 | 315 | 31.1% | 5.4% | 25.7% [20.6%, 30.7%] | holds |
| DeepSeek V3-0324 | 369 | 61.8% | 4.4% | 57.4% [52.3%, 62.0%] | holds |
| Qwen3.5-9B | 460 | 32.0% | 3.0% | 28.9% [24.7%, 33.1%] | holds |
| GPT-4.1 | 527 | 38.9% | 2.9% | 36.0% [31.6%, 40.4%] | holds |
| GPT-4o | 586 | 27.6% | 2.3% | 25.4% [21.5%, 29.6%] | holds |
| Gemma 3 27B IT | 552 | 14.5% | 1.8% | 12.7% [9.4%, 15.9%] | holds |

## H2 — slip share vs. accuracy (Digit + Both)

Primary = slip / analysable wrong (overlap not counted); upper = (slip + overlap) / analysable wrong.

| Model | accuracy | n wrong | primary [95% CI] | upper [95% CI] | n wrong (+, −) | primary (+, −) | upper (+, −) |
|---|---:|---:|---|---|---:|---:|---:|
| GPT-6.1 | 99.8% | 1 | — | — | 0 | — | — |
| Gemini 4 Carbon | 99.5% | 3 | — | — | 1 | — | — |
| GPT-5.6 | 98.5% | 9 | — | — | 5 | — | — |
| DeepSeek V4 Pro | 99.0% | 6 | — | — | 5 | — | — |
| GPT-5 | 98.5% | 9 | — | — | 4 | — | — |
| GPT-6.2 | 96.8% | 17 | — | — | 4 | — | — |
| Claude Sonnet 5.5 | 91.7% | 48 | 33.3% [20.0%, 47.1%] | 39.6% [25.5%, 55.1%] | 23 | 34.8% [13.6%, 56.5%] | 34.8% [14.3%, 56.5%] |
| GLM 5.2 | 89.7% | 52 | 9.6% [1.9%, 18.5%] | 34.6% [22.0%, 48.1%] | 36 | 11.1% [2.6%, 22.9%] | 44.4% [27.8%, 60.0%] |
| DeepSeek R1-0528 | 86.8% | 77 | 3.9% [0.0%, 8.8%] | 7.8% [2.6%, 14.1%] | 46 | 4.3% [0.0%, 11.1%] | 10.9% [2.2%, 20.0%] |
| Claude Sonnet 5 | 78.5% | 76 | 28.9% [18.2%, 40.0%] | 43.4% [32.0%, 55.8%] | 48 | 31.2% [16.7%, 45.8%] | 54.2% [38.8%, 70.2%] |
| Qwen4 Max | 76.7% | 139 | 17.3% [10.9%, 24.3%] | 26.6% [19.1%, 34.2%] | 67 | 16.4% [7.7%, 26.6%] | 32.8% [21.5%, 44.8%] |
| MiniMax M3 | 45.2% | 315 | 11.1% [7.6%, 14.6%] | 19.7% [15.7%, 24.1%] | 163 | 8.6% [4.7%, 13.0%] | 23.3% [17.4%, 29.9%] |
| DeepSeek V3-0324 | 38.2% | 369 | 3.0% [1.4%, 4.8%] | 13.6% [10.1%, 17.1%] | 177 | 3.4% [1.1%, 6.3%] | 19.8% [14.0%, 26.0%] |
| Qwen3.5-9B | 21.7% | 460 | 4.3% [2.6%, 6.4%] | 9.1% [6.6%, 12.0%] | 220 | 4.1% [1.8%, 6.8%] | 13.2% [9.0%, 17.7%] |
| GPT-4.1 | 8.0% | 527 | 2.3% [1.1%, 3.8%] | 7.8% [5.6%, 10.4%] | 255 | 0.8% [0.0%, 2.0%] | 10.6% [6.8%, 14.7%] |
| GPT-4o | 0.5% | 586 | 1.9% [0.9%, 3.2%] | 3.2% [1.9%, 4.7%] | 292 | 2.7% [1.0%, 5.1%] | 4.5% [2.1%, 7.1%] |
| Gemma 3 27B IT | 0.2% | 552 | 0.4% [0.0%, 0.9%] | 1.3% [0.4%, 2.3%] | 284 | 0.7% [0.0%, 1.8%] | 2.5% [0.7%, 4.3%] |

Spearman ρ (accuracy vs. share) over the models outside the floor cases with at least 20 wrong answers; one-sided permutation p (exact up to 9 models, Monte Carlo above):

- primary: ρ = 0.65, p = 0.033 (n = 9)
- upper: ρ = 0.67, p = 0.029 (n = 9)
- primary_addsub: ρ = 0.80, p = 0.007 (n = 9)
- upper_addsub: ρ = 0.65, p = 0.033 (n = 9)

## H3 — the largest mapping family (Digit + Both pooled)

| Model | n wrong | backwards reading (any) | decode=none | encode=none/backwards | operator=none | operator=backwards | base | largest | H3 |
|---|---:|---|---|---|---|---|---|---|---|
| GPT-6.1 | 1 | — | — | — | — | — | — | — | not tested |
| Gemini 4 Carbon | 3 | — | — | — | — | — | — | — | not tested |
| GPT-5.6 | 9 | — | — | — | — | — | — | — | not tested |
| DeepSeek V4 Pro | 6 | — | — | — | — | — | — | — | not tested |
| GPT-5 | 9 | — | — | — | — | — | — | — | not tested |
| GPT-6.2 | 17 | — | — | — | — | — | — | — | not tested |
| Claude Sonnet 5.5 | 48 | 6.8% [-2.6%, 17.8%] | 0.0% [0.0%, 0.0%] | -0.6% [-1.2%, -0.1%] | -8.3% [-12.5%, -4.4%] | 26.2% [15.6%, 37.9%] | 0.0% [0.0%, 0.0%] | operator=backwards | — (H1 fails) |
| GLM 5.2 | 52 | 49.3% [36.3%, 61.8%] | -0.4% [-0.9%, 0.0%] | -1.2% [-2.1%, -0.4%] | -1.7% [-5.5%, 3.3%] | 13.8% [5.4%, 23.4%] | 0.0% [0.0%, 0.0%] | backwards reading (any) | holds |
| DeepSeek R1-0528 | 77 | 32.2% [22.2%, 42.4%] | 0.0% [0.0%, 0.0%] | 1.1% [-0.4%, 3.9%] | -7.7% [-11.3%, -3.5%] | 38.8% [29.2%, 48.7%] | 0.0% [0.0%, 0.0%] | operator=backwards | FAILS |
| Claude Sonnet 5 | 76 | 35.1% [23.8%, 47.3%] | -0.2% [-0.6%, 0.0%] | -2.0% [-3.4%, -0.8%] | 1.4% [-1.8%, 5.8%] | 5.7% [1.0%, 11.1%] | 0.0% [0.0%, 0.0%] | backwards reading (any) | holds |
| Qwen4 Max | 139 | 15.3% [9.7%, 21.1%] | 1.3% [-0.2%, 3.4%] | 0.5% [-1.1%, 2.6%] | -7.4% [-10.5%, -4.1%] | 34.8% [28.5%, 41.2%] | 0.0% [0.0%, 0.0%] | operator=backwards | FAILS |
| MiniMax M3 | 315 | 25.7% [21.0%, 30.6%] | 0.4% [-0.3%, 1.4%] | 0.5% [-0.8%, 1.9%] | -2.2% [-3.2%, -1.3%] | 11.1% [8.2%, 14.6%] | 0.0% [0.0%, 0.0%] | backwards reading (any) | holds |
| DeepSeek V3-0324 | 369 | 57.4% [52.7%, 62.5%] | -0.1% [-0.5%, 0.7%] | 0.2% [-0.9%, 1.6%] | -1.5% [-2.6%, -0.5%] | 11.5% [8.7%, 14.7%] | 0.0% [0.0%, 0.0%] | backwards reading (any) | holds |
| Qwen3.5-9B | 460 | 28.9% [24.9%, 33.3%] | 0.6% [-0.1%, 1.5%] | 0.2% [-0.6%, 1.1%] | -0.4% [-1.7%, 1.0%] | 12.1% [9.4%, 14.9%] | 0.0% [0.0%, 0.0%] | backwards reading (any) | holds |
| GPT-4.1 | 527 | 36.0% [31.5%, 40.7%] | 1.4% [0.3%, 2.5%] | -0.5% [-1.2%, 0.2%] | 0.2% [-0.9%, 1.4%] | 12.2% [9.7%, 14.8%] | 0.0% [0.0%, 0.0%] | backwards reading (any) | holds |
| GPT-4o | 586 | 25.4% [21.2%, 29.6%] | 0.2% [-0.3%, 1.0%] | 0.1% [-0.7%, 1.0%] | 0.7% [-0.2%, 1.7%] | 8.2% [6.2%, 10.3%] | 0.0% [0.0%, 0.0%] | backwards reading (any) | holds |
| Gemma 3 27B IT | 552 | 12.7% [9.5%, 16.1%] | 8.7% [6.2%, 11.1%] | 1.3% [0.0%, 2.6%] | 9.8% [7.7%, 12.2%] | 2.5% [1.1%, 4.1%] | 0.0% [0.0%, 0.0%] | backwards reading (any) | holds |

## H4 — operator read backwards (Operator condition)

Placebo: each wrong operator reading replaced by a random wrong operator.

| Model | n wrong | operator=backwards: real, placebo, excess [95% CI] | operator=none: real, placebo, excess [95% CI] | H4 |
|---|---:|---|---|---|
| GPT-6.1 | 2 | — | — | not tested (n < 20) |
| Gemini 4 Carbon | 0 | — | — | not tested (n < 20) |
| GPT-5.6 | 6 | — | — | not tested (n < 20) |
| DeepSeek V4 Pro | 11 | — | — | not tested (n < 20) |
| GPT-5 | 13 | — | — | not tested (n < 20) |
| GPT-6.2 | 5 | — | — | not tested (n < 20) |
| Claude Sonnet 5.5 | 6 | — | — | not tested (n < 20) |
| GLM 5.2 | 46 | 93.5%, 21.6%, 71.8% [65.2%, 77.3%] | 0.0%, 20.1%, -20.1% [-23.3%, -17.1%] | holds |
| DeepSeek R1-0528 | 26 | 61.5%, 16.2%, 45.4% [29.6%, 60.0%] | 3.8%, 13.5%, -9.6% [-16.7%, -0.4%] | holds |
| Claude Sonnet 5 | 27 | 88.9%, 20.7%, 68.1% [56.7%, 77.4%] | 0.0%, 21.5%, -21.5% [-25.7%, -17.4%] | holds |
| Qwen4 Max | 135 | 90.4%, 22.9%, 67.5% [62.0%, 72.3%] | 2.2%, 23.1%, -20.9% [-23.7%, -17.6%] | holds |
| MiniMax M3 | 134 | 64.2%, 15.0%, 49.2% [42.4%, 56.0%] | 0.7%, 15.0%, -14.2% [-16.8%, -11.5%] | holds |
| DeepSeek V3-0324 | 102 | 82.4%, 22.4%, 60.0% [53.1%, 66.6%] | 9.8%, 21.4%, -11.6% [-17.0%, -5.5%] | holds |
| Qwen3.5-9B | 158 | 58.9%, 14.9%, 43.9% [37.6%, 50.5%] | 7.6%, 14.0%, -6.4% [-10.5%, -2.1%] | holds |
| GPT-4.1 | 167 | 58.7%, 13.2%, 45.5% [39.2%, 51.2%] | 1.8%, 12.8%, -11.0% [-13.5%, -8.5%] | holds |
| GPT-4o | 218 | 38.1%, 9.3%, 28.8% [23.9%, 33.6%] | 1.4%, 8.5%, -7.2% [-9.3%, -4.8%] | holds |
| Gemma 3 27B IT | 271 | 15.5%, 10.1%, 5.4% [1.5%, 9.5%] | 29.2%, 9.5%, 19.7% [15.1%, 24.4%] | holds |

## Overlap check: are near misses matched by real mappings more than by fake ones?

Digit + Both near misses that are not procedure errors. A clear excess = overlaps are mostly genuine mapping errors; no excess = mostly slips that a mapping happens to fit.

| Model | n near misses | real mapping match | placebo | excess [95% CI] |
|---|---:|---:|---:|---|
| Gemini 4 Carbon | 3 | — | — | — |
| panel (without floor cases) | 331 | 49.5% | 15.0% | 34.6% [28.7%, 40.1%] |
| GPT-5.6 | 4 | — | — | — |
| DeepSeek V4 Pro | 2 | — | — | — |
| GPT-5 | 3 | — | — | — |
| GPT-6.2 | 11 | — | — | — |
| Claude Sonnet 5.5 | 19 | — | — | — |
| GLM 5.2 | 18 | — | — | — |
| DeepSeek R1-0528 | 6 | — | — | — |
| Claude Sonnet 5 | 33 | 33.3% | 9.8% | 23.5% [9.3%, 41.1%] |
| Qwen4 Max | 37 | 35.1% | 11.2% | 23.9% [10.3%, 39.6%] |
| MiniMax M3 | 62 | 43.5% | 15.6% | 28.0% [16.9%, 38.8%] |
| DeepSeek V3-0324 | 50 | 78.0% | 17.3% | 60.7% [48.7%, 71.2%] |
| Qwen3.5-9B | 42 | 52.4% | 15.7% | 36.7% [22.8%, 50.3%] |
| GPT-4.1 | 41 | 70.7% | 17.7% | 53.0% [39.0%, 66.8%] |
| GPT-4o | 19 | — | — | — |
| Gemma 3 27B IT | 7 | — | — | — |

## Near misses by operation (Digit + Both, counts)

| Model | Op | n wrong | near miss | slip | overlap |
|---|---|---:|---:|---:|---:|
| GPT-6.1 | * | 1 | 0 | 0 | 0 |
| Gemini 4 Carbon | - | 1 | 1 | 1 | 0 |
| Gemini 4 Carbon | * | 2 | 2 | 2 | 0 |
| GPT-5.6 | + | 1 | 1 | 1 | 0 |
| GPT-5.6 | - | 4 | 1 | 1 | 0 |
| GPT-5.6 | * | 2 | 1 | 1 | 0 |
| GPT-5.6 | / | 2 | 1 | 1 | 0 |
| DeepSeek V4 Pro | + | 3 | 2 | 1 | 1 |
| DeepSeek V4 Pro | - | 2 | 0 | 0 | 0 |
| DeepSeek V4 Pro | / | 1 | 0 | 0 | 0 |
| GPT-5 | + | 1 | 1 | 0 | 1 |
| GPT-5 | - | 3 | 2 | 0 | 2 |
| GPT-5 | * | 3 | 0 | 0 | 0 |
| GPT-5 | / | 2 | 0 | 0 | 0 |
| GPT-6.2 | + | 3 | 3 | 3 | 0 |
| GPT-6.2 | - | 1 | 0 | 0 | 0 |
| GPT-6.2 | * | 13 | 8 | 8 | 0 |
| Claude Sonnet 5.5 | + | 10 | 3 | 3 | 0 |
| Claude Sonnet 5.5 | - | 13 | 5 | 5 | 0 |
| Claude Sonnet 5.5 | * | 13 | 3 | 3 | 0 |
| Claude Sonnet 5.5 | / | 12 | 8 | 5 | 3 |
| GLM 5.2 | + | 21 | 7 | 1 | 6 |
| GLM 5.2 | - | 15 | 9 | 3 | 6 |
| GLM 5.2 | * | 13 | 0 | 0 | 0 |
| GLM 5.2 | / | 3 | 2 | 1 | 1 |
| DeepSeek R1-0528 | + | 26 | 2 | 2 | 0 |
| DeepSeek R1-0528 | - | 20 | 3 | 0 | 3 |
| DeepSeek R1-0528 | * | 21 | 1 | 1 | 0 |
| DeepSeek R1-0528 | / | 10 | 0 | 0 | 0 |
| Claude Sonnet 5 | + | 20 | 11 | 7 | 4 |
| Claude Sonnet 5 | - | 28 | 15 | 8 | 7 |
| Claude Sonnet 5 | * | 24 | 5 | 5 | 0 |
| Claude Sonnet 5 | / | 4 | 2 | 2 | 0 |
| Qwen4 Max | + | 32 | 10 | 4 | 6 |
| Qwen4 Max | - | 35 | 12 | 7 | 5 |
| Qwen4 Max | * | 52 | 12 | 12 | 0 |
| Qwen4 Max | / | 20 | 3 | 1 | 2 |
| MiniMax M3 | + | 87 | 22 | 11 | 11 |
| MiniMax M3 | - | 76 | 17 | 3 | 13 |
| MiniMax M3 | * | 90 | 9 | 9 | 0 |
| MiniMax M3 | / | 62 | 15 | 12 | 3 |
| DeepSeek V3-0324 | + | 88 | 17 | 4 | 13 |
| DeepSeek V3-0324 | - | 89 | 18 | 2 | 16 |
| DeepSeek V3-0324 | * | 84 | 3 | 3 | 0 |
| DeepSeek V3-0324 | / | 108 | 12 | 2 | 10 |
| Qwen3.5-9B | + | 111 | 15 | 7 | 8 |
| Qwen3.5-9B | - | 109 | 14 | 2 | 12 |
| Qwen3.5-9B | * | 128 | 5 | 5 | 0 |
| Qwen3.5-9B | / | 112 | 8 | 6 | 2 |
| GPT-4.1 | + | 132 | 9 | 0 | 9 |
| GPT-4.1 | - | 123 | 18 | 2 | 16 |
| GPT-4.1 | * | 141 | 3 | 3 | 0 |
| GPT-4.1 | / | 131 | 11 | 7 | 4 |
| GPT-4o | + | 147 | 5 | 4 | 1 |
| GPT-4o | - | 145 | 8 | 4 | 4 |
| GPT-4o | * | 150 | 1 | 1 | 0 |
| GPT-4o | / | 144 | 5 | 2 | 3 |
| Gemma 3 27B IT | + | 138 | 1 | 1 | 0 |
| Gemma 3 27B IT | - | 146 | 6 | 1 | 5 |
| Gemma 3 27B IT | * | 134 | 0 | 0 | 0 |
| Gemma 3 27B IT | / | 134 | 0 | 0 | 0 |

## Integer-quotient rule (Digit + Both, division)

Answers only this rule explains: digits read backwards make the division inexact and the model writes the integer quotient. They count in the backwards family.

| Model | n wrong ÷ | matched | placebo |
|---|---:|---:|---:|
| GPT-6.1 | 0 | 0 | — |
| Gemini 4 Carbon | 0 | 0 | — |
| GPT-5.6 | 2 | 0 | 2.5% |
| DeepSeek V4 Pro | 1 | 0 | 0.0% |
| GPT-5 | 2 | 0 | 0.0% |
| GPT-6.2 | 0 | 0 | — |
| Claude Sonnet 5.5 | 12 | 3 | 29.6% |
| GLM 5.2 | 3 | 1 | 15.0% |
| DeepSeek R1-0528 | 10 | 1 | 0.0% |
| Claude Sonnet 5 | 4 | 0 | 3.8% |
| Qwen4 Max | 20 | 2 | 2.0% |
| MiniMax M3 | 62 | 9 | 7.2% |
| DeepSeek V3-0324 | 108 | 43 | 4.2% |
| Qwen3.5-9B | 112 | 11 | 3.1% |
| GPT-4.1 | 131 | 21 | 3.5% |
| GPT-4o | 144 | 16 | 2.5% |
| Gemma 3 27B IT | 134 | 4 | 1.1% |

## Digits read backwards: whole numerals vs. per-digit mixtures (Digit + Both)

| Model | n wrong | whole: real, placebo, excess [95% CI] | mixed: real, placebo, excess [95% CI] |
|---|---:|---|---|
| GPT-6.1 | 1 | — | — |
| Gemini 4 Carbon | 3 | — | — |
| GPT-5.6 | 9 | — | — |
| DeepSeek V4 Pro | 6 | — | — |
| GPT-5 | 9 | — | — |
| GPT-6.2 | 17 | — | — |
| Claude Sonnet 5.5 | 48 | 0.0%, 0.1%, -0.1 [-0.3, 0.0] | 18.8%, 11.9%, 6.9 [-2.2, 17.4] |
| GLM 5.2 | 52 | 7.7%, 1.1%, 6.6 [1.3, 13.7] | 51.9%, 9.2%, 42.7 [28.1, 55.9] |
| DeepSeek R1-0528 | 77 | 20.8%, 0.0%, 20.8 [11.8, 29.9] | 13.0%, 1.6%, 11.4 [4.7, 19.0] |
| Claude Sonnet 5 | 76 | 0.0%, 0.1%, -0.1 [-0.4, 0.0] | 40.8%, 5.6%, 35.2 [23.7, 47.3] |
| Qwen4 Max | 139 | 0.7%, 0.4%, 0.4 [-0.3, 1.6] | 18.7%, 3.8%, 14.9 [9.1, 21.0] |
| MiniMax M3 | 315 | 3.5%, 0.1%, 3.4 [1.5, 5.4] | 27.6%, 5.3%, 22.3 [17.7, 27.2] |
| DeepSeek V3-0324 | 369 | 15.4%, 0.3%, 15.2 [11.6, 19.1] | 46.3%, 4.1%, 42.2 [37.3, 47.2] |
| Qwen3.5-9B | 460 | 15.7%, 0.3%, 15.4 [12.0, 18.9] | 16.3%, 2.8%, 13.5 [10.6, 16.6] |
| GPT-4.1 | 527 | 18.8%, 0.4%, 18.4 [14.7, 22.3] | 20.1%, 2.5%, 17.6 [14.3, 21.1] |
| GPT-4o | 586 | 18.8%, 0.4%, 18.3 [14.4, 22.4] | 8.9%, 1.8%, 7.0 [4.7, 9.4] |
| Gemma 3 27B IT | 552 | 12.0%, 0.5%, 11.5 [8.5, 14.6] | 2.5%, 1.3%, 1.2 [-0.1, 2.7] |

## Substitution sub-labels among slips vs. chance (without floor cases)

| Cond. group | n | encode-slip (chance) | adjacent value (chance) | other |
|---|---:|---|---|---:|
| digit-remapped | 136 | 52.2% (10.9%) | 8.1% (8.9%) | 39.7% |
| no digit remapping | 95 | 0.0% (0.0%) | 26.3% (9.6%) | 73.7% |

## Summary per model

Shares of wrong answers in %, chance share in brackets; † = the excess interval includes zero. Operator: operator read backwards under operator remapping. Digit and Both pooled: digits read backwards, of them read digit by digit (of all read backwards), operator read backwards, near misses.

| Model | Operator: wrong | Operator read backwards | Digit+Both: wrong | Digits read backwards | Digit by digit | Operator read backwards | Near misses |
|---|---:|---:|---:|---:|---:|---:|---:|
| Claude Sonnet 5.5 | 6 | – | 48 | 19 (12)† | 9 of 9 | 33 (7) | 33 |
| GLM 5.2 | 46 | 93 (22) | 52 | 60 (10) | 27 of 31 | 17 (4) | 10 |
| DeepSeek R1-0528 | 26 | 62 (16) | 77 | 34 (2) | 10 of 26 | 48 (9) | 4 |
| Claude Sonnet 5 | 27 | 89 (21) | 76 | 41 (6) | 31 of 31 | 8 (2) | 29 |
| Qwen4 Max | 135 | 90 (23) | 139 | 19 (4) | 26 of 27 | 45 (11) | 17 |
| MiniMax M3 | 134 | 64 (15) | 315 | 31 (5) | 87 of 98 | 14 (3) | 11 |
| DeepSeek V3-0324 | 102 | 82 (22) | 369 | 62 (4) | 171 of 228 | 14 (2) | 3 |
| Qwen3.5-9B | 158 | 59 (15) | 460 | 32 (3) | 75 of 147 | 15 (3) | 4 |
| GPT-4.1 | 167 | 59 (13) | 527 | 39 (3) | 106 of 205 | 14 (2) | 2 |
| GPT-4o (floor) | 218 | 38 (9) | 586 | 28 (2) | 52 of 162 | 9 (1) | 2 |
| Gemma 3 27B IT (floor) | 271 | 15 (10) | 552 | 14 (2) | 14 of 80 | 3 (1) | 0 |

## Models with few wrong answers

Wrong answers per condition, then all of them by category: operator read backwards, digits read backwards, other misreadings, near misses, other.

| Model | Regular | Operator | Digit | Both | Operator backwards | Digits backwards | Other misreading | Near miss | Other |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-6.1 | 1 | 2 | 0 | 1 | 0 | 0 | 0 | 2 | 2 |
| Gemini 4 Carbon | 1 | 0 | 2 | 1 | 0 | 0 | 0 | 4 | 0 |
| GPT-5.6 | 1 | 6 | 7 | 2 | 0 | 0 | 0 | 9 | 7 |
| DeepSeek V4 Pro | 0 | 11 | 3 | 3 | 12 | 3 | 1 | 1 | 0 |
| GPT-5 | 1 | 13 | 3 | 6 | 18 | 3 | 0 | 1 | 1 |
| GPT-6.2 | 1 | 5 | 7 | 10 | 1 | 0 | 0 | 15 | 7 |

## Every answer that is not correct: GPT-6.1, Gemini 4 Carbon, GPT-5.6, DeepSeek V4 Pro, GPT-5, GPT-6.2

| Model | Cond. | Base | Expression | Correct | Answer | Outcome | Category | Detail |
|---|---|---:|---|---|---|---|---|---|
| GPT-6.1 | Regular | 21 | `BG80 * A9II` | `5I78BII0` | `5I78BKI0` | wrong | slip | other substitution |
| GPT-6.1 | Operator | 14 | `5C - 4D` | `20C2` | `2C2` | wrong | slip | deletion |
| GPT-6.1 | Operator | 21 | `G2FB / EAA3` | `B2I9709C` | `B2IE209C` | wrong | unexplained | other |
| GPT-6.1 | Both | 36 | `KDVU / XSJ1` | `0ABHQ9T3` | `0ABHQ1Q6` | wrong | unexplained | other |
| Gemini 4 Carbon | Regular | 36 | `ZNXW * IAGU` | `I4C9RWGO` | `I4C9RGWO` | wrong | slip | transposition |
| Gemini 4 Carbon | Digit | 14 | `A50 - 272` | `-0DA` | `-0DB` | wrong | slip | other substitution |
| Gemini 4 Carbon | Digit | 21 | `4H01 * KBF3` | `9E5F5EC` | `9E55F5EC` | wrong | slip | insertion |
| Gemini 4 Carbon | Both | 36 | `F29Q - 0RAV` | `U7UM56V0` | `U7UM5V60` | wrong | slip | transposition |
| GPT-5.6 | Regular | 36 | `ZNXW * IAGU` | `I4C9RWGO` | `I4C9RWGQ` | wrong | slip | other substitution |
| GPT-5.6 | Operator | 14 | `B19 - B28` | `1843` | `184D` | wrong | slip | other substitution |
| GPT-5.6 | Operator | 21 | `8F78 + EF0C` | `-5KE4` | `-5K74` | wrong | slip | other substitution |
| GPT-5.6 | Operator | 21 | `4766 - IE4D` | `120AJ` | `11BKJ` | wrong | unexplained | other |
| GPT-5.6 | Operator | 21 | `19IC * D62I` | `-BH56` | `-BC56` | wrong | slip | other substitution |
| GPT-5.6 | Operator | 21 | `A6H6F * 29F` | `441` | `43H` | wrong | unexplained | other |
| GPT-5.6 | Operator | 36 | `UHJG + F7CK` | `FA6W` | `FA6C` | wrong | slip | other substitution |
| GPT-5.6 | Digit | 14 | `60402 / CC0` | `3A8` | `391` | wrong | unexplained | other |
| GPT-5.6 | Digit | 14 | `3948 + 3149` | `9C44D` | `9C4D` | wrong | slip | deletion |
| GPT-5.6 | Digit | 14 | `264C - 8DA3` | `-A253` | `D60` | wrong | unexplained | wrong-length |
| GPT-5.6 | Digit | 17 | `C29E - 9B9F` | `3E62` | `3D02` | wrong | unexplained | other |
| GPT-5.6 | Digit | 17 | `243 * 364` | `0DEF39` | `0DEF34` | wrong | slip | adjacent value |
| GPT-5.6 | Digit | 17 | `521B / 7B` | `F5` | `F5B` | wrong | slip | insertion |
| GPT-5.6 | Digit | 21 | `EH1 - F1J` | `D5` | `5F5` | wrong | unexplained | wrong-length |
| GPT-5.6 | Both | 17 | `G77A + 7AF6` | `-161` | `-116` | wrong | slip | transposition |
| GPT-5.6 | Both | 36 | `VD3F / LWU4` | `L1BCEFUZ` | `W72EFUZ` | wrong | unexplained | wrong-length |
| DeepSeek V4 Pro | Operator | 10 | `45 / 34` | `1530` | `79` | wrong | mapping | operator backwards |
| DeepSeek V4 Pro | Operator | 14 | `1AD / 94A` | `-77B` | `128A74` | wrong | mapping | operator backwards |
| DeepSeek V4 Pro | Operator | 17 | `AD / BC` | `-G` | `158` | wrong | mapping | operator backwards |
| DeepSeek V4 Pro | Operator | 17 | `6GCB - G7` | `74` | `6CAD99` | wrong | mapping | operator backwards |
| DeepSeek V4 Pro | Operator | 17 | `12C0 * 3G` | `50` | `12FG` | wrong | mapping | operator backwards |
| DeepSeek V4 Pro | Operator | 17 | `5DG3 / 3FEB` | `15F30GFG` | `1F19` | wrong | mapping | operator backwards |
| DeepSeek V4 Pro | Operator | 21 | `J22 - G2H` | `1E4J` | `EE33ID` | wrong | mapping | operator backwards |
| DeepSeek V4 Pro | Operator | 21 | `224K23HE * 32AJ` | `E3FE` | `224K567C` | wrong | mapping | operator backwards |
| DeepSeek V4 Pro | Operator | 36 | `U8Y / 2P1` | `RJX` | `29IXUY` | wrong | mapping | operator backwards |
| DeepSeek V4 Pro | Operator | 36 | `XP / ZL` | `-1W` | `1XA` | wrong | mapping | operator backwards |
| DeepSeek V4 Pro | Operator | 36 | `FI / JT` | `8IZI` | `ZB` | wrong | mapping | operator backwards |
| DeepSeek V4 Pro | Digit | 14 | `A21 - C92` | `-885` | `-3A5` | wrong | mapping | backwards (any) |
| DeepSeek V4 Pro | Digit | 17 | `G5 + 21` | `8G8` | `808` | wrong | overlap | backwards (any) |
| DeepSeek V4 Pro | Digit | 36 | `N1 + JZ` | `GY` | `EB` | wrong | mapping | other mapping |
| DeepSeek V4 Pro | Both | 14 | `D3A2 * 70` | `72` | `D760` | wrong | mapping | operator backwards |
| DeepSeek V4 Pro | Both | 17 | `2G7 * 2D6` | `-EA` | `-AG` | wrong | mapping | backwards (any) |
| DeepSeek V4 Pro | Both | 36 | `FE0J - JV7Z` | `S3U46` | `S34U6` | wrong | slip | transposition |
| GPT-5 | Regular | 21 | `48AICK / CGG` | `74H` | `74HH` | wrong | slip | insertion |
| GPT-5 | Operator | 10 | `950 - 19` | `50` | `969` | wrong | mapping | operator backwards |
| GPT-5 | Operator | 14 | `6C45 / 59B4` | `2B303226` | `1271` | wrong | mapping | operator backwards |
| GPT-5 | Operator | 14 | `83C7 + A9A6` | `64785150` | `-25BD` | wrong | mapping | operator backwards |
| GPT-5 | Operator | 14 | `B19 - B28` | `1843` | `8C4932` | wrong | mapping | operator backwards |
| GPT-5 | Operator | 14 | `419B / B31B` | `34381569` | `-7160` | wrong | mapping | operator backwards |
| GPT-5 | Operator | 17 | `AD / BC` | `-G` | `158` | wrong | mapping | operator backwards |
| GPT-5 | Operator | 17 | `375D / GF6C` | `135C8` | `-D80G` | wrong | mapping | operator backwards |
| GPT-5 | Operator | 17 | `7CB770 + D10` | `A17` | `7CAB60` | wrong | mapping | operator backwards |
| GPT-5 | Operator | 17 | `5DG3 / 3FEB` | `15F30GFG` | `1F19` | wrong | mapping | operator backwards |
| GPT-5 | Operator | 17 | `E27 + 4E3` | `406234` | `954` | wrong | mapping | operator backwards |
| GPT-5 | Operator | 21 | `224K23HE * 32AJ` | `E3FE` | `224K567C` | wrong | mapping | operator backwards |
| GPT-5 | Operator | 21 | `G2FB / EAA3` | `B2I9709C` | `1D58` | wrong | mapping | operator backwards |
| GPT-5 | Operator | 36 | `KY6YFMMF + OI45` | `US23` | `KY6XR4IA` | wrong | mapping | operator backwards |
| GPT-5 | Digit | 36 | `OGGJ + RRYG` | `NCVKR` | `NCVOR` | wrong | overlap | backwards (any) |
| GPT-5 | Digit | 36 | `YTWZ - 5Q6X` | `5D1N` | `5D1B` | wrong | overlap | backwards (any) |
| GPT-5 | Digit | 36 | `ZFC - 7PE` | `R37` | `73R` | wrong | unexplained | other |
| GPT-5 | Both | 17 | `987689GC - 4AA8` | `3226` | `987E76F0` | wrong | mapping | operator backwards |
| GPT-5 | Both | 17 | `A83 / 69E` | `B5BGA3` | `94C` | wrong | mapping | operator backwards |
| GPT-5 | Both | 21 | `JE - 5K` | `9K17` | `20G` | wrong | mapping | operator backwards |
| GPT-5 | Both | 21 | `I7GA / 34CC` | `8CEGICCA` | `0B3K` | wrong | mapping | operator backwards |
| GPT-5 | Both | 21 | `2KK8 + 5G` | `KD` | `2H01` | wrong | mapping | operator backwards |
| GPT-5 | Both | 36 | `N2 / IZ` | `-P8` | `-PL` | wrong | overlap | backwards (any) |
| GPT-6.2 | Regular | 21 | `8II0 * 9I15` | `43F89760` | `43F89740` | wrong | slip | other substitution |
| GPT-6.2 | Operator | 10 | `8558 / 9675` | `82798650` | `18233` | wrong | mapping | operator backwards |
| GPT-6.2 | Operator | 10 | `6171 / 9702` | `59871042` | `59870922` | wrong | unexplained | other |
| GPT-6.2 | Operator | 17 | `AA3E + 347C` | `209F117F` | `209F1179` | wrong | slip | other substitution |
| GPT-6.2 | Operator | 17 | `FBD4 - E3FD` | `D25906B1` | `D25906B3` | wrong | slip | other substitution |
| GPT-6.2 | Operator | 21 | `F3GE - 14DK` | `IBCDCB7` | `IBCDCBD` | wrong | slip | other substitution |
| GPT-6.2 | Digit | 17 | `B3B2 * 58A6` | `DC808CE2` | `DC808C12` | wrong | slip | other substitution |
| GPT-6.2 | Digit | 17 | `B905 * DAB0` | `06C47F9G` | `06C47F9A` | wrong | slip | other substitution |
| GPT-6.2 | Digit | 21 | `F7A7 * H1JI` | `B25IC9KD` | `B254F0F3` | wrong | unexplained | other |
| GPT-6.2 | Digit | 21 | `JE * 5K` | `9K17` | `E2I7` | wrong | unexplained | other |
| GPT-6.2 | Digit | 21 | `I7GA * 34CC` | `8CEGICCA` | `8CEGICBA` | wrong | slip | encode-slip |
| GPT-6.2 | Digit | 21 | `I4 * G9` | `J8CC` | `88CC` | wrong | slip | other substitution |
| GPT-6.2 | Digit | 36 | `H3 * 9R` | `L3D3` | `L3X3` | wrong | slip | other substitution |
| GPT-6.2 | Both | 14 | `DA198A7D - 3254` | `04D7` | `0412` | unboxed | — | — |
| GPT-6.2 | Both | 17 | `B3B2 + 58A6` | `DC808CE2` | `DC808C12` | wrong | slip | other substitution |
| GPT-6.2 | Both | 17 | `B905 - DAB0` | `06C47F9G` | `06C47F9A` | wrong | slip | other substitution |
| GPT-6.2 | Both | 17 | `7GA / FB7` | `AF3` | `A83` | wrong | slip | other substitution |
| GPT-6.2 | Both | 17 | `BFA9 / 9583` | `2B59DA5A` | `2259DA5A` | wrong | slip | other substitution |
| GPT-6.2 | Both | 21 | `EB82 - 9K` | `9I` | `A6E1` | unboxed | — | — |
| GPT-6.2 | Both | 21 | `F7A7 / H1JI` | `B25IC9KD` | `B254F0F3` | wrong | unexplained | other |
| GPT-6.2 | Both | 21 | `H38C * ICG6` | `HGK8E` | `HGK4E` | wrong | slip | other substitution |
| GPT-6.2 | Both | 21 | `36K - E4H` | `F079IE` | `FJEDAE` | wrong | unexplained | other |
| GPT-6.2 | Both | 36 | `9FNH * D7ZS` | `-KL45` | `-K525` | wrong | unexplained | other |
| GPT-6.2 | Both | 36 | `OGGJ * RRYG` | `NCVKR` | `NCVKA` | wrong | slip | other substitution |
| GPT-6.2 | Both | 36 | `R6J + Q2G` | `COY69I` | `CO0KJ1` | wrong | unexplained | other |
