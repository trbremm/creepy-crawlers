## 2026-12-11 14:55 — Prediction for integrating tentacle touch and joint load

Put a capsule on a transverse hinge in MuJoCo and bring a scripted
sphere against it from either side. Read normal contact force in the
hinge's local direction, plus independent position-servo effort with
its sign reversed (the load the servo is resisting). Average each
over one 20 ms reflex tick. Use three contact strengths and three
placements, both signs. Include quiet, glancing, intermittent and
sustained contacts. Record contacts and replay the sensor traces
through the existing frozen reflex. Reflex commands are observed
without driving the fixture during the comparison.

Compare touch alone, joint effort alone and an equal average of the
two in common force units. At the same stimulus scaling and deadband,
compare raw, the existing .75-retention capacitor and a reset after two
zero-input ticks. An informative response is a requested command
in the direction away from an intermittent or sustained obstacle.
A command in a quiet or glancing fixture is a false reflex. Measure
first-command latency from the first recorded contact, missed
contacts and wrong-direction commands.

Predict the plain capacitor will suppress glancing responses but
may delay weak obstacle responses. The reset will have a harder time
with intermittency. Fusion earns its place only if it improves on
the touch-only and load-only controls at the same or better false
rate and latency.
Follow-up after the initial matched replay: add a joint disturbance
with the sphere kept clear, and replay the intermittent contacts
with the touch channel missing on the first and third contact
windows. Use the same frozen response rules. Predict effort will
recover information during touch dropout and may also respond to
the joint disturbance on its own. This tests where an equal average
benefits from a second channel and where it imports a false cue.
Second follow-up: let touch confirm the side of contact. Average
touch and servo effort when they agree and touch reaches the
existing stimulus deadband. During a flagged touch outage, use
same-direction effort only if touch confirmed it in the preceding
six ticks. Predict it rejects every isolated joint disturbance and
recovers some of the plain capacitor's touch-dropout latency.
