## 2026-12-13 14:27 — Designing a brain from senses and actions: results

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L17 Judge an ES fine-tune in the world the part will live in: the fin passed its course judge and lost in the pond. **Do:** score ES on the live world with the real senses and lags. ([field fin])
  lesson L55 Paraphrase agreement is not correctness: longer definitions raised agreement 15→19/24 as correct agreement fell 15→12; editing only MAX broke 4/4 sums. **Do:** score interpretation apart from exec
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Results for the prediction in [1416](1416-designing-a-brain-from-senses-and-actions.md). Write-up: [autobrain/README.md](../../autobrain/README.md); page `docs/autobrain/`.

**Run.**
- `python autobrain/design.py autobrain/bodies/fish.body.json --clash` (21 s; writes `autobrain/out/fish.*`).
- `python autobrain/design.py autobrain/bodies/fish.body.json --no-port-match` (ablation).
- `python autobrain/mutants.py` (about 20 min, both sheets on the hand two-cords board).
- No training. Everything is deterministic exact replay at density 1×.

**Code.**
- `autobrain/design.py`: body card → wants sheet (rules G1-G5, clash templates) → capability plan (rules P1-P9), with a trace.
- `autobrain/mutants.py`: counts kills, excluding wants that fail on the correct board.
- `autobrain/bodies/fish.body.json`: the card.
- Nothing in `volumes/` was changed.

**Numbers.**

| Check | Result |
| --- | --- |
| Generated sheet | 8 want lines, `ladder check` 0 errors. Same as the hand sheet in function, senses and acts: **8/8**. Ports 9/9 (role, code, size, range) |
| Plan, "lowerable today", for the hand sheet | 0 errors. Hand two-cords plan: 5/8 lines identical; the 3 others are seed picks (clock wave_invert_s2 vs s3, bearing_s1 vs s2, steer_s1 vs s2). Shared-cord plan: 3/8 |
| Share decision | two cords (steer deadline one beat = window, at the edge; 12 readers; decoder = hand ops). The shared cord is kept as an alternative, plus one open question |
| Range adapters | gain 1/2 in, 2 out on both cords: the hand plan's numbers, from relay family max \|x\| 1.0 vs port range 1.5 |
| Lowered with `volumes.lower.lower_twowant`, hand sheet's clashes | **5 pass, 0 fail, 3 not runnable**, identical to the hand two-cords plan. The clock on wave_invert_s2 passes |
| Generated sheet's clashes on the hand two-cords board | 4 pass, **1 fail**: carry_steer band [.30, .50] (±25% of 0.4); measured [.4185, .5064]. The hand band is [.30, .55] |
| Mutants (22 on the two-cords board, 1 refused) | hand sheet kills 17/21; generated 13/21. All 4 differences are carry_steer mutants, uncountable because that line fails the correct board. The same 4 survive both: clock field delay 1→2, wave input delay 1→0 and 1→2, joint6 v/y swap |
| Lag rule | predicted 12 ticks from steer to the tail; measured first arrival at the tail at tick 12 (deadline 15) |
| Ablation without port match | turn_toward → `seek_v3_s1` (reads "(left eye, right eye)", output "s > 0 = turn left"): wrong input and wrong sign. The door alone cannot see either |
| "Best on the shelf" plan | wave_invert_field_s1 clock, wave_body_field_H1q_s1 wave, relay_avg_s3 cords. 4 compiler work orders (no chain or ring exports), so it cannot be lowered today |

**Against the predictions.**
- P1 held: 8/8, with no extra hand rule. Vigour comes from the card's "arousal" field, so it is given, not derived.
- P2 held: two cords, with the hand plan's adapters.
- P3 held: 5 pass, same as the hand plans.
- P4 held: different seeds for 3 lines (clashes unchanged). The door-best parts differ more and cannot be lowered.
- Not predicted: the port-match failure (seek chosen) and the template band failing the hand board.

**Odd or suspicious.**
- The fish is in-sample. The lessons and the hand sheet come from the same body and the same day.
- The names (s, v, c, y, carry_*) follow the hand sheet's convention because the lowering template and the clash runner read them. Naming is not design, but it makes the 8/8 comparison easier than a blind one.
- The port-match rule parses free text: a stand-in.
- Head lines are still not runnable on any board.

**Treasurer and manager.**
- Effort: about 1.3 h wall time, one agent, no training compute; the mutant run was 20 min of background CPU.
- Return: a usable prototype, a ruled-out rival (the rules can execute), and two missing pieces with numbers (typed ports, tolerances).
- Decision: stop here and report. Next comes an out-of-sample body: the library bug, which has hand boards and two needs that pull apart.
