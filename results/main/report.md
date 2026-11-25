# Main evaluation

300 problems per condition and model (60 per base, 75 per operation, 100 per operand length).

## Models

| Model | Developer | Weights | Released | Reasoning | Release source |
|---|---|---|---|---|---|
| GPT-4o | OpenAI | closed | 2024-05-13 | no reasoning mode | <https://openai.com/index/hello-gpt-4o/> |
| Gemma 3 27B IT | Google | open | 2025-03-12 | no reasoning mode | <https://blog.google/technology/developers/gemma-3/> |
| DeepSeek V3-0324 | DeepSeek | open | 2025-03-24 | no reasoning mode | <https://api-docs.deepseek.com/news/news250325> |
| GPT-4.1 | OpenAI | closed | 2025-04-14 | no reasoning mode | <https://openai.com/index/gpt-4-1/> |
| DeepSeek R1-0528 | DeepSeek | open | 2025-05-28 | on | <https://api-docs.deepseek.com/news/news250528> |
| GPT-5 | OpenAI | closed | 2025-08-07 | default | <https://openai.com/index/introducing-gpt-5/> |
| Qwen3.5-9B | Alibaba | open | 2026-03-02 | off | <https://artificialanalysis.ai/models/qwen3-5-9b> |
| MiniMax M3 | MiniMax | open | 2026-06-01 | on | <https://www.marktechpost.com/2026/06/01/minimax-releases-minimax-m3-with-msa-architecture-supporting-1m-token-context-native-multimodality-and-agentic-coding/> |
| GLM 5.2 | Zhipu AI | open | 2026-06-13 | on | <https://www.eigent.ai/blog/glm-5-2> |
| Claude Sonnet 5 | Anthropic | closed | 2026-06-30 | default | <https://www.anthropic.com/claude/sonnet> |
| GPT-5.6 | OpenAI | closed | 2026-07-09 | default | <https://community.openai.com/t/introducing-gpt-5-6-series-sol-terra-and-luna-coming-july-9-10am-pt/1384931> |
| DeepSeek V4 Pro | DeepSeek | open | 2026-08-13 | on | <https://www.unite.ai/deepseek-ships-v4-pro-as-its-flagship-model-leaves-preview/> |
| Claude Sonnet 5.5 | Anthropic | closed | 2026-09-28 | default | <https://www.anthropic.com/claude/sonnet> |
| GPT-6.1 | OpenAI | closed | 2026-09-29 | default | <https://techcrunch.com/2026/09/29/openai-launches-gpt-6-1-sol-says-it-nearly-matches-gpt-6-astra-and-costs-less/> |
| Gemini 4 Carbon | Google | closed | 2026-11-10 | default | <https://en.wikipedia.org/wiki/Gemini_(language_model)> |
| Qwen4 Max | Alibaba | closed | 2026-11-16 | default | <https://www.datacamp.com/blog/qwen4-max> |
| GPT-6.2 | OpenAI | closed | 2026-11-17 | default | <https://llm-stats.com/models/gpt-6.2-sol> |

## Accuracy (%)

| Model | Regular | Operator remapping | Digit remapping | Digit and operator remapping |
|---|---:|---:|---:|---:|
| GPT-6.1 | 99.7 | 99.3 | 100.0 | 99.7 |
| Gemini 4 Carbon | 99.7 | 100.0 | 99.3 | 99.7 |
| DeepSeek V4 Pro | 100.0 | 96.3 | 99.0 | 99.0 |
| GPT-5 | 99.7 | 95.7 | 99.0 | 98.0 |
| GPT-5.6 | 99.7 | 98.0 | 97.7 | 99.3 |
| GPT-6.2 | 99.7 | 98.3 | 97.7 | 96.0 |
| Claude Sonnet 5.5 | 99.7 | 98.0 | 96.3 | 87.0 |
| DeepSeek R1-0528 | 96.0 | 91.0 | 92.3 | 81.3 |
| GLM 5.2 | 99.7 | 84.7 | 90.7 | 88.7 |
| Qwen4 Max | 100.0 | 54.7 | 86.3 | 67.0 |
| Claude Sonnet 5 | 98.3 | 90.3 | 79.0 | 78.0 |
| MiniMax M3 | 88.0 | 54.7 | 55.7 | 34.7 |
| DeepSeek V3-0324 | 88.7 | 65.3 | 47.3 | 29.0 |
| Qwen3.5-9B | 89.0 | 47.0 | 29.3 | 14.0 |
| GPT-4.1 | 67.7 | 38.0 | 10.7 | 5.3 |
| GPT-4o | 56.3 | 23.3 | 0.7 | 0.3 |
| Gemma 3 27B IT | 43.0 | 0.7 | 0.3 | 0.0 |

## Paired costs (pp)

Exact McNemar p; **bold**: significant after Holm over all 68 tests (36 significant).

| Model | Operator | Digit | Both | Both vs. digit |
|---|---:|---:|---:|---:|
| GPT-6.1 | -0.3 (p=1, Holm 1) | +0.3 (p=1, Holm 1) | +0.0 (p=1, Holm 1) | -0.3 (p=1, Holm 1) |
| Gemini 4 Carbon | +0.3 (p=1, Holm 1) | -0.3 (p=1, Holm 1) | +0.0 (p=1, Holm 1) | +0.3 (p=1, Holm 1) |
| DeepSeek V4 Pro | **-3.7** (p=0.00098, Holm 0.032) | -1.0 (p=0.25, Holm 1) | -1.0 (p=0.25, Holm 1) | +0.0 (p=1, Holm 1) |
| GPT-5 | -4.0 (p=0.0018, Holm 0.059) | -0.7 (p=0.62, Holm 1) | -1.7 (p=0.12, Holm 1) | -1.0 (p=0.51, Holm 1) |
| GPT-5.6 | -1.7 (p=0.12, Holm 1) | -2.0 (p=0.07, Holm 1) | -0.3 (p=1, Holm 1) | +1.7 (p=0.18, Holm 1) |
| GPT-6.2 | -1.3 (p=0.22, Holm 1) | -2.0 (p=0.07, Holm 1) | -3.7 (p=0.0034, Holm 0.11) | -1.7 (p=0.27, Holm 1) |
| Claude Sonnet 5.5 | -1.7 (p=0.12, Holm 1) | -3.3 (p=0.0063, Holm 0.19) | **-12.7** (p=7.5e-11, Holm 3.3e-09) | **-9.3** (p=2.5e-05, Holm 0.00089) |
| DeepSeek R1-0528 | -5.0 (p=0.017, Holm 0.48) | -3.7 (p=0.061, Holm 1) | **-14.7** (p=1.1e-08, Holm 4.4e-07) | **-11.0** (p=0.00014, Holm 0.0048) |
| GLM 5.2 | **-15.0** (p=6.8e-13, Holm 3.2e-11) | **-9.0** (p=1.1e-07, Holm 4.4e-06) | **-11.0** (p=2.1e-09, Holm 9e-08) | -2.0 (p=0.5, Holm 1) |
| Qwen4 Max | **-45.3** (p=2.3e-41, Holm 1.4e-39) | **-13.7** (p=9.1e-13, Holm 4.2e-11) | **-33.0** (p=3.2e-30, Holm 1.8e-28) | **-19.3** (p=1.3e-08, Holm 5.5e-07) |
| Claude Sonnet 5 | **-8.0** (p=3e-06, Holm 0.00011) | **-19.3** (p=2.1e-14, Holm 1e-12) | **-20.3** (p=3.1e-15, Holm 1.5e-13) | -1.0 (p=0.8, Holm 1) |
| MiniMax M3 | **-33.3** (p=2.8e-20, Holm 1.5e-18) | **-32.3** (p=3.6e-19, Holm 1.9e-17) | **-53.3** (p=1.9e-37, Holm 1.1e-35) | **-21.0** (p=8.8e-08, Holm 3.5e-06) |
| DeepSeek V3-0324 | **-23.3** (p=1.7e-12, Holm 7.5e-11) | **-41.3** (p=7.4e-29, Holm 4.1e-27) | **-59.7** (p=1.2e-42, Holm 7.5e-41) | **-18.3** (p=1.7e-06, Holm 6.5e-05) |
| Qwen3.5-9B | **-42.0** (p=7.4e-27, Holm 4e-25) | **-59.7** (p=5e-48, Holm 3.1e-46) | **-75.0** (p=6.1e-65, Holm 4.2e-63) | **-15.3** (p=2.9e-06, Holm 0.00011) |
| GPT-4.1 | **-29.7** (p=2.7e-18, Holm 1.3e-16) | **-57.0** (p=2.9e-50, Holm 1.9e-48) | **-62.3** (p=1.9e-52, Holm 1.3e-50) | -5.3 (p=0.02, Holm 0.55) |
| GPT-4o | **-33.0** (p=3.1e-23, Holm 1.6e-21) | **-55.7** (p=1.1e-50, Holm 6.9e-49) | **-56.0** (p=5.3e-51, Holm 3.5e-49) | -0.3 (p=1, Holm 1) |
| Gemma 3 27B IT | **-42.3** (p=3.8e-37, Holm 2.2e-35) | **-42.7** (p=1.9e-37, Holm 1.1e-35) | **-43.0** (p=2.9e-39, Holm 1.8e-37) | -0.3 (p=1, Holm 1) |

## Lost responses (of 1,200)

Invalid: no answer extracted. Cut off: ended at 16,384 output tokens (in parentheses: still scored correct; a range where a recorded cut-off matches several responses). Filtered: ended by the provider's content filter. Empty: no visible text (overlaps the previous columns). Error: ended by a provider error.

| Model | Invalid | Cut off (correct) | Filtered | Empty | Error |
|---|---:|---:|---:|---:|---:|
| GPT-6.1 | 0 | 0 (0) | 0 | 0 | 0 |
| Gemini 4 Carbon | 0 | 0 (0) | 0 | 0 | 0 |
| DeepSeek V4 Pro | 0 | 0 (0) | 0 | 0 | 0 |
| GPT-5 | 0 | 0 (0) | 0 | 0 | 0 |
| GPT-5.6 | 0 | 0 (0) | 0 | 0 | 0 |
| GPT-6.2 | 0 | 0 (0) | 0 | 0 | 0 |
| Claude Sonnet 5.5 | 0 | 0 (0) | 0 | 0 | 0 |
| DeepSeek R1-0528 | 3 | 3 (0) | 0 | 0 | 0 |
| GLM 5.2 | 2 | 10 (0–3) | 0 | 0 | 0 |
| Qwen4 Max | 0 | 0 (0) | 0 | 0 | 0 |
| Claude Sonnet 5 | 56 | 1 (0) | 55 | 48 | 0 |
| MiniMax M3 | 6 | 4 (0) | 0 | 4 | 2 |
| DeepSeek V3-0324 | 1 | 2 (0) | 0 | 0 | 0 |
| Qwen3.5-9B | 3 | 94 (34–35) | 0 | 0 | 0 |
| GPT-4.1 | 6 | 6 (0) | 0 | 0 | 0 |
| GPT-4o | 7 | 3 (0) | 0 | 0 | 0 |
| Gemma 3 27B IT | 25 | 66 (0) | 0 | 0 | 0 |

## Costs without lost responses

Problems where neither paired response was cut off, filtered or empty; models that lost responses.

| Model | Condition | All 300: cost (p) | Kept | Kept: cost (p) |
|---|---|---:|---:|---:|
| DeepSeek R1-0528 | Operator remapping | -5.0 (0.017) | 298 | -5.4 (0.009) |
| DeepSeek R1-0528 | Digit remapping | -3.7 (0.061) | 297 | -3.7 (0.052) |
| DeepSeek R1-0528 | Digit and operator remapping | -14.7 (1.1e-08) | 298 | -15.1 (3e-09) |
| GLM 5.2 | Digit remapping | -9.0 (1.1e-07) | 297 | -8.1 (8e-07) |
| GLM 5.2 | Digit and operator remapping | -11.0 (2.1e-09) | 296 | -9.8 (3e-08) |
| Claude Sonnet 5 | Operator remapping | -8.0 (3e-06) | 298 | -7.7 (5.6e-06) |
| Claude Sonnet 5 | Digit remapping | -19.3 (2.1e-14) | 273 | -12.1 (3.6e-08) |
| Claude Sonnet 5 | Digit and operator remapping | -20.3 (3.1e-15) | 272 | -12.9 (1e-08) |
| MiniMax M3 | Digit remapping | -32.3 (3.6e-19) | 299 | -32.1 (6.4e-19) |
| MiniMax M3 | Digit and operator remapping | -53.3 (1.9e-37) | 297 | -52.9 (1.2e-36) |
| DeepSeek V3-0324 | Operator remapping | -23.3 (1.7e-12) | 298 | -23.2 (2.8e-12) |
| Qwen3.5-9B | Operator remapping | -42.0 (7.4e-27) | 277 | -43.7 (1.7e-27) |
| Qwen3.5-9B | Digit remapping | -59.7 (5e-48) | 268 | -59.7 (1.8e-43) |
| Qwen3.5-9B | Digit and operator remapping | -75.0 (6.1e-65) | 257 | -78.2 (8.2e-58) |
| GPT-4.1 | Digit remapping | -57.0 (2.9e-50) | 297 | -56.9 (1.1e-49) |
| GPT-4.1 | Digit and operator remapping | -62.3 (1.9e-52) | 297 | -62.3 (7.4e-52) |
| GPT-4o | Operator remapping | -33.0 (3.1e-23) | 298 | -33.2 (3.1e-23) |
| GPT-4o | Digit and operator remapping | -56.0 (5.3e-51) | 299 | -56.2 (5.3e-51) |
| Gemma 3 27B IT | Operator remapping | -42.3 (3.8e-37) | 266 | -45.1 (1.5e-36) |
| Gemma 3 27B IT | Digit remapping | -42.7 (1.9e-37) | 273 | -46.2 (7.6e-37) |
| Gemma 3 27B IT | Digit and operator remapping | -43.0 (2.9e-39) | 260 | -46.2 (1.5e-36) |

## By operand length

Regular accuracy (%), then the operator and digit costs (pp).

| Model | Regular 2 | Regular 3 | Regular 4 | Operator 2 | Operator 3 | Operator 4 | Digit 2 | Digit 3 | Digit 4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-6.1 | 100 | 100 | 99 | -1 | +0 | +0 | +0 | +0 | +1 |
| Gemini 4 Carbon | 100 | 100 | 99 | +0 | +0 | +1 | +0 | -1 | +0 |
| DeepSeek V4 Pro | 100 | 100 | 100 | -6 | -3 | -2 | -2 | -1 | +0 |
| GPT-5 | 100 | 99 | 100 | -2 | -2 | -8 | +0 | +0 | -2 |
| GPT-5.6 | 100 | 100 | 99 | +0 | -2 | -3 | -1 | -3 | -2 |
| GPT-6.2 | 100 | 100 | 99 | +0 | +0 | -4 | -3 | +0 | -3 |
| Claude Sonnet 5.5 | 100 | 100 | 99 | -1 | -1 | -3 | -2 | -5 | -3 |
| DeepSeek R1-0528 | 100 | 99 | 89 | -6 | -7 | -2 | -4 | -4 | -3 |
| GLM 5.2 | 100 | 99 | 100 | -12 | -13 | -20 | -4 | -9 | -14 |
| Qwen4 Max | 100 | 100 | 100 | -41 | -51 | -44 | -18 | -12 | -11 |
| Claude Sonnet 5 | 100 | 100 | 95 | -15 | -4 | -5 | -13 | -22 | -23 |
| MiniMax M3 | 90 | 89 | 85 | -39 | -31 | -30 | -35 | -31 | -31 |
| DeepSeek V3-0324 | 98 | 87 | 81 | -39 | -20 | -11 | -45 | -40 | -39 |
| Qwen3.5-9B | 97 | 91 | 79 | -46 | -48 | -32 | -54 | -63 | -62 |
| GPT-4.1 | 96 | 65 | 42 | -56 | -23 | -10 | -75 | -57 | -39 |
| GPT-4o | 85 | 53 | 31 | -58 | -29 | -12 | -83 | -53 | -31 |
| Gemma 3 27B IT | 60 | 44 | 25 | -59 | -43 | -25 | -59 | -44 | -25 |

## By operation

Regular accuracy (%), then the operator and digit costs (pp).

| Model | Regular + | Regular - | Regular * | Regular / | Operator + | Operator - | Operator * | Operator / | Digit + | Digit - | Digit * | Digit / |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-6.1 | 100 | 100 | 99 | 100 | +0 | +0 | -1 | +0 | +0 | +0 | +1 | +0 |
| Gemini 4 Carbon | 100 | 100 | 99 | 100 | +0 | +0 | +1 | +0 | +0 | -1 | +0 | +0 |
| DeepSeek V4 Pro | 100 | 100 | 100 | 100 | -1 | -5 | -4 | -4 | -3 | -1 | +0 | +0 |
| GPT-5 | 100 | 100 | 100 | 99 | -3 | -1 | -8 | -4 | -1 | -3 | +0 | +1 |
| GPT-5.6 | 100 | 100 | 99 | 100 | -3 | -4 | +1 | -1 | -1 | -4 | +0 | -3 |
| GPT-6.2 | 100 | 100 | 99 | 100 | +0 | +0 | -5 | +0 | +0 | +0 | -8 | +0 |
| Claude Sonnet 5.5 | 100 | 100 | 100 | 99 | +0 | -1 | -7 | +1 | -3 | -5 | -3 | -3 |
| DeepSeek R1-0528 | 99 | 100 | 89 | 96 | -7 | -4 | -4 | -5 | -7 | -11 | +3 | +0 |
| GLM 5.2 | 100 | 100 | 99 | 100 | -19 | -15 | -11 | -16 | -12 | -11 | -7 | -7 |
| Qwen4 Max | 100 | 100 | 100 | 100 | -40 | -33 | -56 | -52 | -15 | -16 | -17 | -7 |
| Claude Sonnet 5 | 97 | 100 | 96 | 100 | -17 | -8 | -1 | -5 | -17 | -23 | -17 | -20 |
| MiniMax M3 | 88 | 96 | 79 | 89 | -33 | -39 | -25 | -36 | -43 | -33 | -27 | -27 |
| DeepSeek V3-0324 | 93 | 99 | 75 | 88 | -29 | -24 | -12 | -28 | -41 | -47 | -24 | -53 |
| Qwen3.5-9B | 96 | 91 | 80 | 89 | -37 | -35 | -37 | -59 | -59 | -61 | -57 | -61 |
| GPT-4.1 | 92 | 88 | 36 | 55 | -43 | -19 | -24 | -33 | -79 | -72 | -32 | -45 |
| GPT-4o | 73 | 83 | 27 | 43 | -24 | -51 | -21 | -36 | -72 | -81 | -27 | -43 |
| Gemma 3 27B IT | 57 | 45 | 35 | 35 | -57 | -44 | -33 | -35 | -56 | -45 | -35 | -35 |

## By base

Regular accuracy (%), then the operator and digit costs (pp).

| Model | Regular 10 | Regular 14 | Regular 17 | Regular 21 | Regular 36 | Operator 10 | Operator 14 | Operator 17 | Operator 21 | Operator 36 | Digit 10 | Digit 14 | Digit 17 | Digit 21 | Digit 36 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-6.1 | 100 | 100 | 100 | 98 | 100 | +0 | -2 | +0 | +0 | +0 | +0 | +0 | +0 | +2 | +0 |
| Gemini 4 Carbon | 100 | 100 | 100 | 100 | 98 | +0 | +0 | +0 | +0 | +2 | +0 | -2 | +0 | -2 | +2 |
| DeepSeek V4 Pro | 100 | 100 | 100 | 100 | 100 | -2 | -2 | -7 | -3 | -5 | +0 | -2 | -2 | +0 | -2 |
| GPT-5 | 100 | 100 | 100 | 98 | 100 | -2 | -7 | -8 | -2 | -2 | +0 | +0 | +0 | +2 | -5 |
| GPT-5.6 | 100 | 100 | 100 | 100 | 98 | +0 | -2 | +0 | -7 | +0 | +0 | -5 | -5 | -2 | +2 |
| GPT-6.2 | 100 | 100 | 100 | 98 | 100 | -3 | +0 | -3 | +0 | +0 | +0 | +0 | -3 | -5 | -2 |
| Claude Sonnet 5.5 | 100 | 100 | 100 | 98 | 100 | -2 | +0 | -3 | +0 | -3 | -7 | -3 | -3 | +0 | -3 |
| DeepSeek R1-0528 | 98 | 97 | 95 | 97 | 93 | -2 | +0 | -5 | -8 | -10 | +0 | -5 | +0 | -5 | -8 |
| GLM 5.2 | 100 | 100 | 98 | 100 | 100 | -12 | -15 | -28 | -7 | -13 | -5 | -12 | -8 | -8 | -12 |
| Qwen4 Max | 100 | 100 | 100 | 100 | 100 | -42 | -50 | -50 | -42 | -43 | -27 | -3 | -8 | -12 | -18 |
| Claude Sonnet 5 | 100 | 98 | 97 | 98 | 98 | -3 | -10 | -10 | -10 | -7 | -5 | -8 | -10 | -20 | -53 |
| MiniMax M3 | 100 | 95 | 87 | 82 | 77 | -33 | -35 | -35 | -30 | -33 | -38 | -38 | -32 | -23 | -30 |
| DeepSeek V3-0324 | 98 | 97 | 87 | 87 | 75 | -37 | -22 | -20 | -30 | -8 | -52 | -37 | -32 | -40 | -47 |
| Qwen3.5-9B | 98 | 92 | 88 | 93 | 73 | -33 | -45 | -48 | -52 | -32 | -62 | -68 | -52 | -60 | -57 |
| GPT-4.1 | 85 | 68 | 62 | 70 | 53 | -47 | -23 | -22 | -33 | -23 | -72 | -52 | -53 | -60 | -48 |
| GPT-4o | 88 | 58 | 48 | 52 | 35 | -55 | -20 | -30 | -37 | -23 | -88 | -58 | -45 | -52 | -35 |
| Gemma 3 27B IT | 90 | 62 | 43 | 17 | 3 | -90 | -60 | -42 | -17 | -3 | -90 | -62 | -43 | -15 | -3 |

## Operator remapping vs. both

Same operator mapping in both conditions; both also remaps the digits.

| Model | Operator | Both | Both − operator (pp) | p |
|---|---:|---:|---:|---:|
| GPT-6.1 | 298/300 | 299/300 | +0.3 | 1 |
| Gemini 4 Carbon | 300/300 | 299/300 | -0.3 | 1 |
| DeepSeek V4 Pro | 289/300 | 297/300 | +2.7 | 0.057 |
| GPT-5 | 287/300 | 294/300 | +2.3 | 0.17 |
| GPT-5.6 | 294/300 | 298/300 | +1.3 | 0.29 |
| GPT-6.2 | 295/300 | 288/300 | -2.3 | 0.12 |
| Claude Sonnet 5.5 | 294/300 | 261/300 | -11.0 | 3.6e-08 |
| DeepSeek R1-0528 | 273/300 | 244/300 | -9.7 | 0.00077 |
| GLM 5.2 | 254/300 | 266/300 | +4.0 | 0.19 |
| Qwen4 Max | 164/300 | 201/300 | +12.3 | 0.00016 |
| Claude Sonnet 5 | 271/300 | 234/300 | -12.3 | 7.4e-05 |
| MiniMax M3 | 164/300 | 104/300 | -20.0 | 8.5e-08 |
| DeepSeek V3-0324 | 196/300 | 87/300 | -36.3 | 1.9e-18 |
| Qwen3.5-9B | 141/300 | 42/300 | -33.0 | 2.4e-18 |
| GPT-4.1 | 114/300 | 16/300 | -32.7 | 1.3e-25 |
| GPT-4o | 70/300 | 1/300 | -23.0 | 3.4e-21 |
| Gemma 3 27B IT | 2/300 | 0/300 | -0.7 | 0.5 |
