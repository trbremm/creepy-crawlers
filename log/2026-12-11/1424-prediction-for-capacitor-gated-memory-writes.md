## 2026-12-11 14:24 — Prediction for capacitor gated memory writes

Put the tentacle capacitor's 0.75 carry and 0.25 input gain ahead of
the four-slice shelf bit used for the gated hold tier. At normalized
cue amplitudes the signed difference of the two charges is equivalent
to one signed accumulator. Trigger a six-tick, ±0.8 write on a new
crossing of ±0.45. Compare with the same threshold and write pulse
driven directly by the cue, and with direct passthrough to the bit's
native write port. All three ports first receive the same explicit A.

Use the 32 paired amplitudes from the earlier board (.65 to .95,
balanced signs), shared across 1× and 2× density. Add two more cloud
placements per density. Cue B arrives after A has settled. Test
isolated one- and two-tick pulses, two widely separated short
pulses, alternating B/A, a four-tick boundary case, sustained six-
and ten-tick cues, a six-tick cue with a dropout, and repeated
two-on/two-off B. Check the prior A, any transient flip, the final
value after 20 and 320 idle ticks, gate triggers and latency.

Predict the capacitor keeps A for all isolated short pulses and
commits B for all six- and ten-tick sustained cues. The four-tick,
dropout and rapid repeat trials measure the threshold's boundary.
The raw fixed-pulse control should accept a single full-size flicker.
The native bit may already suppress some short writes.
Follow-up after the first screen: add an otherwise identical capacitor
with its charge cleared on the second consecutive zero-input tick.
Predict it suppresses rapid two-on/two-off cues while preserving the
six- and ten-tick writes and the single-dropout results. This variant
assumes a port with an explicit zero between cues.
