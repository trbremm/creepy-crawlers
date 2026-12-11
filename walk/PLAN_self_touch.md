# Self-touch and reflex attenuation

Can a local circuit tell how much of a touch it should expect from its own movement, then respond to the part it could not account for? Start with a single stock tentacle. The shortest useful loop runs from the muscle command through realized joint motion and skin pressure to the local reflex. The feeding result can later serve as a transfer test.

A controller can score better at feeding by passing through contacts that would otherwise provide evidence about cause and effect. Keep those contacts available in the school. Judge the local circuit on what it predicts and which reflexes it preserves, then measure the cost and benefit in the full task.

## First school

- Keep the body, muscle controller, and existing reflex frozen. Use bends that bring two nonadjacent segments together, bends with no contact, and external probes that match the pressure and location of self-touch. Include external contact that coincides with a commanded bend and predicted self-touch that fails to occur.
- Let each segment hear its own recent muscle commands, realized angle and velocity, pressure on each side, and short messages from neighboring segments. Use simulator contact provenance and matched worlds to score the result. The circuit receives the local signals through its ports.
- Start with a short local trace that predicts the side, timing, and amount of pressure from motor and motion signals before the pressure arrives. Let that prediction oppose the ordinary pressure drive through a signed socket. Keep a separate local load limit so a predictable squeeze can still stop the movement.
- Compare the unchanged reflex, attenuation from motor command alone, and attenuation using local motor, motion, and neighboring touch. Shuffle the neighbor paths or time alignment in a matched control to test whether their structure matters.

Score repeated reflexes and motor effort on self-touch, missed or delayed reflexes on external contact, and false suppression when an external touch coincides with a bend. Also check that an expected touch can expire in quiet and that a sustained self-load still trips the load limit. Keep the first school on matched, independently seeded single-arm fixtures. Introduce another moving arm once the local circuit has passed those checks.

The [earlier correlation school](../cog/PREDICTIONS.md#school-2-correlate-in-time-which-flashes-did-my-pokes-cause) provides delayed and shuffled command controls. The [reflex bench](../volumes/REFLEX_METHOD.md) supplies separate trace, actuator confirmation, and load-limit roles.

The [first offline pilot](../log/2026-12-11/0008-local-self-touch-training-predicts-pressure-but.md) found that local state predicted pressure better than motor command alone. Subtracting that prediction also suppressed most of the pressure from a matched external touch. The next comparison needs tighter physical matching and a prediction arm that uses motor and motion without incoming pressure.

## Mechanical controls

Compare shorter rigid segments with segments that can deform locally under stretch, compression, and shear. Hold the arm length, mass, controller, and skin spacing in metres fixed where possible. Measure local strain, pressure, and neighbor timing under matched bends and probes before training. The [meshless strain probe](../log/2026-12-10/2214-meshless-strain-reads-local-deformation-and.md) gives a starting point for measuring deformation. Score strain separately from contact force so we can see which new signals the body actually provides.

Use a 3-D comparison to test whether an arm can make room out of plane while retaining nearly constant segment volume. Track the determinant of local deformation, with 1 as the volume-preserving reference, alongside stretch and shear. In a planar fixture, area is a volume proxy only under fixed thickness. Compare planar and 3-D behavior before attributing changes to training.
