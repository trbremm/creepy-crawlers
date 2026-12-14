## 2026-12-13 22:24 — Grasshopper sway and parallax seam from one shelf relay ring: design, scan, predictions

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L13 (you changed added line matches ~latch|pulse|window) Small leaky cells make one smooth monotone kink; window, latch-with-reset and pulse-stretcher cells failed (0/9, 0/3, 0/12). **Do:** split a two-kink job into one-kink parts (two c
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Thread "Replace handwritten parts with trained ones" (claude:b88n99). Owner 12-13 21:20: "let's eradicate handwritten parts that are stable".

**Ranking by stability** (last change of the code, 12-13 22:00): grasshopper sway + seam (hopper/, untouched since 12-09 bar a bulk
commit) first; then the meadow drives' last hand pieces (fatigue effort rate, adding close meals; log 2026-12-13 02:31, 03:03); then
sequencers (grasshopper walk/peer/jump, spider out/home/spiral). Left out as not stable or owned elsewhere: pillbug wants (12 commits
today), fish head (PR 357 open), BOLT body card (PR 372, merged 21:09), the beat vote and every hearing piece.

**What is hand-written in peering** (hopper/peer.py): `sway(t)` = 0.6 m sin(2 pi t / 72 eye ticks), the head's sideways motor, and
`seam_sign(t)` = -sign(sin(2 pi (t + 2) / 24)), the half-turn seam on the parallax join that rectifies D, switched by the motor's phase.

**Replacement by operation, no training** (`SWAY=ring`, `peer.RingSway`): one shelf relay ring, relay_avg_s3 x NRING closed through a
half-turn seam (period ~2(n + 1) brain ticks; n = 10: 23 at 1x-3x, 24-26 at ½x; n = 11: 25-26). Its slices hold the last half period
of a square wave, so their MEAN is a triangle: sway command u = GSW x mean, the head following u linearly over the 3 eye ticks of a
brain tick. The seam is switched by the same ring: -sign(x of slice KSEAM). Reasoning: sign(triangle 2 ticks ahead) = the square wave
6 - 2 = 4 ticks late. The ring is born at the start of each peer (join hears +1 for n + 1 ticks), as the sine starts at phase 0.
Cognition: one rhythm both moves the head and times how the eye's signal is read. The perception is gated by a copy of the motor
command (efference copy), and both are one structure, not two clocks that must agree.

**Scan at 1x** (range seed 1, 256 scenes, scan seed 99; `python hopper/sway_eval.py scan` -> hopper/results/sway_scan.json):
KSEAM 2-6 at n 10: median |error| 1.44/.79/**.62**/.64/.96 m (4 as reasoned); n 11 best .76. Swing gain at n 10, k 4: GSW 1.0 1.47
(bias +1.47: too little sway reads as far), 1.15 1.04, 1.28 .62, **1.45 .48 (p90 .91, bias -.01)**, 1.6 .47 (p90 1.21, bias -.42).
Sine on the same scenes: .42 (p90 .85). Picked n 10, KSEAM 4, GSW 1.45.

**Predictions for the test proper** (fresh scenes, seed 1; range seeds 1-3 on their own eyes; ½x-3x; 512 scenes each): ring within
.1 m of the sine's median and within .2 m of its p90 at 1x-3x for 3/3 range seeds; both inside the part's bar (.6/1.5) at 1x-3x;
½x worse for the ring (its swing drops to ~.57/.78 and period 24-26). Then the live pond (hopper.py eval, ring vs sine on the same
worlds): eaten within noise. What would change my mind: a seed whose error grows with density (the ring's period at 2x/3x is 23 like
1x, so it should not).

## Results (same entry, after the runs; 12-13 22:30 to 12-14 02:00)

**1. Isolated, old range parts taught on the sine** (`NB=1024 python hopper/sway_eval.py` -> hopper/results/sway_eval.json; fresh scenes
seed 1, settling drawn per 128 scenes; median |error| (p90), bias):

| range seed | density | sine | ring |
|---|---|---|---|
| 1 | 1x / 2x / 3x | .40 (.87) / .43 (1.32) / .50 (1.60) | .41 (1.15) / .43 (1.15) / .63 (1.78) |
| 3 | 1x / 2x / 3x | .50 (1.04) / .56 (1.36) / .77 (2.11) | .55 (1.06) / .97 (1.64) / 1.11 (2.29) |
| both | ½x | 2.1-2.4 | 1.8-2.3 |

The prediction (ring within .1 m of sine at 1x-3x, 2/2 seeds) held for seed 1 at 1x-2x and for seed 3 at 1x only. Seed 3 reads
.6-.9 m farther than the sine at 2x-3x. Two fixes on the way: (a) NORM=1, which divides the triangle by the ring's own mean |x|, because the relay
swings 4-7% less at 2x-3x (swing then 1.15 at every density). This did not remove seed 3's bias, so amplitude is not the cause. (b) Range seed 2 is
dead (1.95 m whatever the sway, its eye; as on 12-09) and eye chi_mirpair_s4 is not in the repo, so only seeds 1 and 3 can be tested.
An early run with one settling length for all 512 scenes made the 2x-3x biases swing by ±1.5 m between draws. Draw it per 128 scenes.

**2. Range cell schooled on the ring's own sway** (`SWAY=ring TAG=_ring SEED=k EYE=k STEPS=8000 python hopper/range_school.py`, k = 1-3,
~5 min each; library/parts/range_avg_ring_s{1,3}, hopper/results/range_ring_s*.json). med_mean6 at upstream 1x / 2x / 3x (range part
at 1x-3x): s1 .33-.35 / .48-.52 / .78-.79 (the sine-taught v3 s1: .32-.42 / .42-.45 / .67-.71); s3 .52-.90 / .56-.63 / 1.11-1.25
(v3 s3 .48-.52 / .67-.74 / -); s2 dead (1.9 m, its eye). None meets the part's bar at 3x upstream, as for v3. Not ready.

**3. Live pond** (`hopper.py eval`, 64 worlds 700-763 paired, 90 s; SWAY=sine with range_avg_v3 vs SWAY=ring with range_avg_ring;
hopper/results/pond_eval_sway_{sine,ringpart}_k{1,3}.json). Leaves eaten, ring minus sine (paired sem):

| range seed | 1x | 2x | 3x | ½x |
|---|---|---|---|---|
| 1 | -0.06 ± .26 | **+1.12 ± .30** | +0.06 ± .35 | +0.48 ± .20 |
| 3 | **+0.75 ± .28** | **+1.34 ± .41** | -0.64 ± .34 | +1.28 ± .23 |

Means: sine 8.9/8.9 (1x), 5.9/6.3 (2x), 7.7/8.1 (3x); ring 8.8/9.7, 7.0/7.6, 7.8/7.4. Range error median, sine vs ring: 1x .25/.40
vs .21/.41; 2x .92/.97 vs .71/.75; 3x .70/.83 vs .63/1.09.

**4. Cut controls** (1x, 64 worlds, ring + ring-taught range; pond_eval_sway_cut_*): no sway (GSW=0): 2.1 / 3.6 leaves (-6.8, -6.1),
range med 3.3 / 2.7 m. Seam held at +1 (KSEAM=-1): seed 1 2.4 leaves (-6.4, range 3.1 m); **seed 3 9.6 (-0.1 ± .2, range 1.07 m)**.

**Verdict ✓ lead.** The ring sway and its seam, with a range cell schooled on that sway, tie or beat the hand sine in the live pond. It
is better at 2x (both seeds) and ½x, ties at 1x, and range seed 3 loses 0.6 at 3x. Cutting the sway kills the behaviour, so the ring is load-bearing.
Surprise: range seed 3 does not need the seam. Its cell reads the unrectified parallax well enough (range 1.07 vs .41 m, but leaves
unchanged). The seam is an operation we put in for the range school's sake, and one of two seeds routed around it. Toy: docs/hopper
"parts + ring sway" arm (re-recorded worlds.js; the old arms' runs replay unchanged). Default stays sine until verified (pool lead).

**Cognition.** One structure, the ring, now both makes the movement and schedules the reading of its consequences. This is an
efference copy that cannot drift out of phase with the motor, because it is the motor. It also showed that a perceptual part learns the motor's waveform
along with the world: the sine-taught range cell misread a triangle sway by up to .9 m. The motor rhythm and the reader are a pair,
and replacing one means re-schooling the other (or schooling the reader on several rhythms).

**Next:** the sequencer (stop at the shore, face, peer 2.5 sways, charge). The ring's lap count could time the peer (60 ticks = 2.6
ring laps) instead of the hand counter: a 'how long to peer' clock from the same ring.
