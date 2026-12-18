# Which light carries the change?

Open [the local studio](../../docs/argiope/play.causal-dream.html) from a checkout.
Keep A on, hold B off and advance to tick three. Switch rooms before
revealing the answer. Release B to see why watching A alone is misleading.

![Predictions with the relay blocked](proof.png)

## Offline replay

Run from the repository root with Python and Node. Use a fresh output directory.
The final two commands rebuild and test the studio against the committed evidence
and require the project's site and browser test dependencies.

```sh
python -m pandora.causal_dream fresh-dream
python -m pandora.dream_arrivals fresh-dream
python -m pandora.check_causal_dream fresh-dream
python -m pandora.dream_pairs fresh-dream
python -m unittest pandora.test_causal_dream
python -m pandora ship build
python -m pandora.check_dream_plate
```

## What went through the brain?

Mendel supplies a validated developmental plan. Two Voice tissues in
[the investigator](../../volumes/causal_dream.mjs) sense pulses and carry
plastic contacts between four addresses on each side. Salience and fatigue
choose the next tap within a supplied budget. A second arrival plane learns
the change left over after fast propagation. The bench provides synchronized
backgrounds, resets, timing windows and the intervention interface. A fresh
process forecasts from learned contacts and queries with the hive disconnected.
The grader traces effects backwards through the hidden world.

DaVinci and Escher use an existing wing design and pen. The display assigns
activation to wing opening and color. The arrows summarize hypothetical pulse
forecasts with other inputs held low. The investigator learned the influence
and timing displayed here. The artist conventions were supplied.

## Read the evidence

Addresses run from 0 to 3. Parent -1 means external power. Lags count ticks.
A null clamp leaves a port free. A null forecast means uncertainty and costs
the whole trajectory. Each seed (11, 29, 47) uses the same worlds.

* [Uniform timing](scores.json) covers all 64 rooted trees, two backgrounds
  and 12 ordered opposite clamps. Four taps gave 1,536 exact trajectories.
  Shuffling tap identities gave 512. Fixed coverage tied active choice.
* [Delayed timing](lag-scores.json) assigns one delay pattern per tree.
  First-tick learning gave 1,108 exact. Two rounds with both planes gave
  1,536 and all 768 overlapping pulse trials per seed. See the lag files
  for contacts, forecasts and overlap trials. Audit files include controls.
* [Interaction test](pairs.json) uses three drivers and one receiver. Single
  taps cannot separate OR from parity. A supplied shared threshold contact
  and one paired probe raised untried pairs from 24/48 to 48/48 across seeds
  while triples fell from 24/24 to 12/24. Sharing assumes interchangeable
  drivers. The contradictory triple remains an open problem.

These are noiseless synthetic tests. The three seeds repeat the worlds.
See the [prediction and limitations](../../log/2026-12-18/1912-causal-dream.md).
