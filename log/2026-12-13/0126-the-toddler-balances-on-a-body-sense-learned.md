## 2026-12-13 01:26 — The toddler balances on a body sense learned from its own soles; velocity and growth still need help


Follows LOG 2026-12-12 22:50 (prediction ("a body sense learned from sole pressure replaces the ideal COM input")). Code: `biped/growth_sense.py` (BodySense, practice, eval, grow). `biped/growth_support.py` now reads COM relative to each foot through `ideal_rel` or a `sense`.

## Failures on the way (each one teaches something)

1. **Fast practice teaches the wrong thing.** Swaying every 8 T, the pressure centre is COM − (h/g)·ẍ. That term is in phase with the sway and about 60% of it, so it does not average out. A map fitted to it predicts no better than its mean (teacher − truth .064 L). Slow practice (sway 30–50 T, wiggles 5× slower) brings it to .005 L.
2. **Learning only on two feet does not carry to one foot.** The map was accurate on two feet (.002–.004 L). During a lift its error was .11 L, and the support with it got 0/16 at every size (`sense_eval_s1.json`, `sense_eval_lifts_s*.json` with the first settings). The lifted leg's knee and hip move far outside the wiggles the toddler practised. Fix: slow practice of the task itself, a parent's hand on the scaffold (shift 15 T, lift 10, hold 10, lower 10, shift back 15; lift size .5–2.2). The sole of the standing foot is then the teacher (one-foot pressure = weight, when slow). Lift error fell to .007 L.
3. **Forgetting between sides.** With an RLS forgetting time of 200 T, only the side practised last stayed good (8/8 on one side, 0/8 on the other). No forgetting during practice: 8/8 both sides.
4. **Sensed velocity fails in the loop, every way I tried.** Velocity from the map times joint rates, or the washout derivative of the sensed position (τ .01–.2 T), gives 0/8 (`/tmp` traces, numbers here). With ideal positions plus sensed velocity: 0/4. With sensed positions plus ideal velocity: 4/4. Low-passing the ideal velocity (τ up to .2 T) still gives 4/4, so lag is not the problem. Trace: within .25 T both feet roll .3–.5 rad. The map turns joint angles into weight position, the support turns that position's rate into ankle and hip roll, the light toddler foot rolls instead of the body moving, and the map reads the roll as the weight moving: an algebraic loop with no inertia in it. A trunk-frame schema (COM vector per foot from joint angles, turned by the felt tilt; `SchemaSense`) did not fix it either (0/8 at τ .05 and .1). **COM velocity stays a named scaffold** (`VEL='ideal'`). The likely replacement is a vestibular velocity (trunk motion felt in the head, not through the joints), Part 3.

## Result (3 seeds, sensed COM position + ideal velocity, toddler gains s1–s3, 8 test seeds × 2 sides, kick ×3)

Practice: 1200 T at g = 0 on two feet and lifts, RLS without forgetting (`sense_toddler_lifts2_s{1,2,3}.json`). Eval: `sense_eval_lifts2_s{1,2,3}.json`; "retuned" = 240 T more practice at that size, learning opened by surprise (mismatch > 30%).

| g | ideal | frozen toddler map (s1/s2/s3) | retuned 240 T | lift error, frozen (L) |
|---|---|---|---|---|
| 0 (toddler) | 16/16 ×3 | **16 / 16 / 16** | 16 / 16 / 8 | .007 / .013 / .008 |
| .5 | 16/16 ×3 | 0 / 1 / 7 | 6 / 16 / 16 | .029 / .042 / .024 |
| 1 (adult) | 16/16 ×3 | 0 / 0 / 0 | 12 / 0 / 10 | .053 / .066 / .046 |

**Against the prediction.** Right: the frozen map matches the ideal input on the toddler (48/48). Wrong: I predicted body units would carry the map through growth with a small loss. The map does not carry at all: 0/16 on the adult for every seed. The gains carried, but the body sense does not, because proportions change (head 18% → 8% of mass, legs longer). This is the first place in the line where live tuning is *needed*: the gains grow by design, the sense must be re-learned. 240 T of retuning brings half-grown back (6/16/16) but not the adult (12/0/10). On the toddler, the surprise gate opened when it should not have (s2, s3: lift transients look like surprise) and made it worse (s3 8/16).

**Next (running).** Grow in four steps (g = .25, .5, .75, 1), carrying the map forward with 240 T of practice at each size and plasticity reopened at each step: `python biped/growth_sense.py grow --seed <s> --retune_T 240 ...` → `sense_grow_s<s>.json`. Then: a surprise measure that ignores lift transients, and the vestibular velocity.

## Growing in steps (`sense_grow_s{1,2,3}.json`)

Toddler map, then g = .25 → .5 → .75 → 1. At each size: plasticity reopened (P = .1 I), 240 T of slow practice (two feet + lifts, scaffold holding), then the test with the frozen map (16 episodes, same test seeds).

| g | s1 | s2 | s3 |
|---|---|---|---|
| .25 | 16 | 16 | 16 |
| .5 | 14 | 16 | 16 |
| .75 | 8 | 16 | 16 |
| 1 | 10 | 16 | 16 |

Lift error .005–.026 L. s2 fell during practice at three of the steps (practice stops at the fall, so it got less of it) and still passed everything. Against the one-jump retune (adult 12 / 0 / 10), growing in steps gives the adult 10 / 16 / 16: 42/48 vs 22/48. Growing up in small steps, re-learning at each size, works better than one big change. This is the toddler principle again, now applied to a sense instead of a gain. s1 is the weak seed: its toddler practice ended with the highest practice error of the three runs that night (.011 L).

**Status.** Sensed COM position (learned, plain linear map, 32 inputs × 4 outputs, legible weights) replaces the ideal COM position, with staged practice through growth. Remaining scaffolds in the support: COM velocity, pelvis tilt (also a sense input), sole loads, the support law itself (hand sums or shelf adders, LOG 2026-12-12 22:36). Density: does not apply (plain tensor, not a volume).
