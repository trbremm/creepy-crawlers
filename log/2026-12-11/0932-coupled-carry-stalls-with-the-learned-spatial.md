## 2026-12-11 09:32 — Coupled carry stalls with the learned spatial hook

Ran `node walk/tentacle_toy/multi/grip_probe.mjs --carry`. Repeated the 24 matched far-mouth contacts across eight angles and three sites. The new controller reads the world-space prey-to-mouth error and drives both hinge axes with a Jacobian transpose and velocity damping. It drives only joints upstream of both first contact and the learned hook boundary. The original controller supplies the remaining commands and both variants use the live hook and sucker logic.

Both arms of the comparison had 24 timeouts, 0 slips, 0 deliveries, and 302 consecutive contact ticks in every trial (about 6 s). The ball had to be within 0.25 m to count as delivered.

| Carry controller | Median starting distance | Median closest distance | Median distance at 1 s | Median distance at 6 s |
|---|---:|---:|---:|---:|
| Existing split-axis | 0.748 m | 0.604 m | 0.621 m | 0.654 m |
| Coupled 3-D | 0.748 m | 0.712 m | 0.731 m | 0.721 m |

The coupled controller came closer in 1/24 paired cases. Prediction missed. Both arms reduced median distance early, then stayed far outside delivery range. The farther mouth is about 1.69 m from the base, versus 1.60 m total arm length, with a 0.25 m delivery radius. A mid-arm grasp may need to move toward the tip or be repositioned to deliver. The earlier projected hook did deliver five cases at this mouth. We did not constrain the grasp to a fixed point, establish its feasible workspace, or test a gain sweep. The result is for this proximal carry law and fixture, not a general test of 3-D control.

[Raw traces](../../walk/results/tentacle_carry_20261211T083122685Z.json)
