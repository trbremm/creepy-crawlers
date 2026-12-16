## 2026-12-14 03:37 — Grasshopper peer duration from a relay line: design and predictions


Thread "Replace handwritten parts with trained ones" (claude:b88n99), after PR 389 (ring sway). Next hand piece of the grasshopper's
sequencer: **how long it peers** (`hopper.py`: `S['t'] >= PEER_T * SUBP`, PEER_T = 60 brain ticks, a hand counter).

**Lookup.** L13 (1-tick events are invisible to the compare part) rules out counting the ring's laps through compare copies (each
front lasts 1-2 ticks). The meal burst (log 2026-12-13 02:31) showed that a relay delay line is an exact one-shot timer for a pulse
several ticks wide. Here the pulse is already there: the ring sway's birth kick (+1 on the join for 11 ticks).

**Design (no training).** `PEERSTOP=line`: the birth kick also enters a line of LPEER = 57 relay_avg_s3 slices. Peering ends when it
arrives: one compare copy reads s((x_end + 1) / 2, .7) > 0. The duration is the line's length, as the meal's size was. One structure
starts the sway and later stops the peer. A cap of 200 brain ticks stays as a named scaffold, as in the face phase.
Measured first (one line, 90 ticks): relay_avg_s3 x 57 delivers the kick at tick 60-61 at 1x-3x (peak .91-.93, 15-18 ticks wide),
at tick 26 at ½x (arrives early); relay_avg_s2 arrives weaker (.54-.6). Using s3.

**Predictions.** Peer lengths 61-63 brain ticks at 1x-3x (vs 60), so the live pond ties the hand counter within noise at 1x-3x (64
paired worlds, range seeds 1 and 3, ring sway). At ½x it peers ~28 ticks, before the range cell is warm (WARM 36), so it should be worse there than
the hand counter. What would change my mind: a line that fires early from noise at 2x-3x (peer < 50 ticks in some worlds).

## Results (same entry; 12-14 06:00-07:15, after a session interruption killed the first run)

All arms: ring sway + ring-taught range (range_avg_ring_s1, s3), 64 worlds 700-763, paired against the same arm with the hand
counter (hopper/results/pond_eval_sway_ringpart_k*.json). Files: pond_eval_sway_ringline{,50,54}_k*.json.

**57 slices (as designed).** Peer 63 / 61-64 / 61-64 ticks at 1x / 2x / 3x (no early fire; prediction held), but leaves eaten fell:
seed 1 -1.14 ± .26 / -0.67 / -0.81, seed 3 -0.59 ± .22 / -0.34 / +0.38. The 3 extra ticks are not the cost (0.3 s a jump). The range
is read as the mean of the last 6 outputs, and ending 3 ticks later reads them at another phase of the 23-tick sway. Seed 1's range
error went from .21 to .40 m, and seed 3's from .41 to .21 m. The range cells carry a sway-phase-dependent bias of opposite sign per seed.

**Line length at 1x** (the only constant): 50 slices (56 ticks) -0.45 ± .21 / -0.19 ± .24; **54 slices: peer exactly 60 ticks,
identical to the hand counter on all 64 worlds for both seeds** (d = 0.00, same range errors .21 / .41).

**54 slices at other densities:** seed 1 -0.12 ± .32 (2x), -0.17 ± .31 (3x), +0.48 ± .26 (½x); seed 3 -0.08 ± .28, +0.38 ± .26,
+0.78 ± .31. Peer 58-61 ticks at 2x-3x. At ½x the compare copy fires early (median 26 ticks, 5% at 1 tick) and the grasshopper does
*better* than with the hand counter (both are bad there: 2.2-3.8 leaves).

**Verdict ✓ (extends the PR 389 lead).** The peer duration comes from shelf parts: the sway ring's birth kick runs down a 54-slice
relay line, and one compare copy reads its arrival. It is exact at 1x and ties within noise at 2x-3x. The cap (200 ticks) never acted. What
stays hand-written in the sequencer: the shore stop (water 1 m ahead), the face phase (turn until aligned 10 ticks or 200), and
charge/flight physics.

**Cognition.** The duration needed no counter, only a distance for a signal to travel. But *when* the reading is taken mattered more
than *how long* the creature looked. A perception read out of a rhythmic act must be read at a fixed phase of that act. Here the
line and the sway are born from the same kick, so the phase is locked by construction (Lesson L164: readers carry their producer's timing).

**Next:** the face phase (turn until the eye's arrow is centred for 10 ticks) is the remaining hand sequencer step: a compare copy on
|arrow angle| plus the meal-burst style line could replace the 10-tick hold.
