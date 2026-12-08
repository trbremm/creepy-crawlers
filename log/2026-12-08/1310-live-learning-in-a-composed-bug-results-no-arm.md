## 2026-12-08 13:10 — Live learning in a composed bug: results (no arm reaches the turning bar)


Follows the design in LOG 12:43. `library/live.py`; results `library/results/live_<arm>[_lr001]_s<seed>.json`, logs in `library/results/logs/live_*`.
Leg s2 learns while a 4-segment bug forages, 20 worlds of 60 s in a row; every other part is frozen. Turn ratio = the turn test
(steer ±0.5, wave period 16) after each world, as a share of the teacher's heading change; the bar is 0.7. 3 seeds per arm (frozen: 1).
After round 1 I added two arms: `full` (every tensor of the part learns, LR 0.01) and `teacher` at LR 0.001.

| Arm | turn ratio after 0 / 2 / 5 / 10 / 15 / 20 worlds | straight walk after 20 (m; start 19.8) | change after 20 |
|---|---|---|---|
| frozen | 0.37 throughout | 19.8 | 0 |
| teacher, biases, LR 0.01 | 0.37 / .43 / **.45** / .37 / .31 / .24 (same in 3 of 3) | 11.4–12.7 | bias norm 3.4 |
| teacher, biases, LR 0.001 | 0.37 / .38 / .39 / .40 / .42 / **.43** (3 of 3) | 17.4–17.5 | bias norm 0.39 |
| full part, LR 0.01 | s1 .37 / .50 / .03 / .38 / .01 / .60; s2 up to .61 then .04–.32; s3 .02–.13 | 17.1–19.8 | part norm 2.3–2.6 |
| perturb (no teacher) | 0.37 → 0.31–0.35 | 20.4–21.7 | bias norm 0.26–0.31 |

**Reading.**
- **No arm reaches the bar** (0.7). V1 failed. V2 failed: no-teacher learning does not raise turning in 20 worlds, and it lowers it slightly while straight walking improves a little. Its reward probably favours speed over turning.
  V3 holds only for the slow teacher arm and perturb.
- **The biases-only teacher arm drifts the same way in every seed**, to the third decimal, whatever the worlds. Its gradient is
  systematic, not about the situations the bug meets. Biases set each point's resting level. Turning needs the steer input to scale the stroke, which runs through the links.
  The biases can buy a little turning (0.45) only by giving up walking. At LR 0.001 the same trade is slower: +0.06 turning for −12% walking.
- **Learning the whole part is unstable**: turning jumps between 0.01 and 0.61 from one world to the next. One gradient step per tick
  through one update, with the tick-to-tick correlations of a walking body, is too crude for places and curves.
- **Food** per world is too noisy to read here (the frozen bug alone went from 10.0 in its first 5 worlds to 2.6 in its last 5 different worlds). A food comparison needs matched worlds and more of them.
- **What did work:** learning stayed inside one part. Every other part ran unchanged next to a part that was changing, and nothing else broke. Even when the leg drifted far (bias norm 3.4), the bug still walked and ate.

**Next (proposal, not run).** Live learning as short replays rather than per-tick steps: keep the last few seconds of the leg's inputs and the
teacher's answers, and every few seconds take a few steps through the whole stretch (as the school does, but from the bug's own life),
on the steer-related tensors only. Or fix the leg school first. The leg is the weak part offline too, and live learning cannot add a skill the part has no place for.
