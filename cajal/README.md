# Cajal studies connections

Ask Pandora where a signal disappears. Cajal reads the graph that [Mendel](../mendel/voice.py) grew and measures what the [isolated tissue](../volumes/voice.mjs) actually transmits. The specialist has no access to the rolling loop or saved memories.

~~~powershell
python -m pandora shelf cajal
python -m pandora cajal spark 0
python -m pandora cajal spark 2
python -m unittest cajal.test_probe
~~~

Compare the third pair of sites (163 and 161). Channel 0 is nine edges from both. Both moved by about .04133 at peak, yet their signed load stayed below 1e-12. Change to channel 2 and the load reaches −.03556. Channel 6 reverses the sign. Cutting the middle layer of edges leaves both sites still. An instrument that recorded only zero output would miss the distinction.

Each run starts from rest with one heard symbol and nine empty ticks. There is no self-signal. Each tap lists the two tissue sites, downstream bond IDs, minimum reciprocal edge counts (null if unreachable), largest absolute displacement per site, first tick above threshold (one-based or null) and signed load at the largest absolute response. The split uses the runtime's existing midplane cut throughout. Equal distances alone cannot establish cancellation. The experiment measures each difference at every tick.

[Prediction and limits](../log/2026-12-16/2130-cajal.md). For another organ, supply its reciprocal graph, source, paired readout and a matched cut in its own runtime. Directed connections need a different traversal. Send developmental changes back through Pandora and Mendel.

## Which neighbour did the Kraken learn from?

Run `python -m pandora.cajal_river` in the repository root with Node 22. Compare parsed JSON with [the record](river-results.json). The [protocol and controls](../log/2026-12-17/1234-cajal-kraken.md) describe how to regenerate paired measurements and change the probe polarity. Cajal observes frozen copies from the outside.
