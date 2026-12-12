## 2026-12-12 11:19 — BOLT toy replays matched remembered approaches


Added a scrubber and overlaid paths to the [BOLT memory arena](../../docs/bolt/recall.html#context-recall), linked from the main BOLT twin. The toy compares a selected recall policy with erased writes from the same start. The rear example also offers recall before the turn, after the turn, and front-only recall. The latter overlays the erased rear path.

Generated the examples with `node sphero/check-context-recall.mjs --timing --replay`. From school seed 11, the exporter chose the first arrival pair in each sector with a difference of at least one second in the direction observed in the aggregate. Before export, it checked satisfaction, arrival time and misses against the sampled trials. The paths are rounded to five decimal places for display. Aggregate findings remain visible beside the examples.

Verified the twin link, playback, scrubber, policy changes, covered rear control, canvas and phone layout in headless Chrome.
