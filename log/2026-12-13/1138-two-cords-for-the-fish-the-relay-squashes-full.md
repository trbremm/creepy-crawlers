## 2026-12-13 11:38 — Two cords for the fish: the relay squashes full vigour

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L02 (you changed added line matches ~gains?_) A board's gains are tuned around one part's quirks. **Do:** re-school the gains with the new part in the loop before judging a swap (field adders in the biped: ½x fixed, 1x worse u
  reflex L03 (you changed volumes/boards/strip/relay_cord12_s2.d1.replay.json) Shelf parts fail far below their schooled input range: the adders ran cold (inputs 5-25x too small), so their floor error dominated. **Do:** read the schooled range off the datashe
  reflex L08 (you changed volumes/assemblies/relay_cord12_s2.json) One shelf part per board join adds a tick of lag; a chain at 1 tick per join was too slow for a steering loop. **Do:** count the loop's lag budget and run fast chains in sub-ticks.
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


**Lookup and reuse.** L03 (parts fail outside their schooled range, there below it) fired on the new export and predicted this one from the other side: relay_avg_s2 is fed 2x above its range. L08 (one tick per join) is why both cords are a chain of 12 slices, one per joint, read through taps. Reused: the v2 sheet and clash runner, the strip kernel's chain assemblies (new `relay_cord12_s2`, exported at d1, pinned).

**Prediction.** The owner's experimental condition (12-13 09:58: one cord is a condition, not a requirement) has two arms on the same sheet. Prediction: both arms pass the carry clashes; two cords costs one more 12-slice cord and saves the 7 modulate/demodulate ops.

**What was run.** `volumes/lower.py` lowers plans whose carry wants each name a chained part (`params.chain_slices`): one relay chain per want, joint k reads each cord's own copy, optional `gain` ops (`where` in|out, `params.k`). `python -m volumes.clash volumes/ladder/twowant2.sheet.json <board>` on both arms. Tests: test_lower FishTwoCords (3), tests moved off the v1 sheet and plan (parity with the hand fish now runs on the v2 board: passes).

**Numbers (fixed boards, one placement draw at 1x: a wiring check).**
- Two cords as the plan was written: carry_vigour FAILS case 0. v = 1.0 arrives as .97 at joint 0 and .70 at joint 11 (tick 40). Steer passes (.40-.44, -.41..-.37, cross .00-.03). Scan at tick 40, joint 0 -> 11: v .4 -> .41..44; .6 -> .61..54; .8 -> .80..64; 1.2 -> 1.13..73.
- Cause: the relay family was schooled on |x| up to ~.48 (`ranges table`). The shared cord never meets this, because its G = 1/2 modulation keeps the cord inside the range: the pass contains a range adapter nobody named.
- Two cords with halving in and doubling out: every runnable clash passes (steer .42-.51 / -.41..-.38 / cross .00-.05; vigour .96-1.03 / .42-.51 / cross .00-.05).
- So the honest score is 8 hand ops for two cords (4 + 4 gains) vs 7 for the shared cord, not 4 vs 7; asked the IR thread to add the gains to the plan.

**Compared with the prediction.** Wrong in an informative way: sharing a channel was doing a second job (range fitting). The comparison between arms is only fair at equal signal range.

**Next.** IR adds the gain entries to twowant2_two_cords.plan.json; then the two arms can be compared on cost and on the clashes at other densities and placement draws (the relay cord vs the wave-relay cord).
