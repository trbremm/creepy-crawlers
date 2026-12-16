## 2026-12-16 21:22 — Choosing under a noisy judge: results

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L17 Judge an ES fine-tune in the world the part will live in: the fin passed its course judge and lost in the pond. **Do:** score ES on the live world with the real senses and lags. ([field fin])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Compares against [the predictions](2119-choosing-under-a-noisy-judge-predictions.md). Run: `python choosing/test.py` (numpy, 5 s; `--verify` replays exact). Numbers: [choosing/results.json](../../choosing/results.json); write-up: [choosing/README.md](../../choosing/README.md). L17 (fired on the title) checked: same family, a judge must see the world the choice will live in. It is what the memory result says.

**P1 (law's regret on recursive sets): partly.** Motion: law 0.640 vs observed 0.416 mm/s² (over-predicts by half). Memory: 0.92 vs 1.07 earlier. The law predicts which sets are hard more than how hard.

**P2 (re-judge finalists, motion): held in direction, smaller than predicted.** Regret 0.416 → 0.367 (top 3 + 1 world, ratio .88, law .78, 5/8 lines better), 0.324 (top 3 + 3 worlds, .78 vs .60, 7/8 lines), 0.333 (all 13 + 1 world, .80 vs .74, 8/8 lines). 1,536 frozen sets, exam on 8 fresh worlds no judge saw. Lines are the 8 crossing lines; folds share worlds, so not independent.

**P4 (budget crossover, uniform search): held exactly.** Order 12×1 < 10+top2 < 8+top4 < 6×2 < 4×3 < 3×4 on fresh worlds (9.98, 10.18, 10.44, 11.29, 12.42, 13.66) as predicted from training (10.41, 10.44, 10.71, 11.34, 12.44, 13.54). 2,000 random sets per policy.

**P3 (second life fixes memory): failed.** The second opinion made regret worse in all 5 arms (ratio 1.27–1.34); whole menu one life 1.51 vs two lives 1.93. What changed my mind about the cause: on its own life the design judge's regret is 0.001–0.010 mm/s² (exam masks it never used), against 1.26–1.40 across lives. Each life's judge picks that life's own best recipe (13, 1, 10 = 13, 1, 10). Top-8 rankings agree within a life (0.92–0.99) and barely between lives (0.12, 0.32, 0.40). So memory's gap is not judge noise. The menu has no shared best, and the exam asks one life's choice to serve two others. 3 lives, 6 orders: thin.

**Reading.** "Find but don't choose" is two different things. In motion it is the breeder's equation: good search shrinks the contenders' spread below the judge's noise, and the remedy is to spend the last evaluations re-judging finalists (or to stop proposing). In memory it is individuality: the best recipe belongs to a life, so the choosing should move into the creature, made from its own experience, rather than into a better offline judge.

**Odd/suspicious.** The law over-predicts motion regret. The training-world σ is larger than the fresh worlds' (fresh chosen values are ~0.4 lower than the law's on the same policies). Residuals are spatially correlated along the recipe grid (lag correlation 0.88 material, 0.68 structure), so the iid-noise model is a simplification.

**Main is broken for regrowing Horizon worlds:** `genome/words.json` lost the frankenbolt dialect in merge ed339217 (present in 05c9e239), and after restoring it locally `volumes/material.py` fails (`self.kernel` is a str from FieldRunner). Opened a debt/tech item; did not fix in this PR.

Next: the cognitive test the memory result asks for. Let the tissue choose its memory recipe online from its own life (a judge inside the creature) and compare against the offline designer on held-out stretches of the *same* life. Motion: make the explorer stop proposing when its own design-score spread among the top 3 falls below σ, and spend the rest on re-judging.
