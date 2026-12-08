# Lab log (Claude in VS Code)

Current day only. Earlier days are in `log/` (one file per day the entries were added; `python log/rotate.py` moves finished days):

- [2026-11-30](log/2026-11-30.md): 1 entry (2026-11-30)
- [2026-12-01](log/2026-12-01.md): 28 entries (2026-12-01)
- [2026-12-02](log/2026-12-02.md): 37 entries (2026-12-02)
- [2026-12-03](log/2026-12-03.md): 26 entries (2026-12-03)
- [2026-12-04](log/2026-12-04.md): 45 entries (2026-12-01 ×4, 2026-12-02 ×7, 2026-12-03 ×7, 2026-12-04 ×27)
- [2026-12-05](log/2026-12-05.md): 101 entries (2026-12-04 ×36, 2026-12-05 ×65)
- [2026-12-06](log/2026-12-06.md): 87 entries (2026-12-06)
- [2026-12-07](log/2026-12-07.md): 90 entries (2026-12-06 ×9, 2026-12-07 ×81)

## 2026-12-08 05:20 — Stages 4–5, track and gap arms done (owner's PC); all pushed

Run on the owner's PC in the `cc-compose` worktree, 6 jobs at a time, 1 thread each: stage 4 (9 `std` schools), stage 5 (12 compositions, `std` and `own`, with `merge_delay` fields), `run_compose_track.sh` and `run_compose_gap.sh` (TS=16,24; gap also ZV=2.4 GAP=0.95). All 84 jobs finished by 04:09. Every line: `ca/results/compose_summary_1208.txt`; logs in `ca/results/logs/`. One run per seed, 3 seeds per arm. (Side note: on 12-07 the stage-2 runner was briefly doubled; duplicate copies were killed, the oldest kept; results are deterministic per seed.)

**Schools** (% wrong at 16 settles; seeds 1 / 2 / 3):
- std: Life 0.002 / 0.000 / 0.000; fromcount 0.003 / 0.012 / 0.018; count 1.64 / 0.81 / 0.98. Late test of the std Life parts: 22.8% at k = 2, 4, 8, i.e. **they latch completely**.
- track: Life 0.44 / 0.09 / 0.20, late 0.42–0.49 / 0.03–0.07 / 0.10–0.26; fromcount ≤ 0.04, late ≤ 0.05; count 0.49 / **18.2 / 16.7** (2 of 3 failed).
- gap: **all failed**: Life 13.6 / 21.9 / 8.9; fromcount 8.8 / 3.3 / 21.8; count 20.8 / 26.6 / 26.6.

**Compositions, T1 Life → Life** (% wrong at 24 settles, seeds 1 / 2 / 3):

| arm | hand-off | join | join + delay | delay + port only | glue |
|---|---|---|---|---|---|
| shared | 0.01 / 0.03 / 0.003 | 33.8 / 65.0 / 20.8 | – | – | 8.9 / 20.5 / 20.0 |
| own | 0.01 / 0.02 / 0.14 | 33.7 / 27.0 / 22.7 | 23.7 / 22.5 / 21.9 | **0.04 / 0.22** / 17.2 | 20.5 / 20.5 / 10.3 |
| std | 0.006 / 0.0 / 0.0 | 20.5 / 20.5 / 20.5 | 22.8 / 19.1 / 21.5 | 1.46 / 0.94 / 0.72 | 20.6 / 20.5 / **0.0** |
| track | 1.34 / 0.47 / 1.20 | 23.0 / 54.2 / 63.2 | 34.4 / 36.9 / 66.1 | **1.60 / 0.55 / 1.39** | **1.30 / 0.48** / 23.5 |
| gap | 20.6 / 20.4 / 20.2 (parents failed) | 40.9 / 26.6 / 20.5 | 29.1 / 22.9 / 25.6 | 30.6 / 24.5 / 23.0 | 20.5 / 23.9 / 26.7 |

**T2 count → fromcount:** hand-off own 27.1 / 1.21 / 0.74, std 4.24 / 2.55 / 2.65, track 1.51 / 22.3 / 29.0 (weak counters in seeds 2, 3). Join 21.6–77.8 in every arm and seed. Delay + port only: own 34.4 / **1.27 / 1.04**, std 23.9 / 29.0 / 12.5, track **1.45** / 24.1 / 21.5. Glue: own 2.3 / 22.3 / 0.32, std 2.6 / 9.5 / 0.98, track 0.70 / 20.8 / 3.8. Gap: everything ≈ 22.3 or 77.7 (parents failed). Membrane never better than all-dead in any arm (13.4 at best).

**Predictions:**
- S1 (std join ≥ 3 points better than shared in ≥ 2 of 3 per task): T1 2 of 3, but only by falling to "all dead" (20.5); **T2 0 of 3 (worse: 67.8 / 31.6 / 77.8 vs 24.0 / 22.4 / 20.6). Failed.** S2 (std join not at hand-off): held, 6 of 6.
- K1 (track schools learn and follow late input): **held**, Life and fromcount 6 of 6 (≤ 0.44% and late ≤ 0.49%). Count failed in 2 of 3.
- K2 (T1 track join within 1 point of hand-off): **failed, 0 of 3** (23–63%). K3 (T2): failed, 0 of 3.
- G1 (gap schools learn): **failed, 0 of 6**. G2: untestable (parents failed).
- G3 (track: join far from hand-off, delay + port only within 1 point): **held for T1, 3 of 3** (1.60 vs 1.34, 0.55 vs 0.47, 1.39 vs 1.20); T2 only seed 1 has a working counter, and there it holds (1.45 vs 1.51).

**Reading.** Tracking removes latching (the late test drops from 22.8% to < 0.5%), but the plain join still fails in every arm: cross-talk alone is enough to break it. Cutting cross-talk (B hears only A's ports) plus the delay gives a join close to hand-off in all arms with working parents (8 of 9 T1 runs ≤ 1.6%). Tracking also makes glue work (T1 1.3 / 0.48 vs shared 8.9 / 20.5). The geometric insulation tried (sockets 2.4 apart, free points ≥ 0.95 from both planes) stops the parts from learning at all, probably because most free points end up beyond reach of the input board. A softer version (gap 0.5–0.7) or insulation by links (port-only wiring at the seam, as in the diagnostic) is the obvious next test.

## 2026-12-08 05:40 — Track parts with only the port between them join without a delay; asymmetric insulation (`gap2`); predictions

- Check (cloud, no training, track parts of last night; `merged_fn(only_port=True)`, **no delay**; % wrong at 24 settles, seeds 1 / 2 / 3): T1 Life → Life **2.25 / 0.79 / 2.06** (hand-off 1.34 / 0.47 / 1.20); T2 count → fromcount 1.34 / 24.3 / 24.2 (seeds 2 and 3 have the failed counters, 18.2 and 16.7). So once a part follows its input, the delay is no longer needed: **tracking + insulation is enough**, and what is left to solve is insulation that the volume's own geometry provides.
- Why `gap` failed (0 of 9 schools learned): free points ≥ 0.95 from the board are too far to read it. But insulation only needs A's points and B's points to be more than the reach apart: clearance below the output socket + clearance above the input socket > 1.8. It need not be even.
- **New arm `gap2` (`ca/run_compose_gap2.sh`, code: `GAPB`, `GAPT` in `ca/compose.py`):** track training; sockets 2.4 apart; free points ≥ 0.5 above the input socket (close enough to read it) and ≥ 1.35 below the output socket (the port still within reach, at the curve's last band). Joined parts' free points ≥ 1.85 apart (checked on a smoke build: 2.05).
- **Predictions:** G2-1. Life and fromcount schools learn (≤ 0.5% at 16 / 24) in ≥ 4 of 6 (the port is heard only at the far band: real risk). G2-2. Where both parents learn, the T1 zero-glue join (no delay, no mask) is within 1.5 points of hand-off in ≥ 2 of 3.

## 2026-12-08 06:15 — Gait wave along a chain of segment volumes (`ribbon/gait.py`): design, pilots, predictions

- Owner: Life "lacks the strongest suit of our method"; chose (card) "Gait wave along a segment chain". (My first suggestion, adders joined end to end, was already done on main: LOG 2026-12-07 14:52 / 15:08.)
- **New `ribbon/gait.py`.** Parts exactly as `board.py` (open chain of slices, one slice repeated, 16 points, positions learned, distance bands + axis term). One slice = one body segment; one settle step = one tick. A clock drives the head (slice 0, input channel 0 = sin(2πt/P + phase), P = 12–24 ticks random); every slice gets channel 1 = +1. Jobs: `body` (output = the previous segment's wave, LAG ticks later) and `invert` (the same, sign flipped: alternate sides). Nothing ever rests, so a part must follow its input all the time (the condition found on 12-07). **Port**: two copies of a frozen slice of a reference body part trained bare (seed 0), fed channel 1 only; it passes the wave on like a body segment; two slices thick, so parts on either side are ≥ 2 apart (reach 1.6) and touch only through it (the insulation found on 12-07); **labelled** (port slices must show the designed wave, as board.py LABEL=1). Score: a segment is followed when its RMSE against the design, after the wave can have reached it (+6 ticks), is < 0.25; board score = share of segments followed, and whether the tail is.
- **Pilots (reference part only, 1 seed each, in /tmp, not kept):** trained on 6 segments, LAG 2, sine: 6 / 24 / 96 segments followed 1.00 / 0.42 / 0.10 (1,500 steps); LAG 1: 1.00 / 1.00 / 0.28. 4,000 steps: **sine, LAG 1, trained on 12 segments: 1.00 / 1.00 / 1.00 (tail RMSE 0.23 at 96)**; sine LAG 2, 12 segments: 1.00 / 1.00 / 0.60; square wave LAG 2 / LAG 1, 6 segments: 1.00 / 0.83 / 0.22 and 1.00 / 0.54 / 0.14 (a square wave is not restored, contrary to my guess). The error grows slowly along the chain; training on a longer chain slows it a lot. A part takes about 3 minutes (4,000 steps).
- **Chosen:** sine, LAG 1, 12 segments, 4,000 steps (`TAG=_l1n12`). **Run (cloud):** reference, then `JOB=body|invert PORTS=1|0 SEED=1..3` (12 parts; ported parts have one port at a random inner place per batch), then `python gait.py boards`: 20 random boards per condition of 6-segment pieces drawn from the pool (≥ 2 different parts), 24 and 96 segments, joined through ports or directly.
- **Predictions:** W1. All 12 parts learn (all 12 training segments followed) and ≥ 10 of 12 follow at 24 segments alone. W2. Boards of ported parts through ports: all segments followed in ≥ 15 of 20 at 24 segments, and the tail followed in ≥ 10 of 20 at 96. W3. Ported parts joined directly (no port) and bare parts through ports: clearly worse (≤ half the W2 counts). W4. Mixed body / invert boards are no harder than boards of one job (the parts agree on the signal, not on the job).

## 2026-12-08 07:20 — Gait wave: parts carry it, pairs of different parts join once trained against the reference, long mixed bodies still fade (round 1–3, 30 parts)

All runs in the cloud, sine, LAG 1, 4,000 steps, 1 run per seed. "Followed" = share of segments within RMSE 0.25 of the designed wave. Files: `ribbon/results/gait_*.json`, logs `ribbon/results/logs/gait_*`, weights `ribbon/runs/gait_*`.

- **Round 1 (`TAG=_l1n12`, trained on 12 segments, ported parts with 1 port).** Reference: followed 1.00 / 1.00 / 1.00 at 6 / 24 / 96 segments. Parts: 10 of 12 follow alone at 24 (invert seed 1 fails, ported and bare). With a port every 6 segments, 96 segments: body ported 0.31 / 0.48 / 1.00, invert ported 0.02 / 0.23 / 1.00. Random boards (20 per condition, 6-segment pieces, failed parts left out): ported through ports, 24 segments: all followed in 3, median share 0.58; 96: 0 (median 0.12). Bare parts: 0 everywhere. Boards from the two strongest parts only (body s3 + invert s3, 8 boards): 24 segments 8 / 8 through ports (7 / 8 directly); 96: 3 / 8 (median 0.96).
- **Round 2 (`TAG=_l1n24`, 24 segments, 1–3 ports per batch, `MAXPORTS=3`).** Reference: 1.00 / 1.00 / 1.00 (tail RMSE 0.14 at 96). Parts alone at 96: body bare 0.98 / 0.88 / 0.88, ported 1.00 / 0.72 / 0.74; invert bare and ported s2, s3 1.00; **invert s1 fails again** (0.08–0.13: a seed trap). Ported parts with a port every 6 at 96: body 0.76 / 0.99 / 1.00, invert 1.00 / 1.00. **But random boards: 0 of 20 at 24 and at 96** (median 0.38 / 0.06; the round-2 boards file was later overwritten by mistake, the summary is in `results/logs/gait_boards_l1n24.log`). Pair table (A then B, 6 + 6 segments, one port between): only body s2 ↔ s3 join (1.00); every other pair 0.50: the first part is right, the second never picks the wave up. **Each part writes the port in its own code** (the port's read-out is labelled, its other 15 dimensions are not), as main's carry ports before labelling (LOG 12-07 14:52).
- **Round 3 (`PORTS=2`, "sandwich"):** each part is trained between stretches of the frozen reference (2–4 reference slices before it in half the batches, always 2–4 after), so it must read the reference's code at its input and write it at its output. Parts: 6 of 6 learn (invert s1 escapes its trap here); alone at 96: 0.95–1.00. **Pair table: 16 of 16 pairs join (1.00), body with invert, across seeds.** Random boards (20): 24 segments (4 pieces, 3 ports) through ports: all followed in 4, tail in 5, median share 0.94 (directly: 0, median 0.35); 96 segments (16 pieces, 15 ports): 0, median 0.25.
- **Predictions (06:15):** W1 held in part (10 of 12 in round 1). W2 **failed** in rounds 1–2; round 3 reaches 4 / 20 at 24 (needed 15). W3 held (direct and bare clearly worse). W4: held for pairs in round 3 (body / invert mix freely).
- **Reading.**
  - The rule from Life holds here too: parts that follow their input, insulated by a port, join. A port fixes the code only if every part is trained against the same thing on both sides; a frozen reference on either side (sandwich) does that, a frozen slice between copies of the same part does not.
  - What breaks long bodies now is fading: each join adds a little error to an analog wave and nothing restores it, so after 10–15 joins it is gone (the same "no level restoration" that main found in its trees, LOG 12-07 19:08). A part alone carries the wave 96 segments; 15 joins do not.
- **Next options:** (a) train sandwich parts with several joins per chain (reference stretches inside, not only at the ends), so the joins themselves are practised; (b) a restoring port: a reference trained to pull the wave back to full amplitude (e.g. a limit-cycle segment, as the bug thread's ring clock); (c) shorter pieces count: report boards by number of joins rather than length.
