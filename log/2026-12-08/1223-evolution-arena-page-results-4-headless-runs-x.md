## 2026-12-08 12:23 — Evolution arena page: results (4 headless runs x 40 generations)


Follows LOG 2026-12-08 12:15 (design and predictions).

**Run:** `node docs/arena/run_node.js SEED 40` for SEED 1-4, default settings (24 bugs, 36 food, 60 m wrapped square, seasons of 2000 ticks, no spiders). About 9-10 s per generation per process on this container. Raw output: `docs/arena/results/headless_s{1..4}_g40.json` (full history per generation: best, mean, median, worst, species counts, champion genome).

**Code:** `docs/arena/build.py` (copies Sim + VBUG from `walk/web/index.html` into `docs/arena/parts.js`), `docs/arena/arena.js` (engine, Island class with `emigrants`/`immigrate` hooks for migration later), `docs/arena/run_node.js` (headless), `docs/arena/index.html` (the page: glyph arena, ink-portrait bug glossary, chart, champions).

**Numbers (4 seeds):**

| seed | mean gen 0 | mean gens 35-39 | best gens 35-39 | segments gen 0 → 35-39 | wave-1 share gens 0-4 → 35-39 | best ever |
|---|---|---|---|---|---|---|
| 1 | 4.88 | 8.07 | 15.0 | 6.4 → 4.5 | 0.14 → 0.03 | 19 (2211, 5 segs, gen 31) |
| 2 | 5.58 | 7.32 | 16.0 | 5.0 → 3.9 | 0.09 → 0.06 | 21 (2332, 4 segs, gen 37) |
| 3 | 5.04 | 7.53 | 15.4 | 6.2 → 4.7 | 0.12 → 0.01 | 21 (3122, 5 segs, gen 10) |
| 4 | 5.21 | 8.06 | 15.2 | 5.5 → 4.5 | 0.07 → 0.03 | 20 (3313, 5 segs, gen 4) |

Mean by decade (gens 0-9, 10-19, 20-29, 30-39): s1 7.05 / 7.89 / 7.16 / 8.03; s2 7.06 / 7.42 / 7.47 / 7.55; s3 6.71 / 7.53 / 7.76 / 8.11; s4 7.18 / 7.53 / 7.33 / 7.89.
The champion (kept unchanged as an elite) won again in only 18 of 156 seasons: season luck is large.

**Against the predictions:**
1. ~ Mean rises within 10 generations: yes, but from 5.2, not ~2 (the wrapped square with 36 pellets feeds even poor walkers a little). 5.2 → ~7.3 by gen 4-5, then a plateau.
2. ✓ Wave seed 2 rises in all 4 runs (0.40-0.46 → 0.51-0.97 of bugs); wave seed 1 nearly dies out. The other slots end differently per run (seek seed 1: 0.46→0.58 in s1 but 0.47→0.21 in s3), so there is no single best species.
3. ✓ Bodies shrink in all 4 runs (5.8 → 4.4 segments on average), none below 3.9.
4. ✗ (as feared) No visible gain from the bias shifts and eye gain after gen 5: decade means move by less than the run-to-run spread.

**Odd / caveats:** fitness is one season of 40 s with shared random food, so one score is very noisy; elites are not re-scored. The 81 species × 8 segment counts is a small space: most of the gain is choosing among existing parts. Spiders are hand-written and the bugs cannot sense them (default off).

**Page check:** headless Chromium (Playwright), 1360×900 light and dark, 400×800 phone: no console errors; arena stays pinned (sticky column, then the pin.js corner pane on the phone).

**Next (if the owner wants):** score over 2-3 seasons or re-score elites to beat the noise; let evolution reach a part with more room (e.g. a per-leg phase offset on the wave port); island migration between browsers once a store exists.
