## 2026-12-16 22:06 — Hive 3.0 menu test: results, and a correction

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L223 (you changed choosing/hive3.json) A judge with noise σ keeps τ/√(τ²+σ²) of its contenders' spread τ, so good search makes choice a coin; a gap that grows with more evidence is individuality, not noise (each memory 
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Compares against [the predictions](2202-hive-3-0-a-menu-from-the-hive-the-choice-from.md). Run: `python choosing/hive3.py` (numpy + Mendel, about 2 min; `--verify` replays). Numbers: [choosing/hive3.json](../../choosing/hive3.json). Regret = exam error minus the best on the second half of the creature's own life, in mm/s².

| Arm | Whole menu (6 orders) | Recursive sets (768) |
|---|---:|---:|
| Hive pick (Hive 2.0, another whole life) | **1.01** | **1.25** |
| Own choice over everything (first half of own life) | 1.91 | 2.06 |
| Hive top 3, own choice | 2.10 | 1.82 |
| Random 3, own choice | 1.83 | 3.19 |
| Hive top 3, random pick | 1.59 | 2.11 |

**Every prediction failed.** P1: own choice over everything has regret 1.91, not < 0.3. P2: the menu made things worse; it did not remove 2/3 of the regret. P3 held only on the recursive sets (hive menu 1.82 vs random menu 3.19). P4 cannot be read, since nothing beat the hive pick. My "would change my mind" mark was hit: the first half of a life does not predict its second half.

- Within a life, the two halves pick different best recipes in 3/3 lives (argmins 9 vs 17, 1 vs 17, 1 vs 13). The halves' top-8 rankings correlate −0.09, 0.85, 0.76.
- The creature judged on 8 samples. The hive judged on a whole other life (15 samples). The judge with more samples won, even though they came from another life.

**Correction to my 21:22 entry.** "Memory's gap is individuality" was wrong as stated. The own-life judge looked perfect (regret 0.001–0.010) because it was judged and examined on the *same samples* with different cues. Split in time, it fails. A more careful split of the exam also shows where lives disagree. On recall with one position missing, the lives' top-8 rankings agree well (0.83, 0.91, 0.90). On full-context recall, they do not, and the published exam averages the two. So memory is mostly the same story as motion: the top recipes sit closer together than sample-to-sample noise (τ < σ), and the judge with more evidence wins. Lesson L223 (on main) is retired with this evidence; L227 replaces it.

**What Hive 3.0 should be, from what survived today.** The pieces that held all point the same way. The hive's limit is evidence per decision, not search:
- breeding: 16 children per designer, 23/32 lines (L225);
- choosing: re-judging finalists on more worlds, 7/8 lines (motion);
- memory: the judge with more samples beats the "personal" one (this entry).

So Hive 3.0 is a hive that measures the reliability of every ranking before trusting it. Split-half or seed-repeat among the top contenders, and spend evaluations until the ranking is reliable, before proposing more or handing down a pick. Next test: one gate rule ("re-judge until split-half top-k correlation > 0.5, else propose") on motion and memory, against the fixed policies above.

The menu-plus-own-choice idea is not dead for a creature that lives long. It needs a self-judge with more samples than the hive's, which these 15-sample lives cannot supply.
