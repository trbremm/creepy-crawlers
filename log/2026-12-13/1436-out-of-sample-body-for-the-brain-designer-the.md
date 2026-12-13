## 2026-12-13 14:36 — Out-of-sample body for the brain designer: the library bug, prediction


Thread "Design brains automatically from senses and actions" (claude:e7zbqv), after PR 321 (fish, in-sample: 8/8 lines). The coordinator relayed the go-ahead under the owner's autonomy rule.

**Question.** Are the designer's rules general, or fish-shaped? The library bug (`library/export_libbug.py` bug A, `library/compose.py`) is a body the rules never saw. It walks on 12 legs instead of undulating, has two eyes instead of an eye ring, has leg proprioception, and turns by a twist on each leg's swing.

**Hand reference, written before any run:** `autobrain/bodies/libbug.hand.json`, 6 lines:
- turn_toward (eyes → s, seek_v3_s3)
- oscillate (ring 7 × wave_invert_s2)
- travel_wave (wave_invert_s3)
- relay (frelay_L1H3_s3 × 6)
- step per leg ((y, s_k, own) → legs, right legs through a half turn; leg_s2/s3)
- twist per leg (s_k → angle_field_s3 arrow turns the swing)

**Card:** `autobrain/bodies/libbug.body.json`. Two new codes: `pair` for the eyes and `ring` of 12 for the leg state. It gives 2 numbers (beat 16, steer max 1).

**Protocol.**
1. Stage 1: run the designer exactly as merged in PR 321.
2. Stage 2: add only generic sheet rules for what stage 1 missed. Then compare line by line with the hand reference, and the plan's parts with the hand parts.
Lowering and clashes are impossible here: the compiler has only the fish template. That gap is itself measured.

**Predictions.**
- S1: unchanged, the designer recovers 0-1 of 6 lines. G1 needs a direction ring, G3 needs undulation, and nothing covers legs. Its plan-layer rules (door, range, share, product, choose) should still apply once a sheet exists. Would change my mind: it recovers 3 or more.
- S2: with a pair-eye rule, a walking rule (rhythm plus a step line per leg, mirrored by a half turn, L06) and a turn-by-twist rule (L98: a twist multiplies), it recovers 6/6 lines. Two of these need functions the ladder's vocabulary lacks (`step`, `steer_gain`), so ladder check fails until the IR thread adds them.
- S3: parts by door rank differ from the hand on at least 3 lines. The door prefers ready field parts (wave_invert_field for clock and wave, relay_avg_s3 over the experimental frelay). The legs have no part that passes the door: leg_s3 is ready but has summed links, so it is a door warning or a gap.
- Lessons used: L06, L98, L50, L97, L03, L05, L110.
