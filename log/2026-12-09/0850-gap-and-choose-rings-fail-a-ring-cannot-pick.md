## 2026-12-09 08:50 — GAP and CHOOSE rings fail: a ring cannot pick one of several near-equal peaks


Continues LOG 2026-12-09 07:47 (design, v1-v3). All runs in the cloud container, 1 thread each. Parts kept on the shelf marked `held` (not ready).

### Probe: two or three radii only (N 12, 1x, 600-800 steps; `spider/results/gap_probe/`)
- Port columns `[F, P]` (hub on s1, s2; hub off s1; `[F, P, P]` s1): loss 0.047 = a ring that outputs nothing (s2 0.035). 0/4.
- The vision eye's ring part (`vision/eye.Part`: trained input gain and read-out per point, `vision/stack.Stack` with averaged links):
  median angle error 1-4 deg and 90-97% within 15 deg at N 12 and 16 in 3 of 4 runs. So the port column is the wrong part for this; the eye
  part (the kind that learned "the brighter of two blobs") can at least compare two or three gaps.

### v4: the eye part on the full school (1-14 radii, ½x-3x, N 12/16/20, 3,000 steps; bump target s1-s3, cos target s1)
Offline at N 16, 1x: median error 10-38 deg (cos s1 9.9, bump s2 12.9, s3 17.3, s1 38.2), within 30 deg 42-79%. 2x and 3x as 1x; ½x worse.
The stop call (arrow length) is near useless (right 0-69%).
Closed loop, frames 500-509, hand stop kept so only "where" is tested (`gap_eval_eye*_hstop.json`):

| part | webs done | radii | gap unevenness (cv) | widest gap |
|---|---|---|---|---|
| hand pick | 10/10 | 16 every time | 0.04-0.12 | 24-27 deg |
| eye cos s1 | 7/10 | 25-48 | 0.54-1.17 | 30-41 |
| eye bump s1 | 6/10 | 26-52 | 0.57-1.09 | 27-38 |
| eye bump s2 | 9/10 | 24-42 | 0.69-1.01 | 29-36 |
| eye bump s3 | 5/10 | 16-52 | 0.44-1.55 | 32-58 |

Webs bundle: radii land next to old ones (the arrow points between two near-equal gaps). With the ring's own stop as well, the spider
stops after 1-6 radii (`gap_eval_eye*_try.json`). **0 of 4 parts reach the bar.**

### CHOOSE: the missing skill on its own (`spider/choose_school.py`)
Every failure above, and the antennae's commit (11 designs, LOG 00:51), is one skill: pick ONE of several near-equal peaks and light only it.
School on made-up fields: 1-6 peaks, half the scenes with the top 2-3 within 5% (any of them is right), 3 x 40 ticks with state carried,
eye part with and without the hub channel (mean of the read-outs one tick earlier), ½x-3x, N 12/16/20, 3,000 steps.
Scored by where the ring arrow points: "one" = within half a column of a right peak, "split" = more than a column from every peak.
Baselines on the same scenes (N 16): copying the field one 0.35 (ties 0.19), field to the 4th power 0.48 (0.25), a hard argmax 1.00.

| run | one (N 16, 1x) | one on ties | split | 2x / 3x one |
|---|---|---|---|---|
| hub s1 | 0.10 | 0.17 | 0.82 | 0.08 / 0.05 |
| hub s2 | 0.42 | 0.24 | 0.36 | 0.44 / 0.45 |
| hub s3 | 0.50 | 0.29 | 0.27 | 0.50 / 0.49 |
| no hub s1 | 0.37 | 0.20 | 0.48 | 0.17 / 0.30 |

**0 of 4: no run beats sharpening the field (0.48); on ties all stay at 0.17-0.29.** The hub (a shared average every column hears) did
not give competition. These rings learn smooth maps of their input; breaking a symmetry (choosing) is not something gradient descent on
these local volumes found in 3,000 steps, here or in the antennae's commit or the ring-attractor port (LOG 2026-12-08 11:35).

### What this says and what next
- The hand gap pick stays in the spider. The finding is the useful part: **choosing is the one skill none of our schools has made**, and two
  creatures need it (spider radii, antenna commit).
- Ideas not tried: a choice by shape (a ring whose shape is bistable, e.g. the even-seam memory bit of `ribbon/PLAN_basic_volumes.md` §1;
  a winner made by a wave race); choosing by the body (the spider turns at the hub and the first gap wider than a mark wins, read by shelf
  hold + adder); noise injected during the school so ties must be broken.
- Next in this thread: the bend board's follow-the-leader gap (a smooth, local skill: the kind these parts learn well).
