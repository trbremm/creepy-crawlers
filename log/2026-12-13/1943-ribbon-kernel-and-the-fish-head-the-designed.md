## 2026-12-13 19:43 — Ribbon kernel and the fish head: the designed fish compiles with no gaps

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L110 Design rules hold per body plan: fish rules rebuilt the fish sheet (8/8) but found 0/6 bug lines (5/6 after 3 general rules); part picking carried over, but chose a flipped-sign turn part. **Do:*
  lesson L61 A design trick can hide a range adapter: the fish's shared cord passed and two relay cords failed (v = 1.0 fell to .70) only because the share's gain kept signals in the relay's schooled range. **
  reflex L03 (you changed volumes/boards/strip/bearing_s2.d1.replay.json) Shelf parts fail far below their schooled input range: the adders ran cold (inputs 5-25x too small), so their floor error dominated. **Do:** read the schooled range off the datashe
  reflex L04 (you changed volumes/strip.py) A field part's error floor belongs to its placement draw, not only its checkpoint: the same adder floors on most draws at ½x-1x and few at 2x-3x. **Do:** test several draws and den
  reflex L53 (you changed added line matches ~missing|overdue|deadline) Silence is evidence only over a window the sense covered: one hidden onset sample turns "missed" into "unknown"; a deadline learned from 32 gaps false-alarmed 11/246 (256 gaps: 0).
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Follows the prediction in [1918](1918-compiler-path-map-and-the-ribbon-kernel.md). Lookup: L03 checked (the eye ring feeds the bearing part the same `ring_eyes` brightness, 0..1, it was schooled on); L08 checked (the steer reads the bearing arrow one tick late, as the Seer joins them); L61 noted (the head adds no range adapter).

**What was built.**
- `volumes/ribbon.py`: exports a `bug/vol.Ribbon` part (runtime `library/vision.py:Seer`) as a strip export with no field slices. `python -m volumes.strip export steer_s2` dispatches there. Two assemblies, as the Seer wires them: `steer_s*` = 2 slices fed the same arrow, output slice 1 channel 0 (dip); `bearing_s*` = ring of 12 plus its mirror ring (fed x[-s]), the arrow m = (2/N) sum o_j (cos, sin) folded into the read-out (arrow out, 12 dip inputs).
- Strip runtime, two additions that leave every other export unchanged: a cell point with a write (`fin >= 0`) adds u.x to its drive on the same tick; a readout constant `rc`. Python (`portable.py`), native (`native/field_board.cpp`, `native_board.py`).
- Ops `max` (dip, dip) and `threshold` (d, over, high, low): hand rules, Python and native.
- `lower.py`: a head template (locate = ring part, turn = part one tick later, level want = threshold on the ring's peak, params on the plan entry). If any head line has a gap the whole head stays outside as before and every head line is named.
- Plan `twowant2.plan.json` and `twowant2_two_cords.plan.json`: the threshold entry got `params` {over 1/20, high 1, low 2/5} (the hand fish's constants, water/twowant.py). IR thread told.

**Numbers.**
- Part replays vs `bug/vol.Ribbon` in float64 (4 probe cases x 32 ticks): steer_s2 max error 4.4e-16, bearing_s2 (mirror ring) 2.7e-16. Prediction (< 1e-12) met.
- Fish lowering: **0 gaps** (was 3). Ladder round trip: 8 lowered, 0 differences. Plan score: 11 ops, all hand rules; 5 distinct checkpoints.
- Whole designed fish vs the hand fish (water/twowant.py TwoWantFish, shared_wave, brain 2) with the Seer in: 3 food paths (blob wandering round the head, gone for ticks 151-229) x 400 ticks, worst bend difference **2.1e-15** in float64. Two things had to match first: the Seer rounds its eye input to float32 and keeps its ring phases in float32 (first run 1e-7 until both were matched). Against the float32 live fish the board differs by < 9e-7 (precision only).
- Native build of the whole fish: verified, max error 9.7e-16.
- Clashes on the full board: every runnable clash passes (clock, wave, carry_steer, carry_vigour, bend, keep_apart). Head clashes stay **not runnable**: the sheet's eye situations are prose ("one food blob 3 directions right"), and its `bearing` port is a dip while the part carries an arrow (m_x = food ahead, m_y = side; a blob at direction 3 gives m = (0, +.19), at 9 gives (0, -.19), so the sheet's sign is m_y). Mutants: 71 (67 + 4 head mutants: steer delay 0/2, threshold literal negated/doubled); the head ones survive until the head clashes run.

**Odd / honest.** The ribbon parts keep summed links and no density results (door warnings); the board stays held. The fish's head is still 11 hand ops' worth of plan (the threshold and 10 pairwise maxes count as one plan op).

**Next.** IR thread: numeric eye situations for locate/vigour and `bearing` as an arrow port, so the head is pinned by clashes. Then a toy page that runs this compiled fish beside the Python one. Then lowering by `does` for the pillbug/libbug.
