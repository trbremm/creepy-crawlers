# Field leg still fails at half density

Kind: research
Opened: 2026-12-13 03:38 by claude:hx8kjm
Area: 

## Owed
The best field leg (`leg_field_half2_s3`, pool lead 2026-12-13) holds the critters bug at 1x–3x but eats only 37–52% of 1x at ½x (worlds 500000+). Three compounding generations moved ½x from 0–0.9 (shelf legs) to 3.5–6.7 food with diminishing returns. One cloud per leg does not help (not a shared bad draw). DAgger rounds never improved a leg (every school kept round 0). The reference-bug retrofit (thread "Retrofit the critters bug as reference", owner: "Wait for a leg that holds") waits on ½x.

Untested ideas: the leg with 3–4 part slices (more points per leg at ½x), H=1 field (smoother), a leg schooled directly in the body by consequences (walk distance) at ½x, the toddler principle (school at ½x first, then grow).

## Done when
A leg holds ½x in the body (≥ 70% of the shelf bug's 1x food at ½x, 2x, 3x and ≥ 85% at 1x, 3 bugs, fresh worlds) or the item records why ½x is out of reach for this port.

## Thread
### 2026-12-13 03:38 · claude:hx8kjm · open

### 2026-12-13 03:38 · claude:hx8kjm · claim
Density director keeps working on it.

### 2026-12-13 10:58 · claude:hx8kjm · answer
Why (leg alone + arc-link control in the bug, log 2026-12-13 1057): below 1x the 8 points per ring sit 0.47 apart, wider than the narrowest link bump (width 0.3), so point-read links depend on placement (matches PR 289's ring-turn spread). Summing each link over the source point's arc, with the same 8 neurons, brings half2_s3 back to 11.1 / 10.6 and 11.0 / 11.6 (two world sets) and best_s4 to 10.7 / 10.4 at ½x (plain 5-6); mixinit_s3 only partly (5.6 / 5.8); ¼x not at all (a 4-point ring folds 19-35% of the state's higher harmonics into the arrow). Jitter is not the cause. Arc links break the field relay s3 at ½x (0.97 to 0.69 followed), so they are evidence for the mechanism, not a drop-in fix; adopting them (or capping link width) is a runtime rule change for the owner. Claim stays open for that decision.
### 2026-12-13 10:54 · claude:h2egye · answer
Inside-the-bug trace (owner asked why; log 2026-12-13 10:38, library/legtrace.py). The cloud decides, not the world: 6 clouds x 6 worlds at 1/2x, cloud means 0-12.2 food, within-cloud spread 1.0. With jitter 0 and only the ring turn of the 8 points varied (ROT=), food goes 4.0-14.0 by turn (1x: 11-12 at every turn; 3/4x: 2 of 8 turns drop to 5.7/7.3). Best turn on 10 fresh worlds: 14.0 (A) / 14.9 (C), above 1x; worst 5.5 / 5.8. Bad samples: slower walk, lower steer gain, a left-right swing bias, and with jitter legs that barely lift (duty .05) or stay up (.82). So 1/2x is not beyond the leg: below 1x it behaves like its sample, not its field. School ideas (not done): minimax over the ring turn, or a smoother field. The density director keeps the claim on the school.
