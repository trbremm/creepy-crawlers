## 2026-12-08 11:35 — Ring-attractor port results: fails; the ring neither holds a clean angle nor restores the arrow inside a chain


Follows LOG 2026-12-08 (ring-attractor port design). After the bug fix, run: `PORT=ring CODE=rot JOB=body|invert SEED=1..3 python ribbon/fieldport.py` (RJ 1.2, RG 4.0), then `PORT=ring CODE=rot python ribbon/fieldport.py boards`. 1 run per seed. Files end in `_ring`. Diagnostic: `ribbon/fieldport_ringdiag.py` writes `ribbon/results/field_ringdiag_rot.txt`.

**Parts.** 5 of 6 learn (invert seed 1 stuck again). With a ring port every 6 slices at 96 slices (strict / phase-free): body 0.19 / 0.19, 0.30 / 0.82, 0.20 / 0.36; invert 0.23 / 0.50, 0.51 / 0.53.

**Joins (rot code, learned parts).**

| port | pairs pf / strict (of 20) | 24 seg: pf all / median | 96: pf median | 96: tail amp |
|---|---|---|---|---|
| ring | 8 / 5 | 2 / 0.52 | 0.14 | 0.26 |
| direct (same parts) | 5 / 3 | 4 / 0.50 | 0.14 | 0.15 |
| *passive (10:43)* | *16 / 11* | *10 / 0.96* | *0.21* | *0.18* |
| *hand-written field port (10:19)* | *20 / 20* | *20 / 1.00* | *0.66* | *0.72* |

**Diagnostic** (one pair: body s2, then invert s3, through one ring port; 32 sequences). It compares the arrow at each slice with the arrow of the slice just before the port.
- The port's arrow is 0.75 long (the slice before it: 0.91), and its angle is +37° off, with sd 21° between ticks and sequences.
- The next part's first slice: 0.76 long, −103° off, sd 48°. Six slices on, the angle is lost (sd 129°).

**Predictions.**
- G1 held: 5 of 6.
- G2 **failed**: 8 of 20 pairs.
- G3 **failed**: tail amplitude 0.26.
- G4 held, but trivially: strict 0 of 20.
- G5 **failed**: 2 of 20.

**Reading.**
1. **The ring port does worse than the passive port**, and only a little better than no port.
2. Inside a chain, the ring neither restores the arrow (0.75 against 0.99–1.17 when driven by a clean arrow in the pilot) nor holds a clean angle (sd 21° at the port). My guesses at why, not tested:
   - (a) The ring hears the part's points near it through a local kernel. The part's arrow is a sum over all its points, and single points need not form a clean cosine pattern, so the ring is driven by something other than the arrow.
   - (b) The ring is heard back by the part before it, and the two pull on each other.
   - (c) With 16 points, the bump is pinned to the points (seen in the pilot when stiff).
3. The hand-written port reads the arrow with a global sum and writes one-way. Both are things a local, two-way ring does not do. So, so far, **the working port needs a global read and a one-way write**, and neither comes from topology alone.
4. Possible next steps, not run:
   - drive the ring with the arrow itself (global read), keeping the ring for restoring; this separates (a) from the rest;
   - make the ring one-way (not heard back);
   - use more points on the ring.
