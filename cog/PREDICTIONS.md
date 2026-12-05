# Cognition schools: predictions written before running (2026-12-04 23:25)

## School 1: extrapolate (predict a dot's position 0.5 s ahead)
Train: steady motion and falls, start inside the box |x|,|y| < 1, speeds up to 1, gravity 0.5-1.5, 40 observed steps (dt 0.05).
Lobes (3 seeds each): GRU-abs (24 units, absolute positions), WIN-abs (MLP on the last 3 positions), WIN-rel (MLP on the last 3 positions
relative to the newest one, predicts the displacement), NOW (MLP on the current position only: the no-skill control).
- P1: NOW fails everywhere (cannot know velocity): error close to "assume it stays put".
- P2: in range, GRU-abs, WIN-abs and WIN-rel all beat the hand rule "constant velocity from the last 2 frames" on falls.
- P3: far away (start shifted by +3), GRU-abs and WIN-abs fail (worse than the constant-velocity rule); WIN-rel is unaffected.
- P4: stronger gravity than trained (2.5) and faster (speed 2): all learned lobes degrade; WIN-rel least, but none matches exact physics.

## School 2: correlate in time (which flashes did my pokes cause?)
Two flash channels; one follows my pokes after a delay d (fixed per episode, train d = 2-8 steps, follows 90% of pokes), the other flashes
at random at the same rate. The lobe sees its own pokes (efference copy) and both channels for 60 steps, then says which channel is "mine".
Lobes (3 seeds): GRU 24 with pokes; control: same GRU without the poke input.
- P5: GRU with pokes >= 95% in range, 3 of 3; control 45-55%.
- P6: delays longer than trained (12-16): GRU falls below 70%.
- P7: weaker link (60% of pokes followed): GRU stays above 80%.

## School 2, revised (owner, 23:21: "correlation should leverage the moiré lessons about the neuron lattices")
Added lobe LATTICE: the poke stream drives a bank of periodic "hands" (phasors) with periods 2, 4, 8, 16, 32 steps (x2, the odometer
of the path-integration result); each hand leaks after about two of its own turns, so coarse hands remember long. For each flash channel
and each hand, the flashes accumulate the hand's phase at the flash moment: a channel caused by my pokes at a fixed delay adds up in
step (coherent), a random channel does not. One small readout, SHARED across all hands (the same rule at every scale), scores each
channel from its per-hand coherence; scores are summed over hands. Learned: only the shared readout (about 30 numbers).
Range test: add a 64-step hand at test time, no retraining.
- P8: LATTICE >= 95% in range, 3 of 3, with about 30 learned numbers against the GRU's ~2,000.
- P9: delays 12-16 (beyond training, inside the 32-step hand): LATTICE stays >= 90% (GRU < 70%, P6).
- P10: delays 40-60 (beyond the largest hand): LATTICE drops; adding a 64-step hand at test brings it back to >= 85% without retraining.
- P11: weaker link (60%): LATTICE >= 85%.
Leak check (handoff pitfalls): a control LATTICE fed shuffled pokes (same count, wrong times) must sit at 45-55%.

## Leak found and fixed (23:45, before any result was reported)
First version: the "other" channel flashed at a fixed rate over the whole episode, while "mine" lost the flashes of pokes whose delay ran
past the end. With long delays the flash COUNT gave the answer away: the lattice fed shuffled pokes scored 63-67% at delays 12-60.
Fix: the other channel is caused by a hidden, independent poke stream with the same delay and link, so both channels have the same
statistics and only the timing relative to MY pokes tells them apart. All runs repeated on the fixed task.

# Outcomes (2026-12-05 00:05), 3 seeds unless noted
## Correlate in time (fixed task; accuracy in range / delay 12-16 / delay 40-60 / weak link)
- ideal-ish observer (best-lag coincidence count): 98 / 97 / 100 / 90
- GRU 24 with pokes (2,113 numbers): 97-98 / 51-53 / 49 / 90-91 -> P5 held, P6 held (worse than predicted: chance), P7 held
- GRU without pokes: 48-52 everywhere -> control held
- LATTICE v1 (leaky phasors per hand, shared readout, 31 numbers): 93 / 61 / 49 / 85; +64 hand 41 -> P8 failed, P9 failed, P10 failed, P11 held
- LATTICE v2 (read the clock across hands, 2 learned numbers; 1 seed): odo5 85 / 74 / 56 / 73; odo6 86 / 82 / 63 / 72; vernier 16 hands 83 / 70 / 86 / 71
- LATTICE v3 (one self-correcting lattice timer per recent poke, K = 8 slots, hands 2-32 x2, votes per elapsed time; 2 learned numbers):
  97 / 92-94 / 96 / 86-87 (3 of 3); +64 hand 97-98 / 94-95 / 97 / 88-89
  neuron noise 0.3 rad/step: with self-correction unchanged (97 / 93 / 96 / 86); without 88-90 / 58-60 / 50-52 / 74-76
  shuffled pokes: 49-54 everywhere (no leak)
## Extrapolate (error of the 0.5 s-ahead position; box is 2 wide; "cv" = constant velocity from the last 2 frames)
  steady / falls / far +3 / gravity 2.5 / speed 2 / 80 steps
- rules: stay 0.39 / 0.76 / 0.57 / 1.71 / 0.87 / 0.79; cv 0.037 / 0.141 / 0.090 / 0.345 / 0.092 / 0.088
- NOW (current position only): 0.31-0.34 / 0.35-0.37 / 0.90-0.96 / 0.93-0.96 / 0.53 / 0.61 -> P1 held (no velocity: near "stay" or worse out of range)
- WIN-abs: 0.05 / 0.06 / 0.20 / 0.22-0.24 / 0.10-0.12 / 0.22-0.25
- GRU-abs: 0.03 / 0.04 / 0.51-1.19 / 0.15-0.19 / 0.09 / 0.21-0.23
- WIN-rel: 0.05 / 0.06 / 0.06 / 0.27-0.29 / 0.09-0.10 / 0.07
-> P2 held (falls: all 0.035-0.064 vs cv 0.141, 3 of 3 each); P3 held (abs lobes fail far away, WIN-rel unaffected, 3 of 3);
   P4 partly failed: all degrade at gravity 2.5, but WIN-rel degrades MOST (0.28) and the GRU least (0.15-0.19).

## School 2b: one network at several clock speeds (owner, 04:00: "add networks trained to different times") — written before running
The GRU trained on delays 2-8 (60 steps) is copied at speeds x1, x2, x4, x8: copy s sees the last 60*s real steps pooled into 60 steps
(a pooled step is 1 if any poke / flash fell in it). Episodes are 480 real steps. Combined answer: the copy with the most confident vote.
Also reported: each copy alone, and the best single copy per test (an oracle, to separate "a copy can do it" from "the combiner picks it").
- P12: the bank gets delays 12-16 and 40-60 above 85% (single GRU at chance), slightly below the lattice timer (93 / 96).
- Risk noted in advance: at speed x8 a pooled step holds a poke about 57% of the time (rate 0.1 per real step), far denser than training;
  if the copies fail it will be this, not the idea of speeds itself.
### Outcome 2b (3 seeds, accuracy %, 480-step episodes)
| | 2-8 | 12-16 | 30-40 | 40-60 |
| copy x1 (the GRU as trained) | 98 | 49-51 | 50 | 48-49 |
| copy x2 | 89 | 95-96 | 49-53 | 51-53 |
| copy x4 | 65-66 | 93-95 | 76 | 54-55 |
| copy x8 | 45-49 | 70-77 | 81-90 | 73-85 |
| bank, most confident copy | 91-95 | 86-89 | 61-71 | 54-60 |
| bank, sum of votes | 93-94 | 92-95 | 65-73 | 56-62 |
| bank, 5-number combiner trained on delays 2-60 | 72 | 89-92 | 84-89 | 70-78 |
-> P12 held for 12-16 (a copy at x2 alone: 95-96, above the lattice's 93), failed for 40-60 (best copy 73-85, best bank 70-78).
   The risk named in advance is the cause at x8: pooled steps are crowded (a poke in ~57% of them). And no fixed way of combining the
   copies is good at every delay: confidence and vote sums let a wrong copy win; a trained combiner trades short delays away (72 at 2-8).

## School 2c: a network that watches a network that counts (owner, 04:08, "more towards brain waves") — written before running
Counter (frozen while the watcher learns; sees only my pokes):
 - lat1: lattice hands as oscillators (periods 2-32, x2; cos and sin of each = 10 numbers), every poke resets them to zero phase.
 - lat8: the same in 8 slots, each poke resets the next slot (80 numbers).
 - gru: a GRU (24 units) trained in a count school: output the steps since my last poke (clipped at 40).
 - rand: the same GRU untrained (control).
Watcher: a GRU (16 units) that never sees pokes; it sees the counter's activity and the two flash channels; says which channel is mine.
Trained on delays 2-8. Leak control: the watcher reads the counter of a different episode.
- P13: lat1 >= 90% in range and >= 80% at 12-16 (phase locking carries to new delays); about chance at 40-60 (intervening pokes reset it).
- P14: lat8 >= 85% at 12-16 and at 40-60.
- P15: gru counter >= 90% in range, < 65% beyond it.
- P16: rand below gru in range; wrong-episode counter 45-55% everywhere.
### Outcome 2c (3 seeds; accuracy % in range / 12-16 / 40-60 / weak link)
- lat1 97 / 50-53 / 51 / 91-92; lat8 94-97 / 41-49 / 47-51 / 86-89; gru counter (counts to 0.2-0.3 steps) 95-97 / 48-56 / 50-51 / 88-91;
  rand counter 92-98 / 50-56 / 47-53 / 80-89; lat8 read from the wrong episode 50-54 everywhere.
- P13 failed (12-16 at chance), P14 failed, P15 held, P16 failed (an untrained counter is as good as the trained one in range), leak control held.
- Reading: every watcher learns the practised rhythm positions (which phases mean "mine"), never "always the same phase". The hand-built
  vote pile-up (v3) is what generalises; it is a readout rule, not a counter property.

## School 2d: make the watcher learn "always the same phase" — written before running
Phase-shift practice: in each training episode the lattice hands are all turned by the same random time shift (0-63 steps, consistent
across hands, as an unknown extra delay would). The practised delays then no longer sit at fixed phases, so memorising them cannot score;
only consistency can. Test unchanged (no shift).
- P17: lat8 watcher with shift practice >= 80% at 12-16 and at 40-60 in at least 2 of 3 seeds, and stays >= 90% in range.
### Outcome 2d: lat8 watcher with phase-shift practice: 48-53% everywhere, in range too (3 of 3). P17 failed.
With memorising blocked, the 16-unit watcher learns nothing in 1,500 steps: comparing phases across events and slots is a relational
computation it does not find. The rule "the same delay every time" stays hand-built (v3's vote pile-up).

## School 2e: geometry (owner, 04:23: "volume topology matters; try a different geometry") — written before running
TAPE: 64 cells in a row; my pokes ride a conveyor (cell i holds my poke from i steps ago; fixed, not learned). Every cell runs the SAME
small learned rule on [what is on the belt here, this channel's flash, its own state, its two neighbours' states] and keeps a running state
(it adds the rule's output each step). Channel score = the strongest cell's readout. Each channel is run separately through the same cells.
RINGS: the belt bent into rings of 2, 4, 8, 16, 32 cells (cell j of ring P holds my pokes whose age is j mod P); the same rule in every
cell of every ring; score = sum over rings of each ring's strongest cell.
Controls: TAPE_UNTIED (every cell has its own rule), TAPE with shuffled pokes. Trained on delays 2-8; 3 seeds.
- P18: TAPE >= 85% at 12-16 and 40-60, 3 of 3; about the hand-built lattice timer (92-96).
- P19: RINGS >= 85% at 12-16 and 40-60; a little lower in range than TAPE.
- P20: TAPE_UNTIED near chance (<= 60%) at 12-16 and 40-60. Shuffled pokes 45-55%.
- Interim (seed 1, before the other runs): TAPE 96 / 61 / 53 / 86. Suspected cause: the neighbour links let information spread from the
  tape's start, so cells can learn where they are and stop being alike. Added TAPE_NONB (no neighbour links). Same predictions apply to it.
- Change before the main runs: learning rate 1e-2 (then 3e-3), 600 steps, for every geometry: TAPE_NONB seed 1 sat at chance with 3e-3 (a plateau), but learned in 100 steps at 1e-2.
- Runs at 1e-2: 1 of 6 learned (TAPE_NONB seed 1: 99.5 / 97.5 / 70 / 95 — it DID carry to new delays); the other 5 sat at chance. A training
  problem, not the geometry. Changed for all geometries (v2 of the runs): soft maximum (log-sum-exp) over cells so every cell gets a signal,
  state steps scaled by 0.1, states read per 60 steps (so the 160-step test is on the same scale), gradient clipping 1.0.
### Interim outcome 2e (v2 training), accuracy % in range / 12-16 / 40-60 (160 steps) / weak link
- TAPE_NONB: 99 / 97 / 59 / 97; 99 / 95 / 54 / 94; 87 / 71 / 51 / 78.  TAPE (with neighbours): 99 / 96 / 52 / 94; chance (did not learn); 95 / 80 / 52 / 79.
- Diagnosis (TAPE_NONB seed 1): practised delays 2-8 in a 160-step episode: 65%. Delays 30-40 in 100 steps: 90%; 40-60 in 100 steps: 77%;
  20-30 in 60 steps: 80% (few caused flashes fit in 60 steps). So the far cells do carry the skill; what breaks is the longer EPISODE:
  the cells' running state was never run past 60 steps (the cell's own extrapolation in time).
- Fix (v3): train on episode lengths 60, 100 and 160 (delays still 2-8 only). P18 judged on v3.
### Outcome 2e v3 (mixed episode lengths): nothing learned. TAPE_NONB 3 of 3 at chance everywhere (49-59), in range too; the shuffled and
untied controls (1 seed each, mixed lengths) also at chance, so they say nothing. Mixing lengths made training stall, it did not fix length.
### Verdict on P18-P20 (05:25)
- P18 failed as written (40-60 not reached; not 3 of 3). But its core held where training worked: TAPE_NONB 2 of 3 and TAPE 2 of 3 learned,
  and those carried to delays 12-16 at 95-97% (the plain GRU: 51-53). A third seed of each learned partly (87 / 71; 95 / 80).
- Far delays (40-60) fail through episode length (practised delays in 160 steps: 65%), not through cell position (30-40 in 100 steps: 90%).
- P19 (rings) and P20 (untied, shuffled) not tested properly: rings not run; the controls only ran in the stalled mixed-length setting.
- Training is the weak point: from 3e-3 to 1e-2 and soft maximum, 4 of 9 single-length runs still stalled at chance.

## School 2f: tape v4 (owner, 04:57: "can we try that here?") — written before running
Change: each cell's state is LEAKY (each step: state = 0.98 * state + 0.02 * rule output, a memory of about 50 steps), so it settles to
a steady level whatever the episode length; no per-60 rescaling. Rings get the same leak on their inputs (old pokes fade, 0.98 per step).
Trained on delays 2-8, 60-step episodes only; lr 1e-2 then 3e-3, soft maximum, clipping. 5 seeds for the main tape (no neighbour links).
- P21: at least 3 of 5 seeds train (>= 90% in range); those reach >= 85% at 12-16 AND at 40-60 (160 steps).
- P22: practised delays in a 160-step episode >= 90% (the length problem is gone).
- P23: untied cells (own rule each; 3 seeds): <= 60% at 12-16 and 40-60, whatever they do in range. Shuffled pokes (2 seeds): 45-55%.
- P24: rings (3 seeds): >= 85% at 12-16 and 40-60 when they train.
- v4 changes made after seed 1 stalled (before any v4 result counted): starting weights larger (rule output and readout x1.0, the two channels
  differed by 0.001 at the start and the gradient was noise), 1,500 steps instead of 600. Same for every v4 run.
- Leak found in v4: the tape fed SHUFFLED pokes scored 61-76% (should be 45-55). Cause: the number of my pokes is kept by shuffling, and
  my channel's flash count follows my poke count, while the other channel's follows the hidden stream's count. A volume that adds things
  up can compare counts; the GRU control and the hand-built lattice could not. Fix (task v3): the hidden poke stream is my own poke train
  shuffled in time, so both channels come from the same number of pokes. Re-run on the fixed task: tape seeds 1-2, shuffled control,
  untied control. The earlier v4 numbers stay in the log but the verdict uses the fixed task.
### Outcome 2f (v4 leaky tape), accuracy % in range / 12-16 / 40-60 (160 steps) / weak link / practised delays in 160 steps
Fixed task (same poke count on both channels): tape seed 1 99 / 96 / 100 / 94 / 100; seed 2 99 / 95 / 100 / 94 / 100;
  shuffled pokes 49-53 everywhere (no leak left); untied cells 96 / 42 / 45 / 86 / 100.
Earlier task (count leak open): tape seeds 1-5 99-100 / 98-99 / 98, 100, 54, 99, 92 / 96-97; untied (2 seeds) 96-97 / 54-56 / 49-51;
  rings (2 seeds) 99 / 96-97 / 52-64; shuffled 61-76 (the leak).
- P21 held (5 of 5 trained after the init fix; 4 of 5 >= 85% at both new ranges; seed 3 failed long episodes: 54 at 40-60, 50 for practised
  delays in 160 steps). P22 held in 4 of 5. P23 held (untied 42-56 beyond range; shuffled 49-53 on the fixed task). P24 failed: rings carry
  to 12-16 (96-97) but not to 40-60 (52-64); the leaky ring inputs blur old pokes together.
- One shared rule, 237 numbers, practised only on delays 2-8 in 60-step episodes, reaches 95-100% on delays 12-60 in episodes up to 160
  steps, near the ideal counter (97-100). The same cells with their own rules each (15,168 numbers) are at chance beyond the practised cells.

## School 3a: train a conveyor (owner, 05:43) — written before running
64 cells in a row, 4 numbers each; ONE shared rule (MLP on [own state, left neighbour's state] -> new state); cell 0's left neighbour is my
poke. A shared read-out says, at every cell, "was there a poke i steps ago?". Trained with that answer given (a copy school), on a length
curriculum (8 -> 16 -> 32 -> 64 cells). Arms: noise on every cell's state at every step during training (0.3) vs no noise. 3 seeds each.
Measured: balanced accuracy (mean of hit rate and correct-rejection rate) at cells 8 / 32 / 64, and at cell 128 (a longer tape than
trained), with test noise 0 / 0.1 / 0.3.
- P25: noise-trained rules stay >= 95% at cell 64 under test noise 0.1, 3 of 3; and hold >= 90% at cell 128 (range by adding cells).
- P26: noise-free rules pass at 8 hops (>= 95%) but fall below 80% at cell 64 under test noise 0.1 in at least 2 of 3.

## School 3b: what code does a free memory choose? (rung 3) — written before running
A free linear recurrent layer (32 units, h = A h + B poke) with a linear read-out per lag must report "was there a poke L steps ago" for
lags sampled from NARROW (2-8) or WIDE (2-60). 3 seeds each. Then the eigenvalues of A: angle = frequency (waves), size = how slowly it fades.
- P27: WIDE gives many complex eigenvalue pairs with spread frequencies (a Fourier-like bank) and sizes close to 1; NARROW gives mostly fast-
  fading modes (sizes well below 1) with fewer distinct frequencies. WIDE recall at lags 40-60 well above chance; NARROW at chance there.
- Added after the first 3b runs (before reading anything into frequencies): the orthogonal starting matrix already has spread rotations,
  so "complex pairs with spread periods" cannot be credited to learning. Extra arm: start A with NO rotation (0.5 x identity + 0.01 noise),
  WIDE and NARROW, 3 seeds. P27b: under WIDE, rotations (complex pairs) appear from a rotation-free start; under NARROW fewer.
### Outcome 3a (conveyor, 3 seeds per arm, balanced accuracy at cells 8 / 32 / 64 / 128; trained up to 64)
- noise-trained (0.3): 100 / 100 / 100 / 100 at test noise 0 and 0.1, 3 of 3; at test noise 0.3: 100 / 100 / 99.9-100 / 99.8-100.
- noise-free: 100 everywhere at test noise 0 and 0.1, 3 of 3; at test noise 0.3: seed 1 88 / 65 / 54 / 50, seeds 2-3 99.9-100.
- P25 held (and cell 128, twice the trained length, is perfect: range by adding cells). P26 failed: noise-free rules were robust at 0.1 too;
  only 1 of 3 broke, and only under heavy noise (0.3). A shared tanh rule snaps signals back by itself (saturation regenerates); training
  with noise made it reliable (3 of 3 at 0.3).
### Outcome 3b (free linear memory, 32 units, 3 seeds; recall = balanced % with a fresh linear read-out at lags 4 / 20 / 40 / 60)
- orthogonal start: NARROW 100 / 100 / 58-59 / 52-56, median |eigenvalue| 0.75-0.78, 1 slow mode (> 0.95);
  WIDE 97-99 / 94-97 / 90-91 / 78-84, median 0.98-0.99, 32 of 32 slow modes. Periods spread in both (inherited from the start).
- rotation-free start: NARROW 100 / 61-67 / 55-58 / 51-55, 9-11 rotating pairs, 0-1 slow modes, periods 2-7 steps plus fast-fading long ones;
  WIDE 85-89 / 82-84 / 78-79 / 74-77, 11 rotating pairs, 12 slow modes, periods 9-85 steps spread across the lag range (3 of 3).
- P27: held for decay (wide -> slow modes, narrow -> fast), frequencies not creditable from the orthogonal start. P27b: rotations DO emerge
  from a rotation-free start (11 pairs, 3 of 3) — but under NARROW as well (9-11), so "fewer under narrow" failed; the difference is that
  WIDE makes them long-lived and spreads their periods over the whole lag range (9-85 steps), NARROW keeps them short (2-7) or fading.
- Reading: a free memory asked to recall over a wide range of delays builds a bank of slowly fading waves with spread periods (a
  Fourier/Laplace mix, like the lattice hands, found by itself). Asked for short delays only, it builds fast-fading short waves and
  forgets by lag 20-40.

## School 4: Doppler and moiré ears (owner, 11:04: "could the moiré principle be used here? overlapping copies with slight shifts") — written before running
Song = 3 partials (mate: 1, 2, 3 x f0; decoy: 1, 2.4, 3.3 x its own note 7% above f0), random loudness 0.3-1, ear noise added.
Doppler multiplies every partial by exp(d): a rigid slide along log-pitch. Two tasks per sample: is it the mate or the decoy, and (mate)
what is d (closing speed). 3 seeds each, gradient training.
A. Sensor design, 12 broad channels in total (scarce sensors), readout = small MLP, trained and tested on d in +-0.25:
   uniform 12 broad; uniform 12 sharp (narrow, gaps between them); MOIRE = two grids of 6 broad channels with spacings in ratio 1.1
   (a vernier), interleaved over the same range. Noise 0.02 and 0.1.
   - P28: moiré d-error <= 0.8 x sharp-uniform's and within 1.2 x broad-uniform's at noise 0.02; at noise 0.1 moiré loses more than
     broad-uniform (ratio to broad-uniform grows). Recognition: all >= 95% at noise 0.02.
B. Geometry: a dense log-pitch cochlea (48 channels), trained on d in +-0.08 only, tested at +-0.08 and +-0.25:
   MLP readout vs SHARED-RULE readout (the same small rule at every channel position, a soft maximum over positions for recognition,
   the position of the peak for d).
   - P29: shared rule keeps recognition >= 90% and d-error within 1.5x of its in-range error at +-0.25; the MLP falls (recognition
     <= 75% or d-error >= 3x in-range) at +-0.25.
- Interim (A done; B v1 done, before B v2): the B v1 shared readout saw only 17 channels at a time (two kernel-9 layers), less than
  the 24-channel gap between the 1st and 3rd partials, and reached only 71-72% even in range: a design error, not a test of P29.
  B v2: the second layer dilated by 4 (sees 41 channels, the whole song). P29 judged on v2.
### Outcome 4 (3 seeds)
A (12 broad sensors, d in +-0.25; recognition % / closing-speed error in log-pitch):
- noise 0.02: uniform broad 100 / 0.0057-0.0070; uniform sharp 98 / 0.0065-0.0091; moiré 100 / 0.0065-0.0073.
- noise 0.1: uniform broad 96 / 0.0196-0.0203; uniform sharp 87-88 / 0.0162-0.0169; moiré 95-96 / 0.0205-0.0213.
- P28 failed: moiré is not better than sharp (ratio 0.8-1.1 at noise 0.02) and is level with broad-uniform everywhere (within 0-28%;
  not more fragile at noise 0.1 either). As in the homing vernier test: the offset grids neither gain nor lose against the same number
  of evenly spaced broad sensors. Sharp sensors with gaps lose recognition under noise (87-88 vs 95-96).
B v2 (dense 48-channel log-pitch cochlea, trained on d in +-0.08; in range / beyond 0.10-0.25):
- MLP: 100 / 0.004-0.005 in range; beyond: recognition 15-17% (confidently wrong: below chance), error 0.13-0.15.
- shared rule: 100 / 0.005-0.007 in range; beyond: recognition 75 / 90 / 95%, error 0.075 / 0.025 / 0.141.
- P29 partly held: recognition carries to unseen shifts (2 of 3 >= 90%, the third 75%) where the MLP flips; the closing-speed readout does
  not (error 4-24x its in-range error; only seed 2 within 5x). The "where is the peak" part needs work (the reference and soft peak were
  learned only over the trained positions).
