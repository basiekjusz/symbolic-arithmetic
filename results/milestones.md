# Milestones of remapped-notation robustness

Each level is dated by the release of the first model in the
panel that reaches it (an upper bound on when it was first reached). Mostly solved: at least 50% correct.
Reliable: conventional at least 95% and, for a remapping, no significant cost after Holm (main
evaluation: 68 paired tests; stress test: per-model family) at that length and every shorter one.
Ceiling: at least 99% in every condition. Stress test: OpenAI models only (GPT-4o, GPT-4.1, GPT-5.6,
GPT-6.1, GPT-6.2), 50 pairs per length.

| Lane | Row | Mostly solved | Reliable |
|---|---|---|---|
| Benchmark | Regular | May 2024 (GPT-4o) | May 2025 (DeepSeek R1-0528) |
| Benchmark | Operator remapping | Mar 2025 (DeepSeek V3-0324) | May 2025 (DeepSeek R1-0528) |
| Benchmark | Digit remapping | May 2025 (DeepSeek R1-0528) | May 2025 (DeepSeek R1-0528) |
| Benchmark | Digit and operator remapping | May 2025 (DeepSeek R1-0528) | Aug 2025 (GPT-5) |
| Benchmark | All four at ceiling | — | Sep 2026 (GPT-6.1) |
| Long decimal addition | Conventional, 240 digits | Jul 2026 (GPT-5.6) | Jul 2026 (GPT-5.6) |
| Long decimal addition | Digit remapping, 20 digits | Jul 2026 (GPT-5.6) | Jul 2026 (GPT-5.6) |
| Long decimal addition | Digit remapping, 60 digits | Jul 2026 (GPT-5.6) | Sep 2026 (GPT-6.1) |
| Long decimal addition | Digit remapping, 120 digits | Jul 2026 (GPT-5.6) | not reached by Nov 2026 |
| Long decimal addition | Digit remapping, 240 digits | Sep 2026 (GPT-6.1) | not reached by Nov 2026 |
