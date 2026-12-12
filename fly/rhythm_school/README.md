# The fly ear and BOLT

[Play](../../docs/volume/rhythm.html) · [Flight and synthetic packets](../../log/2026-12-12/2210-fly-rhythm-reaches-synthetic-bolt-taps.md) · [Fourier](../../log/2026-12-12/2214-four-fourier-passes-and-a-fly-that-waits.md) · [Seam](../../log/2026-12-12/2217-overlap-at-a-crossed-join-damps-the-difference.md)

Run from the root with Python, PyTorch, NumPy and Node. Training overwrites the three held checkpoints and JSON exports. Skip it to replay the freeze. The toy embeds the original seed 1. Each flight run refreshes its own results. The arena uses the worker-01 pilot and retina from the December handoff. Its handwritten reader runs only in baseline row 0.

    python fly/rhythm_school/train.py
    python fly/rhythm_school/check.py
    python fly/rhythm_school/flight.py
    python fly/rhythm_school/scramble.py
    node fly/rhythm_school/transfer.cjs
    python fly/rhythm_school/fourier.py
    python fly/rhythm_school/seam.py

Repeat flight.py and scramble.py with RHYTHM_MODE set to 1 for the scalar control and seam for the geometric join. The two sets of saved records should match. Unset the variable for the original comparison. To test fresh worlds, generate a new worlds.json in a separate checkout with the [benchmark seal command](../rhythm_handoff/README.md). Original seed 812763.

## Connection

    const make = require('./docs/volume/rhythm.js');
    const tick = make(require('./fly/rhythm_school/rhythm_s1.json'));
    tick({pulse:true,dt:0});
    console.log(tick({pulse:true,dt:.320/5}));

Supply elapsed seconds on every call, including quiet ticks. One rising edge per event. Use a new reader for a new independent recording. The learned short and long evidence is strongest at arrival. Alternating drives the fly. All three are in [0,1]. Position holds the latest three signed gap responses, newest first. The fly uses real seconds. The experimental BOLT adapter divides elapsed seconds by five. That factor is fixed by design. It does not infer a player's tempo.

For an offline stationary recording replay only, run node fly/rhythm_school/transfer.cjs path/to/samples.jsonl using the [BOLT recorder](../../sphero/README.md). The existing analyzer supplies peak times. Its goal stays disconnected. This diagnostic treats successive peaks as consecutive, even across a packet outage. Inspect continuity first. No command mapping, motor control, or validation on real recordings. Do not rely on it for stop detection.

The runtime uses learned radial responses at nominal centres. The density test samples 4, 8, 16 and 24 jittered replicas per centre. The event delay line, impulse detectors, clock conversion and optional mode gate are supplied. The radial tensor does not implement a recurrent volume. The paired socket is a separate fixed geometry experiment.
For the [width sweep](../../log/2026-12-12/2222-seam-width-controls-gain-as-well-as-memory.md) run node fly/rhythm_school/width.cjs after transfer.cjs. The toy starts with fixed injection. Match gain adjusts it as reach changes.
