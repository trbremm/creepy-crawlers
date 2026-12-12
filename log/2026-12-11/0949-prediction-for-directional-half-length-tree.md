## 2026-12-11 09:49 — Prediction for directional half-length tree sockets

Replace each isotropic half-length socket with an oriented pair of
points. The forward point lies 0.12 further along the branch. A receiver
uses only distances between these points and itself to recover the
angle to the socket axis. The forward point carries no address or
phase label. Use the same cone rule at every fork and keep the frozen
gate, receiver gains and retuned distance radius of 0.8 from the
half-reach check.

Compare phase-free radial, phase-masked radial and phase-free directional
sockets at 8, 32 and 128 leaves, across models 1–3, new placements
4611–4613 and ½×, 1×, 2× and 3× emitter densities. The primary cone has
a 25° half-angle, with 15° and 40° as narrower and wider checks. Predict
exact primary-cone routing, including live address changes, and failures
in the phase-free radial control.

Ran `python ribbon/tree/router_direction.py ribbon/tree/results/router_mixed_reach_20261211.json ribbon/tree/results/router_direction_20261211.json --replay docs/volume/router_direction_replay.js`.
The 25° and 40° phase-free cones and the masked radial control passed
all 108 model/placement/density/size combinations apiece. Each passed
4,608 fresh routes and 18,432 changes at 128 leaves. The phase-free
radial control had no exact trial at 32 or 128 leaves. The 15° cone
passed 7/36 combinations at 128 leaves and got 3,891/4,608 fresh routes
right there. No weights were retrained. The marker is paired with its
socket by construction, and the model has an explicit local angle rule.
This tests directional geometry with that rule, before any learned
angle response or unpaired point-cloud implementation.

[Raw results](../../ribbon/tree/results/router_direction_20261211.json) ·
[Replay](../../docs/volume/router.html)
