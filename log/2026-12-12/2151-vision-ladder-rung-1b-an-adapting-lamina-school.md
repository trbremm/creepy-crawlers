## 2026-12-12 21:51 — Vision ladder rung 1b: an adapting lamina school, design and predictions


Follows LOG 2026-12-12 21:38 (the eye's false motion for still textures caps steadying). Script `vision/adapt.py` (docstring = design).
Session claude:qrvqbe.

**What.** Lamina part warm-started from glam_s2/s3/s4 (3 seeds), schooled 1,500 steps at 0.5/1/2/3x with density-averaged links, on scenes
with varied light level (0.3-1.6) and contrast (0.4-1.6), a third still, a quarter with a whole-eye light step; target = Weber change
4 db / (2 Lbar + 0.1), Lbar a 20-tick running mean; still scenes weigh 3x.
**Test** under the FROZEN shelf medulla (medullas s1 at ½/1/2/3x eye density, s5 at 2x; light 0.5/1/1.5 on s1 2x), 48 fresh drums:
false motion (sd across still drums of the eye's mean), offset, signal at a 0.2 turn. Arms: old lamina, old + hand adaptation (scaffold),
adapting lamina. Lamina alone: corr with the Weber target and still-scene leak.

**Predictions.** (1) Lamina still leak drops >= 2x vs glam at 1-3x (3/3). (2) Drum false-motion sd <= 0.02 at eye 2x in >= 2/3 seeds
without retraining the medulla. (3) Signal >= 0.8 of the old eye's (0.27 at 2x) in 2/3, because the medulla was schooled on the old
lamina's output scale; if it drops below, the medulla needs re-schooling on the new lamina (curriculum, as LOG 12-08 17:27). (4) ½x still
weak (old eye is chance at ½x). Would change my mind: if false motion stays >= 0.04 with a clean lamina, the false motion is made in the
medulla, not the lamina, and the medulla school must include still scenes.

### Result (~4 min per seed; `vision/results/alam_s{2,3,4}.json` and `.log`)

**Design flaw first.** All four shelf medullas (gmed_port_s1/s5/s6/s7_c13) were schooled on lamina glam_s**2** (LSEED=2, LOG 12-08 17:27).
Under glam_s3 or s4 even the OLD lamina gives a broken eye (offset 0.2-0.8, signal near 0), so the seed 3 and 4 drum rows test a mismatched
pair and say nothing about adaptation. Only seed 2 is a valid test. Lamina-alone numbers hold for all three.

Lamina alone (fresh scenes, Weber target): corr 0.77-0.85 at 1-3x for both old and adapting laminas (3/3); still leak at 1-3x old
0.016-0.065, adapting 0.017-0.073: **no gain** (prediction 1 failed; the old lamina's leak was already small).
Seed 2 under the frozen medulla s1: false-motion sd at eye ½/1/2/3x: old 0.120 / 0.057 / 0.049 / -, adapting 0.125 / 0.081 / 0.053 / 0.085;
signal at 2x old 0.232, adapting 0.215. Hand adaptation in front: false sd 0.014 at 1x and 2x, signal 0.24 / 0.20 (but a larger offset, -0.10 to -0.16).
Prediction 2 failed; 3 held (0.215/0.232 = 0.93); 4 held (½x 0.12+).

**What it means.** The lamina is not where the false motion is made: its output is already near zero for a still scene. The hand filter works
because it erases the still texture from the input altogether, so nothing reaches the medulla's points. The medulla hears the lamina's
hidden points through its distance links, which still carry the texture, and its school almost never showed it a still texture (speeds come
from cord.line). This is the "would change my mind" branch: the medulla school must include still scenes.

**Next (running).** `vision/stillmed.py`: medulla warm-started from gmed_port_s1/s5/s6_c13 on frozen glam_s2, 1,000 steps at 1-3x, a third of
scenes still, light level and contrast varied. Predictions: false-motion sd <= 0.025 at eye 1-3x in 2/3 seeds; sign scores on fresh moving
scenes within 0.03 of the old medulla (0.85-0.92 at 1-3x); signal >= 0.8 of old. The adapting lamina stays off the shelf (no gain).
