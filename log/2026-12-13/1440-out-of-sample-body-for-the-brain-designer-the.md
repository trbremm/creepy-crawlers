## 2026-12-13 14:40 — Out-of-sample body for the brain designer: the library bug, results

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L27 A whole creature can starve on any jittered cloud, even at 1x, while each part passes alone. **Do:** test the creature on jittered clouds at ½x-3x, not only the exact 1x sample. ([reference bug])
  reflex L53 (you changed added line matches ~missing|overdue|deadline) Silence is evidence only over a window the sense covered: one hidden onset sample turns "missed" into "unknown"; a deadline learned from 32 gaps false-alarmed 11/246 (256 gaps: 0).
  reflex L110 (you changed autobrain/bodies/libbug.body.json) Lessons run as design rules: from the fish's senses, actions and needs, a rule-only designer rebuilt the hand sheet (8/8 lines) and two-cords plan (5 clashes pass). The door alone 
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Results for [1436](1436-out-of-sample-body-for-the-brain-designer-the.md).

**Run.**
- Stage 1: `python autobrain/design.py autobrain/bodies/libbug.body.json --rules fish`
- Stage 2: `python autobrain/design.py autobrain/bodies/libbug.body.json`
- Outputs: `autobrain/out/libbug.*`. No lowering exists for this body, so there are no clashes.

**Stage 1 (the rules as merged in PR 321).** The designer stops: the fish's mix rule (G5) runs on every body and asks for the fish's wave gain. Even with that guarded, no rule would fire. G1 needs a ring of directions, the bug has two eyes; G3 needs undulation, the bug walks. **0 of 6** hand lines, against a predicted 0-1. The sheet rules were fish-shaped.

**Stage 2 (three generic sheet rules added, nothing else changed).**
- G1b: a mirror pair of senses → turn_toward.
- G3: walking also gets a clock and a wave, one slice per segment.
- G5b: one step line per leg from (wave, steer at its segment, own leg state), right legs through a half turn (L06).

| Hand line | Recovered | Hand part | Designer's part (door ranking) |
| --- | --- | --- | --- |
| turn (eyes → s) | yes | seek_v3_s3 | seek_v3_s1 (seed) |
| clock | yes | ring 7 × wave_invert_s2 (summed links) | ring 7 × wave_invert_field_s1 |
| wave | yes | wave_invert_s3 (an invert part used as the wave) | wave_body_field_H1q_s1 (a body-wave part) |
| carry steer | yes | frelay_L1H3_s3 × 6 (field, chosen for ½x in refbug) | relay_avg_s3 × 6 (ready; field relay is experimental) |
| step per leg | yes | half turn + leg_s2/leg_s3 | half turn + leg_s3 |
| twist per leg | **no** | angle_field_s3 turns the swing | none: no rule asks for a stride gain |

**5 of 6** lines, with no extra lines. The plan needs no range adapter (steer ≤ 1 = relay max) and no chooser.

**The ladder's vocabulary lacks two things:**
- a port code for a mirror pair of senses (`pair`);
- a function for a leg's step (`step`).
`ladder check`: 2 errors as merged, 1 with `step` added in-process only (still `pair`). Those are asks to the IR thread.

**Against the predictions.**
- S1 held (0).
- S2: 5/6, not 6/6. I did not add a twist rule, because nothing in the body asks for a multiplied stride. The twist came from the arena's evolutionary search (stage DT), so it is structure found by search, not by rule.
- S3 held: parts differ on 4 lines. The door prefers ready field parts over the hand bug's summed clock and over the field relay the density thread picked for ½x. The door's "ready" flag lags the density evidence.

**What it shows.**
- The plan-layer rules (door, port match, range, share, choose, mirror) carried to a new body unchanged.
- The sheet-layer rules (which wants a body needs) did not. Each locomotion and sense shape needed its own rule, written after seeing the body: in-sample again.
- An autonomous designer needs either a rule per body plan (fish, walker, ...) or a search that proposes structure (as the arena found the twist), checked by clashes.

**Not measured.** The live bug with the designed brain: torch is now installable here, but I set this aside for the owner's new ask (a small language model for the part-description translation).
