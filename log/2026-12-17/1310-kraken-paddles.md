# Can the arms alone move the swimmer?

> I think we need to remove the propulsion and change the simulation so that the arms can be used to swim

Prediction at dc38882b. Lookup kraken propulsion points to L231 and [the mechanical replay](0122-kraken-stroke.md). Reuse live Sea, its existing cortex and the whole-body mass centre excluding food. The old replay moved that centre 4.35 mm in eight seconds. Intervenability means separating disconnecting the funnel from giving moving arms purchase. I predict stronger resistance to sideways flow will increase net mass transport in empty water over jet removal alone. If progress disappears after relaxation or quiet arms travel just as far, suspect shape change or drift. Check identical torques in replay as well as closed-loop motion. No gait, target, phase rule or new brain.

First pass failed. Uniform 12 quadratic drag per link, original damping, 16 s live gave 5.06 mm vs 11.00 mm without added drag. After six seconds of passive relaxation 22.37 vs 15.87 mm. Only 1.52 J dissipated by added drag vs 1106 absolute actuator work. Suspect high joint damping in these land arms limits water coupling. Test reducing passive damping to .25 and .1 with motor gearing unchanged or doubled. Expect larger sweeps to increase net travel and water work. Keep controls at identical mechanical settings.

At .25 damping, net travel increased to 59 mm or 113 mm with doubled gears. At .1 with double gearing the full-power check failed. Retain the power reading instead of assuming unrestricted power. At low speed a purely quadratic drag weakens rapidly. Test a linear transverse term of 8 or 24 alongside 12 quadratic at .25 damping with stock gears, and 24 at doubled gears. Predict better low-speed coupling with less need to spend reserve. These exploratory parameters describe a toy fluid.

Linear 24 with stock gearing stalled after initial motion and lost much of the gain upon relaxation. Choose .25 damping, original gearing, 12 quadratic only as a conservative exploratory default. Preserve elastic stiffness. Before trying synthetic waves, expect changing phase along the arm to produce different body travel than driving all joints in phase. These external torque fixtures stay in the mechanical test only. Compare the same wave with extra drag disabled.

## A moving body with the funnel disconnected

The [toy](../../docs/kraken/index.html) now selects Arms only. Programmatic Sea still starts in jet mode for historical callers. Choose sea.drive='arms' before reset for the new tank. Both arm modes disconnect force, steering, the energy charge and visible plume, retaining the original sense and motor wiring. The live cortex continues to deliver all arm commands. One quarter of the original passive joint damping lets the links swing more freely, with unchanged stiffness and gearing. The added force on each 20 cm link is -12 u |u| along its sideways normal, where u is midpoint velocity along that normal. This dampens motion relative to still water and never selects a heading. Existing MuJoCo fluid forces remain. This is a planar drag approximation with no resolved wake or arm-arm collision.

[Live tests](../../kraken/results/paddle-live.json) on the original brain for 16 s with food. Whole-body net displacement was 7.01 cm with paddles, 2.88 cm with the same flexible joints without paddles, 13.02 m with the old jet. The arm swimmer reached 8.32 cm by seven seconds then drifted back. No demonstrated sustained autonomous stroke. Checkpoints reproduce 20 further updates exactly across mode changes. The original Cajal film replay still matched its saved final digest. Checked link power against finite differences of all 64 MuJoCo centres at one synthetic pose, including the optional linear term. Every added force opposed movement.

[Empty water](../../kraken/results/paddle-bench.json) from rest, no food signals, contacts or hand. Body mass excludes food. Distances are net, without counting wiggle.

| 16 s trial | Net cm | After 6 s passive, cm |
|---|---:|---:|
| Live arms | 5.86 | 9.67 |
| Live without paddles | 3.10 | 2.52 |
| Same arm requests replayed without paddles | 3.08 | 3.02 |
| No motors | 0 | 0 |
| External +.7 rad per joint | 56.72 | 41.55 |
| External -.7 rad per joint | 347.24 | 421.15 |
| External simultaneous | 78.68 | 106.32 |
| External +.7 without paddles | 14.32 | 14.38 |

Switching the external phase gradient reversed the x displacement. A simultaneous drive also moves the body, so the wave is sufficient and not necessary here. [Silent comparison](../../kraken/results/arms-only.mp4) pairs the first and sixth rows at the same scale. The fixture applies mirrored sinusoidal torques of amplitude .2 at .075 radians per 20 ms, within the arm command range. It exists only in the bench. No gait was taught. The missing capability is coordination from the animal's own tissue over repeated strokes. One brain, two settings and exploratory parameter choices leave generality open.

## Rerun

Node 22 from root. Run `node kraken/check-paddles.mjs` for the live record. Run `node kraken/paddles.mjs` for the bench. Setting PADDLE_FILM to a temporary JSON path during the latter saves frames. Pass that path to `python kraken/paddle_film.py` with Pillow, imageio-ffmpeg and Windows Segoe UI. For parameter sweeps append damping multiplier, gear multiplier and optional linear coefficient to the bench command. Files in kraken/results named paddle-D-G[-L].json use these values. paddles.json is 1 1 0. Early files predate explicit power and linear fields and checked full power. The rerun of .1 2 ended at .096 available motor power, so that comparison includes exhaustion. Scope excludes deployment and changes to the genome.
