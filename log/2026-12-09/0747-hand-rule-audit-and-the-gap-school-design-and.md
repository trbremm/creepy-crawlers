## 2026-12-09 07:47 — Hand-rule audit and the GAP school: design and predictions


Thread "Replace hand-written rules with trained skills" (owner 2026-12-09 07:42: "Let's get rid of hand written rules where possible").

### Audit: hand rules still inside the creatures (ranked by how feasible a small school is)

| # | Hand rule | Where | Bar a school must reach | Feasibility |
|---|---|---|---|---|
| 1 | **Pick the widest gap** for the next radius, and **stop** when the widest gap is under 36 deg | `spider/web.py` `pick_gap`, `widest_gap` | hand pick: 10/10 webs | **high**: a ring on the hub's touch, the plan's next step; clean teacher; the ring arrow is the port |
| 2 | **Head sway** (hand sine, 1.44 s, +-0.6 m) | `hopper/hopper.py` | grasshopper at 1x: 9.6-10.5 leaves | high, no school: drive it from the shelf clock ring (wave_invert) |
| 3 | **Commit** (pick a side at first touch, hold, let go) | `library/commit.py`, antenna board | board 10.8-12.6 food | low-medium: 11 designs failed; next idea the ring memory bit |
| 4 | **Follow-the-leader** gap: bend board 14.0 vs hand rule 17.2 | `library/bendsteer.py` | hand rule 17.2 | medium: a leaky-follower piece |
| 5 | **Sequencers** (spider: out / home / spiral; grasshopper: walk / peer / jump) | `spider/web.py`, `hopper/hopper.py` | the creatures as now | low: a "decide" school, bigger |
| 6 | Wiring scales (terrain danger eye 0.3, fly gains) | `docs/terrain/`, `fly/` | | nothing to learn (fly grid: hand gains already best) |
| 7 | Field port slice | `library/port.py` | | accepted by the owner, last |

Sensors (ray casts, touch, eye brightness) and the world are not counted: they are the body, not the brain.

### GAP school: design (`spider/gap_school.py`)
- Ring of N columns on the hub's touch (column i at body angle 2 pi i / N); a column is `[F, P]` on the standard port, one shared part,
  closed into a ring (`port.Strip(loop=True)`); touch per column as `web.beacon_eye` (a bump half a column wide per radius).
- The answer is the field-port arrow over the ring (no trained read-out). Target pattern o_i = a cos(phi_i - g): g = middle of the widest
  gap, a = 0.8 min(1, w / 120 deg), so the arrow's direction says where and its length says whether (36 deg <-> 0.24): one part replaces
  both hand rules.
- Ties (gaps within 0.9 of the widest) are all right answers (min loss): a ring has no "ahead", so it cannot learn the hand tie-break.
- Scenes: 1-14 radii, uniform / web-like / clumped (half the web-like ones miss a radius); 3 scenes x 40 ticks per sequence, state carried
  (must follow its current input); loss on the last 15 ticks of each.
- Averaged links, density per batch from 0.5, 0.75, 1, 2, 3 (jitter 0.05); ring size per batch 12, 16, 20. `library/density.DenseStrip`
  got `loop=True` for this (at m = 1 it equals `port.Strip(loop=True)` to 2e-7).
- 3,000 steps, batch 24, seeds 1-3, run in parallel in the cloud container (4 cores). Started a minute before this entry was written.

### Predictions
- Offline: median angle error under 10 deg at N 16, 1x in 2 of 3 seeds; 2x/3x within a few degrees of 1x; ½x worse (as every averaged
  part so far). The stop call right in >= 90%.
- Hard part: telling the widest of several near-equal gaps needs the whole ring; information crosses ~1 column per tick, so 40 ticks
  is enough in time, but a local rule may settle on "a wide gap" rather than "the widest". I expect errors on scenes with 2nd gap at 0.7-0.9.
- Closed loop (spider builds webs on 10 fresh frames with the GAP ring in place of `pick_gap` + stop): webs complete in 10/10 with gap
  unevenness (cv) at most 1.5x the hand pick's, for the seeds that pass offline.

### Baseline: the hand pick on fresh frames 500-509 (`PARTS=hand python spider/gap_eval.py`, `spider/results/gap_eval_hand.json`)
10/10 webs done, 16 radii every time, widest gap 23.9-26.6 deg, gap cv 0.04-0.12, 0 crossings.

### v1 (cos target) — stopped at step ~900, 3/3 seeds
Loss 0.19-0.25 (zero output would score 0.15-0.32). At step 500, N 16, 1x: median angle error 12 deg in s2, s3 (s1 164 deg), but the
ring arrows were 0.1-0.2 long against 0.8 wanted: the columns make local patterns, not one smooth cosine over the whole ring. A pattern
spanning the ring is the wrong target for a local part. Kept as `gap_v1_avg_s*` (not ready); logs `spider/results/gap_school_v1_*.log`.

### v2 (bump target: light the widest gap's middle) — stopped at step 1,000, 3/3 seeds
Loss plateau 0.021-0.033 from step 400. Step 500: median angle error 9-11 deg, within 30 deg 77%, stop call right 25-30%.
What it learned: **emptiness**, not the widest gap. Every column far from a touch saturates at 0.14 whatever the gap's width; there is no
competition between gaps (example: two gaps 137 and -10 deg, output lit both, arrow at 59 deg, onto a radius). The same failure as the first
hand-eye version of the web (LOG 2026-12-08 23:39). A local ring cannot compare distant gaps in this design.
Kept as `gap_v2_avg_s*` (not ready).

### v3: the wheel (shape for the competition)
An orb web is a wheel: every radius meets at the hub. So each column's field slice also carries, as its y, **the hub**: the mean of every
column's output one tick earlier (a join that averages the ring, the zeroth moment of the same read-out the arrow uses). Global inhibition
comes from the shape; the part only learns how to use it. Same school otherwise. Prediction: the hub lets one gap win (within 30 deg
>= 90% at 1x) in 2 of 3 seeds; ties broken by noise.
