# Tentacle design phase: what the joints and muscles must be able to do (2026-12-05)

The owner asked for this before any more brain training: "correct the mechanical designs first ... run a design phase with inverse kinematics". No learning is involved. Code: `walk/tentdesign.py`. Figure: `results/tentdesign.png`. Numbers: `results/tentdesign*.json`.

## Method
- **Targets.** 153 points spread over the area the tentacle should reach: 0.3–1.55 m from the base, up to ±1.4 rad from straight down, and at least 15 cm below the ceiling. The body has 8 segments and is 1.6 m long.
- **Inverse kinematics with least strength.** For each target and each design, I searched for the pose that puts the tip on the target using the least actuator strength. The torques come from MuJoCo's exact masses, plus the bending spring.
  - Strength is measured in "hold" units: the torque that holds everything below a joint out horizontally. Today's strength (GEARK) is 1.5.
  - The muscle model is the one in `tentacle.py`. A muscle's pull fades to zero as its joint approaches the set point (MUSCTH), so near the set point it cannot pull any further.
  - I used 8 starting poses per target and SLSQP, a standard solver for problems with constraints.
- **Designs swept:**
  - joint range ±0.6 / 0.9 / 1.2 / 1.5 / 2.0 rad
  - motors, or muscles with set point 0.6 / 1.2 / 1.8 / 2.4
  - bending spring 0.3 or 0
- **Simulation check.** Each least-strength pose was commanded in the full simulation, which includes damping and the joint limits, starting from hanging.
  - The controller is a standard one: compensate gravity and the spring at the current pose, plus joint feedback towards a reference that moves from hanging to the pose over 2 s.
  - For motors the derivative gain is 0.1 (0.5 is unstable with pure torque motors).
  - Result: tip distance after 5 s, at today's strength 1.5 and double strength 3.0.
- **Speed.** The same controller, but the reference jumps to the pose in 0.2 s. I measured the time until the tip stays within 10 cm, and the peak joint speed.

**Correction (second pass, same day).** My first simulation check compensated the target pose's gravity, not the current pose's. It made every design look bad on near targets, and I wrongly concluded that near targets need a special coiling path. With proper gravity compensation, the straight path works. The table below is the corrected one; the first version's numbers are in `results/tentdesign_hold_gear*_ffonly.json`.

## Results
| Design (range 1.2, spring 0.3) | Held at any strength | Held at today's 1.5 | With 1.5× margin | Simulation within 10 cm, strength 1.5 | Simulation, strength 3.0 |
|---|---|---|---|---|---|
| Muscles, set point 0.6 (**today**) | 71% | **16%** | 7% | **12%** | 34% |
| Muscles, set point 1.2 | 100% | 75% | 17% | 35% | 90% |
| Muscles, set point 1.8, no spring | 100% | 100% | 75% | 78% | 100% |
| Muscles, set point 2.4 | 100% | 99% | 52% | 86% | **100%** |
| Muscles, set point 2.4, no spring | 100% | 100% | 94% | 97% | 100% |
| Motors (**today**) | 100% | 100% | 99% | 99% | 99% |

Within 10 cm by distance from the base (0.3–0.55 / 0.55–0.95 / 0.95–1.3 / 1.3–1.55 m):
- today's muscles at strength 1.5: 0 / 0 / 0 / 42%
- proposed muscles at strength 3.0: 100 / 100 / 100 / 100%

**Joint range.** With ±0.6 rad, no pose reaches targets nearer than about 0.55 m, at any strength (74% of targets reachable). With ±0.9 rad, every target is reachable. The least-strength poses keep the base joints at about 0.5 rad and coil the outer half, so joints 5–8 use whatever range they are given. **±1.2 is enough; ±0.9 is the minimum.**

**Today's muscles are the flaw.**
- With the set point at 0.6, 29% of targets cannot be held at any strength.
- At today's strength only 16% can be held, and none nearer than 0.95 m.
- A muscle cannot pull a joint past its set point, but near targets need joints bent past 0.6 rad. This is why every muscle brain failed on near targets.

**What the muscles should be able to do:**
- Keep pulling across the whole joint range: a set point of 1.5–2 times the joint limit (1.8–2.4 for ±1.2).
- Have about double today's strength, which gives margin for moving.
- With both, a standard controller puts the tip within 10 cm of every target. At today's strength it manages 86–97%.

**Motors.** Today's motors already reach 99% of targets. So with motors, the earlier failures on near targets were the brains, not the body.

**Bending spring.** Removing it saves strength (94% held with margin vs 52%) and is slightly better in simulation at today's strength. At double strength it makes no difference. Either is fine.

**Speed.** With the reference jumping to the target, measured at strength 3.0:

| Design | Median time until the tip stays within 10 cm (by distance bin) | Peak joint speed used |
|---|---|---|
| Proposed muscles | 1.4 / 1.4 / 1.9 / 2.1 s | 1.5–2 rad/s |
| Motors | 1.3 / 1.6 / 3.0 / 3.5 s (far poses sway: no damping of their own) | about 4 rad/s |
| Today's muscles | only reach far targets, 1.7–2.2 s | — |

The reach task gives 2 s per target. That is just enough for this controller on the proposed muscles, and too short for far targets with motors. These times depend on my controller gains, so read them as "what a sensible controller gets", not as the body's limit.

## What this does not settle
- **Statics and one controller only.** A brain may do better or worse than this controller.
- **One body length and 8 segments.** The design was not checked at 16 or 24 segments.
- **No contact or grabbing loads.** Holding food adds weight at the tip. Double strength leaves room for about the arm's own weight again, but this was not measured.

## Proposed body for the next runs
- Joint range ±1.2 (unchanged).
- Muscles with set point 2.4.
- Muscle strength 3.0 hold.
- Bending spring 0.3 (or 0) and damping unchanged.
- Give the reach task 3 s per target, not 2, or expect far targets to be cut short.

With this body, a standard controller reaches every target in the area. A brain that fails on it is failing as a brain.
