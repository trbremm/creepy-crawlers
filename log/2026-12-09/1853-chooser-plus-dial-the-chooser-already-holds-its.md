## 2026-12-09 18:53 — Chooser plus dial: the chooser already holds its choice; the dial board holds worse


Coordinator 18:51 (owner asked for a re-plan pass): combine the inhibitory chooser (picks) with the decision thread's choice dial (PR 98,
holds; cannot break ties). Decision thread agreed (it drops its own "dial with inhibition" step; wants an arrow-in/arrow-out board).
No training. `neurons/chooser_dial.py`: chooser ring arrow U -> `decide/dial.py` Chooser.step_arrow(GAIN U) (dial part twoway_s2, 12
slices); answer = head angle. Test scenes as the chooser school (N 16, 96 episodes = 288 scenes, 130 tie scenes), ½x-3x.

**New measure, chosen after seeing the earlier results (said plainly):** score WHICH option is chosen, i.e. the peak nearest to the
answer's angle, instead of "the arrow within half a column of a right peak on every tick". The dial rests on a 30 deg grid, so the old
measure cannot score it, and it is also what "holding a choice" means for a consumer. The old bar (strict, every tick from 8) is
unchanged and still missed (0.51).

Ties only; kept = the same option nearest on every tick from tick s to the end of the options; pick = a right option at the end.

| holds 30 ticks (as trained) | pick | kept from 8 | from 12 | from 16 |
|---|---|---|---|---|
| chooser alone (best part, s1 lineage), ½x / 1x / 2x / 3x | 0.96-0.98 | 0.75 / 0.75 / 0.77 / 0.78 | 0.89 / 0.83 / 0.85 / 0.85 | 0.95 / 0.89 / 0.90 / 0.93 |
| chooser -> dial, GAIN 2 | 0.88-0.95 | 0.38-0.41 | 0.51-0.55 | 0.57-0.62 |
| chooser -> dial, GAIN 4 | 0.93-0.96 | 0.35-0.48 | 0.45-0.58 | 0.55-0.63 |
(GAIN 8 as GAIN 4.) Long holds, 120 ticks of options (4x the trained length), GAIN 4, kept from 16 / from 30:
- chooser s1 lineage: 0.88 / 0.91, 0.86 / 0.87, 0.83 / 0.84, 0.84 / 0.86 (½x, 1x, 2x, 3x);
- chooser s2 lineage: 0.91 / 0.94, 0.86 / 0.87, 0.87 / 0.90, 0.88 / 0.88;
- board: 0.54-0.63 / 0.56-0.68 (both lineages).
Files: `neurons/results/chooser_dial_*.json`.

### Reading
- The chooser ring itself **holds its choice**: once settled (tick 12-16) it keeps the same option in 83-95% of tie scenes, through ±8%
  flicker, for 4x the trained hold, at ½x-3x. Most of the "hold failure" of the strict measure was the arrow wobbling within its option
  (precision), not switching. The strict bar stays missed; the choice is held.
- The dial board holds worse (0.55-0.68): it turns one slice per tick (slow to reach the pick, 8-15 ticks for 90-180 deg), and its
  30 deg grid often sits between two close options, so the nearest option flips. The dial suits a few fixed, far-apart options (the
  decision meadow's 3 at 120 deg), not 16 columns of options.
- So the combination is not needed for holding here. For the decision thread: the chooser ring itself is the arrow-in/arrow-out part
  (field of option urges in, arrow out); the dial can sit after it where options are few and fixed.
Next: the spider's "pick the best" school (scored on clear winners, wide/faint options, ½x kept).
