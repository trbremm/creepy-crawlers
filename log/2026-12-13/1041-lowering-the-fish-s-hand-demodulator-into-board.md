## 2026-12-13 10:41 — Lowering the fish's hand demodulator into board ops

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L42 A hand scaffold hidden in the body's Python (the fish's demodulator: product, 16-tick mean, divide) can be lowered to declared exact board ops (`times`, `over`, delays) and replays it < 1e-12; tan
  reflex L14 (you changed added line matches ~product|mult_|correlat) tanh cells cannot make a product (flat multiplier 0/3, override as product 0/1, two-layer delay+compare medulla 0/6). **Do:** use a twist or a sum form; treat any compare-by-produc
  reflex L38 (you changed .github/workflows/volumes.yml) Exports are not bit-reproducible across machines or torch builds (float32 moves ~1e-6), which broke the 1e-10 fly replay. **Do:** pin exports to the checkpoint's SHA and never rege
  reflex L41 (you changed .github/workflows/volumes.yml) `main` moves fast and refuses a PR that is behind it. **Do:** merge `main` in (or `update-branch`), wait for the five checks, merge at once. ([merge gate])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


**Context.** This is the first lowering step of the description ladder, agreed with the IR thread at 10:39. The person asked for layers between a natural-language brain and its volumes, and for them to use the LLM hive's lessons. The IR thread owns the wants-sheet and capability-plan formats (PLAN_ir.md, volumes/ladder.py). This thread owns lowering from layer 3 (plan) to layer 4 (wiring). A plan line may name a scaffold, so the compiler has to emit scaffolds as declared nodes rather than leave them as Python in the body.

**Lookup.** L14 (tanh cells cannot make a product): the product stays a declared hand op, `times`, not a school. L38 and L41 fire on the workflow edit. No shelf part supplies a moving mean or a normaliser.

**Change.**
- `volumes/mixed_board.py` and `volumes/mixed_native.py`: new exact ops `times` (a·b) and `over` (a / max(b, k), with k > 0 a literal). Both are documented as hand rules.
- `volumes/lower.py` (new): `delay`, `moving_mean` (n delayed copies summed with `plus`, then scaled by 1/n), `clamp` (shift, clip, shift), and `demodulator`, which is water/twowant.py's per-joint decoder: mean(cord·ref) / (G·max(mean(ref²), 1e-3)), clamped.
- `volumes/test_lower.py`: one joint's steer and vigour demodulator, built from these helpers.
  - It is compared with water/twowant.py's own `Delay` and `Mean` classes over 200 ticks with both wants switching: max |diff| < 1e-12.
  - It decodes the wants: steer reaches -.4 and vigour 1.1, both within .1.
  - The native build replays its cases to < 1e-10.
- CI runs test_lower.

**What is still missing for the whole fish board.** The carrier copy at each joint comes from the wave chain (wave_body_avg_s2, a strip part at density m), and the clock ring is wave_invert. Both are already compilable: wave chains via assemblies, the clock as held/libbug_clock does. The seer (bearing + steer) is still to do. Lowering all 12 joints is mechanical once the IR thread's fixture names the lines. A 16-tick mean costs 16 delayed reads per demodulator, 4 means per joint, so 768 reads for 12 joints: cheap, but it belongs on the plan's cost line.
