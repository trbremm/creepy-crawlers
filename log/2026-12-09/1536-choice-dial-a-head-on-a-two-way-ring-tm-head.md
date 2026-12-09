## 2026-12-09 15:36 — Choice dial: a head on a two-way ring (TM head ribbon inspiration)


Owner 14:32: "Could the head ribbon idea of the Turing machine help us with the decision making in the integrator? I don't want to force
it there, just be inspired by it" and 14:33: "Overlapping heads like clockwork and different waves controlling them sounds like a
sophisticated design out of simple components". Coordinator sketch: options as slots on a ribbon, a head resting on one = commitment,
drives pull it, writes back where it acts; beware phantom heads (the TM's weak spot).

**Design (decide/dial.py).** The two-way relay (twoway_s*, PR 92) closed into a ring of 12 slices = a DIAL. Its head is a half-ring
domain (+0.8 over 6 slices, -0.8 over the rest). Forward tick turns it one slice one way, backward (G negated) the other; not stepped
between ticks, so the head stays: its place is the commitment. Head angle = the ring's own arrow (no read-out). Options at fixed places:
forage 0, flee 120, rest 240 deg. Urges u_k pull: urge arrow U = sum u_k e_k; torque = |U| sin(angle U - head) feeds a pending count
that fires a tick at ±0.5 (rate DRATE 1.5), at most one per brain tick. Gates from the head: g = clip(cos(head - phi_k), 0, 1).
Urges (by eye, from the hand teacher's terms; URGE=a0,a1,b1,c1,c2,c3): forage .4 + hunger, flee 3 fear, rest fatigue + .5 held - .5 hunger.
No gate cell, nothing new trained. Hand: urges, torque (a cross product), spike maker.

**Bench 0: does a head live on a closed two-way ring?** 1000 random moves, no pull: a 1-slice bump dies within 0-7 ticks (all seeds,
densities); a 3-slice bump dies at 1x-3x in about half the cases; a half-ring domain lives 1000 ticks at 1x-3x for s1 and s2 (position
error 0.14-0.5 slices mean, s3 dies at 3x after 600), dies at ½x after 100-170. Phantom/dying heads are the weak spot, as in the TM.
**Bench 1 (python decide/dial.py): with the pull loop closed** (target jumps between the 3 options every 40-120 ticks): head within
60 deg of the target 100% of settled ticks at 1x-3x, 3/3 parts x 2 draws (p90 error 5-17 deg); every head alive. ½x: right 98-100%,
but 6-63% of heads die (twoway_s2 draw 0: 37% alive).
**Try on training worlds 20000-20127 (1x, chain drives):** dial 6.84 points vs hand rule 6.73 (128 worlds, SEM .55): no tuning.

**Predictions for fresh worlds 9000-9255 (dial part k = eye seed k, k 1-3, chain drives):** within noise of the hand rule at 1x-3x
(hand with chain drives: 6.8-9.2); ½x worse (dying heads). Then: tune the 6 urge numbers by careful ES on training worlds (a gain
school), and think about the owner's "overlapping heads": a second, slower dial (e.g. a day/mood dial ticked by a clock wave) whose
head biases the action dial's urges.

## Results (same day, 16:00-17:25)

**Fresh worlds 9000-9255, 256 per board, chain drives, dial part twoway_s<k> on eye seed k (decide/results/dial_summary.md):**

| seed | density | hand | trained gates | dial by eye | dial tuned |
|---|---|---|---|---|---|
| 1 | 1x / 2x / 3x / ½x | 6.81 / 7.25 / 8.20 / 3.29 | 5.70 / 6.86 / 5.56 / 2.73 | 6.60 / 8.30 / 7.43 / 2.69 | 7.69 / 9.14 / 8.40 / 1.92 |
| 2 | | 8.75 / 8.37 / 7.79 / 4.24 | 7.96 / 7.67 / 7.05 / 2.45 | 7.89 / 7.55 / 7.48 / 4.48 | 7.66 / 6.71 / 8.00 / 3.77 |
| 3 | | 9.11 / 8.23 / 8.49 / 5.92 | 9.29 / 5.95 / 7.15 / 3.65 | 7.88 / 8.14 / 7.60 / 5.23 | 8.00 / 8.05 / 7.54 / 5.83 |

Means 1x-3x (9 boards): hand 8.11, trained gates 7.02, dial by eye 7.65 (94%), dial tuned 7.91 (97% of hand; > gates 6/9).
½x: hand 4.48, gates 2.94, dial by eye 4.13, tuned 3.84 (seed 1 tuned 1.92: caught .80, dying heads).
Predictions: "within noise of hand at 1x-3x" ~ (94-97%, per board -1.5 to +1.9); "½x worse" ✓.

**Urge ES (decide/dial_es.py, 14 gens, 4 pairs, 64 worlds, sigma .1, lr .05; ~35 min each):** check worlds 7.08 -> 9.39 (s1),
8.26 -> 8.68 (s2), 7.69 -> 8.59 (s3). Best urges (a0, a1, b1, c1, c2, c3): s1 .64 1.24 3.10 .62 1.00 .44; s2 .24 .95 3.12 1.18 .57 .53;
s3 .37 1.02 3.08 .95 .48 .55 (from .4 1 3 1 .5 .5). On fresh worlds the tuning helped seed 1 (+1.0 at 1x-3x), not 2 (-0.5) or 3 (0):
on average +0.26, within noise. The by-eye urges were already close.

**Two hands ("overlapping heads like clockwork"), first try (HANDS=2 FOLLOW=P):** a fast WANT dial pulled by the urges, a slow ACT dial
pulled toward the want hand on every P-th beat; gates from the act hand. Training worlds 20000-20127, 1x, by-eye urges: one hand 6.84;
P=1 6.24, P=2 6.34, P=4 4.91 (caught .27). ✗ here: a lagging commitment costs in a world with a fast spider and nothing that pays for
patience. Keep the idea for a world where slow commitments pay (long trips, day/night, a nest).

**Toy:** docs/decide/ brain "choice dial" (default) with the dial drawn on the board (12 slices, lit half, the hand, the three places);
urges = ES best per seed. JS = Python to 1.6e-4; the dial's tick is a threshold, so the parity test follows Python's ticks and counts
where JS alone would tick differently: 0/300 and 2/300 (near-ties).

**What it means.** A head on a ring of shelf parts does the choosing as well as the trained gate cells and nearly as well as the hand
rule, with nothing new trained: its place is the commitment, the urges are arrows, the gates are where the hand points. The weak spot is
the TM's: heads die at ½x on the ring. Next: a ring school for the two-way part (long head lessons on a loop, mixed density) to keep heads
alive at ½x; tiredness written back where the head sits (with the reverse thread's counter); a second dial only where patience pays.
