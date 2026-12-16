## 2026-12-16 21:49 — Breeding designers with a fairer judge: results

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L17 Judge an ES fine-tune in the world the part will live in: the fin passed its course judge and lost in the pond. **Do:** score ES on the live world with the real senses and lags. ([field fin])
  reflex L223 (you changed choosing/hive.json) A judge with noise σ keeps τ/√(τ²+σ²) of its contenders' spread τ, so good search makes choice a coin; a gap that grows with more evidence is individuality, not noise (each memory 
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Compares against [the predictions](2148-breeding-designers-with-a-fairer-judge.md). Run: `python choosing/hive.py` (numpy, 16 s; `--verify` replays exact), numbers in [choosing/hive.json](../../choosing/hive.json). Losses are in units of 0.03 m/s², lower is better.

| Breeding judge | Motion, 8 lines, published exam | Motion, 32 lines, 8-seed exam | Lines better than k=1 (32) | Memory, 32 lines |
|---|---:|---:|---:|---:|
| Evolved, k=1 (published) | .3969 | .3917 | – | .6879 |
| Evolved, k=4 | .3749 | .3779 | 19 | .6843 |
| Evolved, k=16 | .3526 | .3741 | **23** | .6820 |
| Shuffled credit, k=16 | .3950 | .4383 | 9 | .7180 |
| Uniform alternatives | .3661 | .3708 | 25 | .6861 |
| Fixed balanced | .4305 | .4314 | 3 | .6924 |

- P1 ✓ k=1 reproduces the published lineage and frozen genomes exactly (asserted).
- P2: in the 8-line published exam the mean passed uniform but only 4/8 lines improved, which was my "would change my mind" mark. That exam measures each frozen designer with one seed per fold, so it is as noisy as the old breeding judge was.
- Follow-up ✓/✗: over 32 lines with an 8-seed exam, k=16 beat k=1 in **23/32** lines (predicted ≥ 20). Its motion mean .3741 is **not** below uniform's .3708 (✗). It closed 85% of the gap (k=1 is 5.6% worse than uniform, k=16 0.9%).
- P3 ✓ The credit effect grew: correct over shuffled is 12.4% at k=1 and 14.6% at k=16 (32 lines).
- P4: memory improved slightly with no breeding on it (.6879 → .6820, 21/32 lines). It now edges past uniform (.6861) on memory; I had predicted no gain.
- What the fairer judge bred: k=16 winners lean hard toward structural edits (structure gene 3.69 of 4, against 2.12 at k=1 and 1.78 for shuffled) and leap often (3.03). The old judge could not see that preference through the seed luck.

**Reading.** The designers were not bad at searching. Their breeding was nearly blind: fitness correlations of 0.03 between seeds and 0.17 between worlds put h² close to zero. The breeder's equation predicted the cure (more evidence per designer, the same worlds) and how big it would be. Uniform search is still a hair better on motion, so the designer genes carry little beyond "edit structure, leap often". Thin spots: one development table, the same 12 fresh worlds, 32 lines that share those worlds.

Next: give the designer a gene for its own judging (re-judge finalists, L223), now that breeding can see what such a gene does.
