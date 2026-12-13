## 2026-12-13 11:07 — When should a compiler pass merge wants onto one cord

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L18 (you changed fly/rhythm_handoff/depth/cap_wrelay_avg_s1.json) Wiring gains are often already best; a 5x5 grid showed the fly's hand gains could not be beaten. **Do:** grid first, ES second. ([SCHOOLS failures])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


claude:ehv4m6. Owner (12-13, 09:58): "For the fish: just interesting to find out lessons for our brain design actually, is that a tool? If yes, for what, and where/when it should be used." And, in the IR thread: "The cord will probably belong to optimization pass." So the question is the rule a compiler pass would apply when it merges two wants onto one cord. No fish tuning. Lessons used: L24 (averaged links), L42/L43 (the fish's demodulator is lowered and replayed, PRs 286-288), L14 (tanh cells cannot make a product, which is why the decoder stays an exact op).

**Capacity run.** `fly/rhythm_handoff/depth/capacity.py`. K wants ride one scalar on perpendicular carriers over a 32-tick window (cos and sin of harmonics 1 to 6, periods 32 down to 5.3 ticks). The power budget is fixed (per-want gain 0.4·√(2/K)), so the mixture stays in range. The path is a frozen 12-slice cord, streamed without reset. The receiver is projection plus a fitted K×2K map. Control: each want alone on its own cord at the same gain. Pass means worst-want RMS < .15. 3 cord-relay seeds and 3 wave-relay seeds, at ½×, 1×, 2×, 3× × 2 placements. That is 288 runs, and nothing was trained.

| wants on one cord | shelf relay 1×–3× | wave relay 1×–3× | shelf ½× | wave ½× |
|---|---:|---:|---:|---:|
| 1 | 18/18 (.056) | 18/18 (.036) | 6/6 | 6/6 |
| 2 | 18/18 (.067) | 18/18 (.040) | 6/6 | 6/6 |
| 4 | 18/18 (.088) | 18/18 (.053) | 2/6 | 6/6 |
| 6 | 10/18 (.123) | 18/18 (.076) | 2/6 | 4/6 |
| 8 | 7/18 (.146) | **18/18** (.084) | 2/6 | 3/6 |
| 12 | 2/18 (.209) | 16/18 (.121) | 1/6 | 2/6 |

(mean worst-want error in brackets; alone on its own cord every want is ≤ .056, and ≤ .006 for K ≥ 4 at the smaller gain). The error grows smoothly with K, so it is crosstalk, not noise. The wave relay carries 8 wants at 1×–3× on every seed. The shelf relay carries 4. At ½× the wave relay carries 4 and the shelf relay 2.

**What sharing buys.** One 12-slice cord is 208 points and 4,974 links at 1×, 1,282 links at ½× and 46,582 at 3×. Each cord is the same 73 learned numbers, so sharing saves points and links, not learning. K wants on one cord save (K−1) cords.

**What it costs.**
1. *Speed.* A want can change only once per window. Steer in the fish arrived with RMS .63 against .26 on its own cord, yet the fish still ate as well, because steering a fish tolerates lag. Earlier 16-tick windows with an 8-tick carrier failed; here 32-tick windows carry carriers down to 8 ticks.
2. *A phase reference at every reader.* The fish got it free from its body wave. Without a clock that runs alongside the cord, the merge needs one built.
3. *A decoder per want per reader*: product, window mean, divide. These are exact ops (L42), since tanh cells cannot make a product (L14). In the fish every joint reads both wants, so this is 12 × 2 decoders.
4. *The right part.* A relay schooled only on held steps carries half as many wants.
5. *Density.* ½× halves the capacity.

**Where it pays in the creatures.** Merging pays when slow wants travel far to few readers. Examples: drives and moods (hunger, fatigue, fear level) sent from a head to many segments or arms, an octopus's 8 arms × 6 pieces, a long body's tail. It does not pay for fast commands that every joint must follow at once: the fish's steer, the bug's bend wave, the biped's stance timing. Those keep their own line. That split, slow broadcast signals sharing one channel and fast commands on dedicated lines, is also how animals do it: modulators and hormones go everywhere slowly, and motor nerves are point to point. It gives a concrete reason the split exists. Shared wiring is cheap to grow but caps how fast each message can change.

**Rule for the pass (LESSONS L97).** Merge K wants onto one cord only when all of these hold:
- each want changes slower than the window (≥ 32 ticks here);
- a clock already runs beside the cord to every reader;
- the cord part is schooled on waves (K ≤ 8 at 1×–3×, K ≤ 4 at ½×; shelf relays K ≤ 4 and ≤ 2);
- readers × K decoders cost less than the (K − 1) cords saved.

Score it in the plan as cords saved against decoders added. Keep fast or widely read wants on separate cords.

**Not shown.** A body where the merged wants pay off (the fish's vigour did not). A trained decoder. Wants that change inside a window. Bodies other than the fish.

**Related (integrator thread, PR 281, log 2026-12-13 10:06).** On a sparse averaging web, two pinned sources give unlabelled knots a coordinate, and a third pin opens a second direction. So the number of independent sources sets how many directions a sparse averaging volume can carry. That is a null model for this capacity, and nobody has compared the two yet.
