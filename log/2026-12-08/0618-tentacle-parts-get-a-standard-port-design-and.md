## 2026-12-08 06:18 — Tentacle parts get a standard port (touch → bend): design and predictions (before running)

**Owner:** "We need to start porting the tentacle volumes." Reading taken: give the trained tentacle parts (touch school, bend cell) a standard port, so they join as plug-in parts with no hand-written glue and no training together, as PARTS.md's first board ("touch part → standard port → bend part; parts from different seeds swapped at random"). Branch `claude/project-thread-idlgi7`.

**What the port replaces.** In `tentcomb.py` the touch school's argmax guess (one segment, one side) is turned by hand into numbers that every bend cell gets (where the touch ends relative to me in m / 0.4 m, side). That glue reads the whole arm at once.

**The port ("touch spot"), `walk/tentport.py`:** one slot per segment, 2 numbers: presence g_k = exp(−((z_k − z_touch)/0.1 m)²/2) at the segment's centre depth, and side × g_k (the sign is the side, as the phase code). Set in metres, so one convention serves 8 to 24 segments; all zeros means "no touch". Labelled by design: senders are fitted to this field, so there is one convention by construction (the open question of 12-07 14:52 does not arise here).
- **Sender:** the touch school (frozen, `ttouch2{_n16}_shared_<s>.pt`) plus a per-cell head (48 → 16 → 2), trained to write the field from its own cell's final state only. Heads for the 8-segment school on 8 segments; for the 16-segment school on 12 + 16; 24 never trained.
- **Receiver:** a fresh shared bend cell as in `tentcomb.py` (H 16, 3 messages each way), whose only touch input is its own port slot (plus its segment length). It must carry "the touch is up to 0.4 m above me" by its messages. Copies the scale-free rule by DAgger, 8 rounds, on 8 + 12 + 16 segments.
- **Tracking (the 12-07/08 composition lesson: parts that latch onto early input do not join):** in training, half the ports are on from the start, a quarter come on late (0.1–0.5 s), a quarter first show a wrong spot and then move; the teacher follows the port as it is at each tick. Port noise σ 0.05.
- **Arms (3 seeds each):** A = tracking, H 16 / M 3 (`TAG=_trk`); B = tracking, H 32 / M 4 (`TAG=_trk_big`); C = no tracking (port on from the start, `TRACK=0`, `TAG=_notrk`).
- **Boards** (`python tentport.py boards`): each receiver with the designed port from the true touch, the port coming 0.4 s late, a wrong spot (other segment, other side) for 0.4 s then the right one, a zero port, and the port written by each of the 3 sender seeds (9 pairs per arm). Same 300 test touches per size as `comb_apply` (seed 77,700 + n), 8 / 12 / 16 / 24 segments. Also the exact rule fed the decoded sender port (how good the port itself is).
- **Compute:** light (heads 1 min; each receiver about 10–15 min on one core; boards about 15 min on 4). Cloud container.

**Smoke test** (tiny settings, not kept): heads trained 50 steps already put the port's peak within 10 cm of the touch on 66–94% and the side right on 97–100%.

**Predictions:**
- **P1.** Sender heads: side right ≥ 98% and peak within 10 cm of the touch ≥ 80% on their trained sizes in 6 of 6; on 24 segments (never trained) ≥ 80% within 10 cm in 2 of 3.
- **P2.** Receiver A with the designed port reaches ≥ 80% of the exact rule's held rate (rule, true touch: 8: 68%, 12: 77%, 16: 83%, 24: 80%; `comb_rule.json`) on 8, 12 and 16 in 2 of 3 seeds. Risk: it may sit below tentcomb's bend cell (75 / 70 / 88% on 16), which was handed the distance to the touch.
- **P3 (the swap test).** For each receiver seed, the 3 sender seeds on 16 segments are each within 10 points of that receiver's designed-port score; no pair of the 9 falls more than 15 points below it.
- **P4.** Ported boards on 16 segments, mean of the 9 pairs, within 5 points of the hand glue (`comb_apply_8to16` guess: 71 / 66 / 81%, mean 73%).
- **P5 (tracking).** Arm A loses ≤ 10 points with the late or the moved port in 3 of 3 seeds; arm C loses ≥ 20 points on the moved port in 2 of 3 (it latches onto the wrong spot).
- **P6.** Zero port holds ≤ 10% in every arm.
- **P7.** On 24 segments (no part trained there) the boards keep ≥ 55% (70% of the rule) in 2 of 3 receiver seeds of arm A.
- **P8 (unsure).** Arm B beats arm A by ≥ 5 points on 16 segments with the designed port in 2 of 3.
