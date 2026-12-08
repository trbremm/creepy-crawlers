## 2026-12-08 07:22 — Tentacle port results: touch school and bend cell join through a touch-spot port; every swap works, 24 segments weak unless the port comes late


Results of the plan in LOG 2026-12-08 06:18 (`walk/tentport.py`). Cloud container, 4 cores. All parts 3 seeds; every board 300 test touches (the `comb_apply` touches, seed 77,700 + n). One standard error at 300 touches is about 2.5–3 points.

**Runs.** `THREADS=4 python tentport.py heads` (1 min); `SEED=1..3 TAG=_trk | TAG=_trk_big BH=32 BM=4 | TAG=_notrk TRACK=0 python tentport.py bend` (9 runs in parallel, about 15 min); `TAG=<arm> python tentport.py boards` (about 20–35 min per arm). Then an unplanned check, `python tentport_late.py` (new file, see below). Results: `walk/results/feel/tport_heads.json`, `tport_bend_<s><arm>.json`, `tport_boards<arm>.json`, `tport_late.json`; logs in `walk/results/feel/logs/`. Weights `walk/runs/tport_head{,_n16}_<s>.pt`, `tport_bend_<s><arm>.pt`.

**Sender heads** (port written by the frozen touch school; 500 new touches per size):

| School | Arm size | Peak within 10 cm of the touch | Side right |
|---|---|---|---|
| 8-segment, seeds 1 / 2 / 3 | 8 | 91 / 91 / 91% | 98.8 / 99.0 / **97.4%** |
| 16-segment | 12 | 91 / 91 / 91% | 99.6–99.8% |
| 16-segment | 16 | 93 / 94 / 94% | 99.8% |
| 16-segment | 24 (head never trained there) | 96 / 96 / 96% | 100% |

**Boards, tracking arm A** (H 16, M 3), held, receiver seeds 1 / 2 / 3. "Senders" = the 3 sender seeds plugged into that receiver; nothing trained together.

| Arm size | Designed port (true touch) | Port 0.4 s late | Wrong spot 0.4 s, then right | Zero port | Senders 1 / 2 / 3, per receiver | Mean of the 9 pairs |
|---|---|---|---|---|---|---|
| 8 | 57 / 57 / 60 | 52 / 52 / 56 | 33 / 44 / 43 | 0 | 51–53 (all 9) | 51% |
| 12 | 75 / 74 / 82 | 81 / 75 / 85 | 47 / 57 / 71 | 0 | 71–74 (all 9) | 73% |
| 16 | 70 / 75 / 72 | 95 / 91 / 92 | 64 / 75 / 82 | 0 | 65–71 / 64–67 / 65–70 | **67%** |
| 24 | 29 / 38 / 62 | 77 / 78 / 91 | 50 / 73 / 78 | 0 | 25–30 / 40–42 / 48–58 | 41% |

- Reference points, same touches: exact rule with the true touch 82% (16), 78% (24) (`tport_late.json`); exact rule fed the decoded sender port 56–59 / 72–73 / 76–77 / 72% on 8 / 12 / 16 / 24 (the port itself costs the rule about 5 points). Hand glue (`comb_apply_8to16`, guess, matched seeds): 71 / 66 / 81% on 16 (mean 73%), 72 / 55 / 87% on 24.
- **Arm C, no tracking** (port always on from the start in training): designed port 60 / 68 / 56, 79 / 81 / 77, 72 / 69 / 64, 39 / 31 / 45 on 8 / 12 / 16 / 24; mean of 9 pairs 54 / 72 / 63 / 33%. Moved port on 16: 78 / 80 / 88 (no worse than arm A).
- **Arm B, tracking, H 32 / M 4:** designed port on 16: 77 / 62 / 72; mean of 9 pairs 52 / 67 / 67 / 42%. Seed 2 is weak at every size.
- Launched objects: at most 4% in any condition.

**Predictions (06:18):**
- P1 (side ≥ 98% in 6/6, within 10 cm ≥ 80% in 6/6; 24 ≥ 80% in 2/3): **within 10 cm held** (91–96%, 24 segments 3 of 3); **side failed narrowly**, 5 of 6 (8-segment seed 3: 97.4%).
- P2 (arm A ≥ 80% of the rule on 8 / 12 / 16 in 2 of 3): **held, 3 of 3.**
- P3 (swap test on 16: each sender within 10 points of its receiver's designed-port score; none more than 15 below): **8 of 9 within 10, the ninth 11 below; none beyond 15.** Partly held. On 8 and 12 every pair is within 9 points.
- P4 (9-pair mean on 16 within 5 points of the hand glue, 73%): **failed**, 67% (−6).
- P5 (tracking: arm A loses ≤ 10 points late or moved; arm C loses ≥ 20 on moved in 2 of 3): **failed both ways.** Late costs arm A at most 5 points (and is a large gain on 16 and 24), but a wrong spot first costs it 11–28 points on 8 and 12. Arm C is no more hurt by a moved port than arm A. Tracking training made no measurable difference here. Likely reason: this bend cell has no memory of its own (one feedforward step plus last tick's messages), so it cannot latch; what a wrong first spot costs is the arm's pose, not the cell.
- P6 (zero port ≤ 10%): **held**, 0% everywhere.
- P7 (24 segments ≥ 55% in 2 of 3 arm A receivers, port on from the start): **failed** (mean 25–30 / 40–42 / 48–58%).
- P8 (bigger receiver +5 on 16 in 2 of 3): **failed** (+7 / −13 / 0).

**Not predicted: a late port is much better.** Checked after the fact (`walk/tentport_late.py`, 300 touches, 16 and 24 segments):
- Exact rule with the true touch, starting at 0 / 0.2 / 0.4 / 0.6 s: 82 / 87 / 89 / 87% (16); 78 / 80 / 80 / 75% (24). So part of it is the arm: curling at once, while the hand still holds the object, is worse than waiting.
- **The full ported board with the sender's port switched on at 0.4 s** (arm A, all 9 pairs): **16 segments 82–93%** (receiver 1: 91–93, 2: 82–86, 3: 85–88; mean 88%); **24 segments 58–75%** (mean 63%).
- So on 16 segments the plugged-together parts, with a late port, beat the hand glue (73%, port on at once, not tested late) and the exact rule from the start (82%), and match the late rule (89%). On 24 they keep 79% of the late rule (P7's bar, met in 3 of 3 here). These are post-hoc numbers, chosen after seeing the boards: one onset (0.4 s) was tried, no tuning.
- Why the learned cells gain more from waiting than the rule does (about +20 against +7 on 16) is not settled. A guess: the receivers were trained with half the ports coming late, so a late port looks like their training; or the arm's first ticks, with all muscles just switched on, are the part they copied worst.

**Reading.**
- The touch school and the bend cell now plug together through a standard port: one 2-number slot per segment, written and read locally, with no hand-written glue between them. Any sender seed works with any receiver seed (spread across the 3 senders ≤ 7 points per receiver on 8–16 segments). The swap test of PARTS.md's first board passes.
- With the port on at once the plugged boards are 6 points below the hand glue on 16 segments and weak on 24. The receiver must carry "the touch is up to 40 cm above me" by its own messages, which the hand glue handed it directly; the 24-segment drop says that relay does not stretch to segments it never trained on (16 cm hop in training, 6.7 cm on 24).
- Timing matters more than expected: a port that arrives 0.4 s after contact gives the best boards so far (88% mean on 16). Next step is to make that a property of the port (the sender writes only after its touch has settled), not an outside delay, and retest with fresh seeds.
- Tracking training, which fixed the Life parts' joins, was not needed by this memoryless receiver. It may matter for a receiver with a memory (GRU), which a limb that holds on after the touch ends will need.

**Next ideas.** (1) Port written when the touch has settled, judged by the sender itself (a "ready" bit or the spot growing in), 3 new seeds. (2) Train receivers on 8 + 12 + 16 + 24 or with a wider spot, to see if 24 recovers with the port on at once. (3) The bug's limb port (body → limb: gait wave, steer, own swing, own lift; limb → body: swing and lift speed; per tick, left-written and reflected for the right) as the template for a tentacle-limb port on a segment body.
