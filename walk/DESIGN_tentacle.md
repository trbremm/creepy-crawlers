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
- **Simulation check.** Each least-strength pose was then commanded in the full simulation, which includes damping and the joint limits. The controller was simple: the static activations plus joint feedback, with the reference moving from hanging to the pose over 2 s. Result: the tip's distance from the target after 5 s, at today's strength 1.5 and at double strength 3.0.

## Results
| Design (range 1.2, spring 0.3) | Held at any strength | Held at today's 1.5 | With 1.5× margin | Simulation within 10 cm, strength 1.5 | Simulation, strength 3.0 |
|---|---|---|---|---|---|
| Muscles, set point 0.6 (**today**) | 71% | **16%** | 7% | 12% | 34% |
| Muscles, set point 1.2 | 100% | 75% | 17% | 33% | 71% |
| Muscles, set point 1.8 | 100% | 98% | 40% | – | – |
| Muscles, set point 2.4 | 100% | 99% | 52% | 53% | **82%** |
| Muscles, set point 2.4, no spring | 100% | 100% | 94% | 52% | 66% |
| Motors (**today**) | 100% | 100% | 99% | 58% | 30% |

Simulation, % within 10 cm by distance from the base (0.3–0.55 / 0.55–0.95 / 0.95–1.3 / 1.3–1.55 m):
- muscles 0.6 at strength 1.5: 0 / 0 / 0 / 42
- muscles 2.4 at strength 3.0: 21 / 85 / 100 / 100

**Joint range.** With ±0.6 rad, no pose reaches the targets nearer than about 0.55 m, at any strength (74% of targets reachable). With ±0.9 rad, every target is reachable. The least-strength poses keep the base joints at about 0.5 rad and coil the outer half: joints 5–8 use the whole range they are given. So **±1.2 is enough, and ±0.9 is the minimum.**

**Today's muscles are the flaw.** With the set point at 0.6:
- 29% of the targets cannot be held at any strength.
- At today's strength only 16% can be held, and none nearer than 0.95 m.

The reason: holding a near target needs joints bent past 0.6 rad, and past the set point a muscle can no longer pull. This is why every muscle brain failed on near targets, and why muscles at 1.2 still failed with a hand controller.

**What the muscles should be able to do:**
- Keep pulling across the whole joint range: a set point of about twice the joint limit (2.4 for ±1.2).
- About double today's strength, to leave room for moving and damping, not just holding.

With both, the simple feedback controller gets within 10 cm on 82% of targets in simulation, against 12% today.

**Motors.** Today's motors are strong enough to hold every target with margin. The weak simulation numbers for motors come from my simple test controller, not the body: pure torque motors have no stiffness of their own, so this controller overshoots. The earlier hand controller reached 80–93% within 10 cm with motors.

**Bending spring.** Removing it saves strength on paper. But in simulation the spring helps stability, and the 2.4 design is better with it (82% vs 66% at strength 3.0). Keep it.

## What this does not settle (honest limits)
- **Targets under 0.55 m.** They can be held statically by the proposed design, but my joint feedback controller rarely gets there (21% at best). Getting there means coiling along a path that does not pass through heavy poses. That is a control problem, not a strength limit: the motor hand controller managed 80% at 0.4 m.
- **Statics only, mostly.** Speed, and how quickly a joint can reverse, were not designed for.
- **One body length and 8 segments.** The design was not checked at 16 or 24 segments.

## Proposed body for the next runs
- Joint range ±1.2 (unchanged).
- Muscles with set point 2.4.
- Muscle strength 3.0 hold.
- Bending spring 0.3 and damping unchanged.

Before training on it: rerun the hand-controller check on this body, then the three-arm comparison.
