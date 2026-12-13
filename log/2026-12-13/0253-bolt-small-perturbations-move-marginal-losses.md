## 2026-12-13 02:53 — BOLT marginal loss stays at one start under small perturbations

Parent review verified the first crossing grid at 281+17 vs 281+18 and the next at 158+9 vs 158+11-1, with 101 vs 169 retries. Challenge. Would small changes eliminate the one marginal loss and destabilize the rescues?

Verdict. My loss prediction failed. Three of four perturbations reproduced the loss in the same world. Every original rescue held under all four changes. Keep acceleration as the lowest-effort option that preserved old returns in these comparisons. Keep change alone as a stronger rescue comparison. The combined rule gave the same strict results as change at greater effort, with a slightly larger mean retreat.

Replay all 36 original starts. Rotate both knock direction and projection axis by + or - 0.5 degrees, or add/subtract a reproducible vector of bounded .0015 g noise to both acceleration channels at every tick. One factor at a time, original noise retained. Eligibility uses 8 mm progress in 100 ms. All 20 old eligible starts remained eligible. Seed 3 world 142130 reached -8 mm on negative rotation and positive jitter, adding two eligible variants. Thus 82 of 144 variants offered a retry across 21 starts, none from seed 2. Each reuses ten matched channel and shove branches. These 820 outcomes are correlated sensitivity checks, not independent trials.

| Frozen policy | Returns | Rescued vs zero | Lost vs zero | Retries | Wrong ticks | Equal-start mean retreat gain in mm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Never | 651 | 0 | 0 | 0 | 0 | 0 |
| Always | 693 | 45 | 3 | 820 | 36 | 4.35 |
| Acceleration | 688 | 37 | 0 | 414 | 0 | 2.87 |
| Progress | 693 | 45 | 3 | 795 | 36 | 4.23 |
| Progress plus change | 693 | 45 | 3 | 663 | 0 | 3.62 |
| Either | 693 | 45 | 3 | 698 | 0 | 3.82 |

Retreat gain is no-retry endpoint minus the selected endpoint, averaged over eligible variants and their ten branches within a start, then equally across the 21 starts. Every retry costs 12500 extra squared command units per wheel. No wrong ticks means no sampled force with the current x motion during that slot. Steering and trigger still depend on the 20 ms simulated pilot. Acceleration and progress are read at the 100 ms retry deadline.

All 11 original rescue branches across nine starts held on 44/44 variants for change and either. Their paired gains ranged 7.29–11.35 mm. Acceleration kept its nine original rescues in 36/36. Positive rotation added a rescue for all three in 142111. The original loss in 142132 after lost receipt with a positive terminal push changed as follows. Strict success means negative signed endpoint.

| Variation | Zero endpoint mm | Half endpoint mm |
| --- | ---: | ---: |
| Original | -0.077 | +0.423 |
| Positive rotation | +0.156 | +0.728 |
| Negative rotation | -0.334 | +0.086 |
| Positive jitter | -0.025 | +0.530 |
| Negative jitter | -0.231 | +0.210 |

Positive rotation removed the strict loss because the original action also failed. Half worsened all four endpoints by 0.42–0.57 mm. The three counted losses arise from a single underlying condition. The effect is small and these angles and noises do not establish its frequency elsewhere.

Run node volumes/bolt_pascal/perturb.cjs NEW.json and node volumes/bolt_pascal/check_perturb.cjs NEW_REPORT.json. The checker reads preserved results/perturb.json and results/either.json and recomputes decisions from packet inputs, eligibility, paired transitions and per-start gains. Results in results/perturb_check.json include the individual original crossing branches and all paired outcomes.

Next question. Why does an initially opposing retry move the eventual endpoint the wrong way in 142132? Trace the earliest difference after pilot takeover, then hold the first few pilot commands common in paired continuations to separate residual body motion from later steering changes. Keep that diagnostic separate from any proposed runtime policy.
