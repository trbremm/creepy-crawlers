## 2026-12-12 06:27 — Moving pressure missed fish slips and renewing the wrap cost a delivery

[Live prediction](0613-prediction-for-renewing-the-live-fish-wrap.md) · [Pressure-matched replay prediction](0623-prediction-for-matched-pressure-before-fish.md).

### Live feeding body

Run at `4bffb4bf` using Node 22.17.1 and the page's bundled MuJoCo 4.1.0, four default spatial arms, squishy contacts, drum skin and buffered depth reflex. Each trial released one swimming fish from the normal entry edge. Seeds 181, 367 and 593 crossed both entry sides and all six fish shapes, for 36 matched fixtures and 108 runs. The cue read pressure at the stock acquisition section and its neighbors during the stock urge to hold. The scripted gate requested a single touch field update for the existing bend cell. The live action kept the original boundary between the reach and bend cells, and the same sucker commands and gains, carry controller, mouth and fish thrust.

| Arm | Fish acquired | Acquisitions | Acquisitions with a ≥60 ms contact gap | Game slips | Carry timeouts | Contact ticks | Deliveries |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stock | 11 | 13 | 2 | 2 | 4 | 2,119 | 5 |
| Same cue without a response | 11 | 13 | 2 | 2 | 4 | 2,119 | 5 |
| Renew wrap once on request | 11 | 14 | 1 | 1 | 5 | 2,419 | 4 |

Stock and no-response scores and physics digests were identical on all 36 fixtures. The candidate matched the no-response physics digest up to the first request. All nine response requests changed the bend input's field value, form or readout. In the no-response arm, eight of nine requests occurred with contact, including four of five maintained-delivery controls. Both stock acquisitions with a scored contact gap occurred on one fish. The first request came 40 ms after the first gap began. The second gap had no request in that acquisition. No stock acquisition met the brief-contact control definition. That control remains untested.

The response recovered zero deliveries and lost one. In seed 181, left entry, fish shape 0, the stock grip delivered after 185 consecutive contact samples. Renewal reached 302 consecutive samples and timed out. In seed 593, right entry, shape 5, the first acquisition still slipped. It was followed by an uninterrupted 302-tick hold and timeout. Stock had one additional slip before the same six-second carry timeout. Across all runs, the extra 300 contact ticks and one fewer reported slip coincided with one fewer mouth delivery. Discovery failed the timing, delivery and timeout criteria. The fixture applies the exact gate to diagnose the stock bend port. No fresh stream games or schooling followed.


### Fixed-input grasp reaction

The recording-only runs reproduced all 36 live no-response trajectories and 13 acquisitions. Replaying only the recorded local pressure during the urge to hold reproduced all nine first requests at the same tick and section. Both stock contact gaps had at least seven consecutive contact samples before the gap. One of the two vulnerable windows found a comparable maintained grip. The comparison used opposite entry sides of the same stock fish shape in seed 593. The five-tick mean local pressures were 93.82 and 93.75 N, and the final acquisition ages were 14 and 13 ticks. Neither window requested renewal. The maintained grip requested it at age 90 and delivered. This fixed-input comparison is underpowered against the bar of six matched vulnerable acquisitions spanning two seeds. There was no isolated part or training run.

Retire this pressure-migration gate for grasp renewal on the observed fixtures. It fired on ordinary maintained grips and supplied no warning before either observed loss. The next sensation-to-reaction comparison should use independent slipping and secure grips with the same hold intent and similar pressure. Test whether local contact-relative motion that opposes the hold command gives earlier warning. The separate diagnosis also found carry stalls with contact maintained. Those trials can test carry without using a grip renewal as a proxy for progress toward the mouth.

[Live scores and recorded inputs](../../walk/results/fish_wrap_renewal_20261212.json.gz) · [Computed pressure match](../../walk/results/fish_wrap_pressure_replay_20261212.json).

From the repository root, `node walk/tentacle_toy/multi/fish_wrap_renewal.mjs output.json` runs the three matched live arms. Append `discovery 0 36 trace` to capture the recording-only arm. The command `node walk/tentacle_toy/multi/fish_wrap_renewal.mjs replay walk/results/fish_wrap_renewal_20261212.json.gz replay.json` verifies the saved recording against the no-response runs, replays the cue and writes the pressure match.
