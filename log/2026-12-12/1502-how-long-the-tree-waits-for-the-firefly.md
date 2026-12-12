## 2026-12-12 15:02 — How long the tree waits for the firefly


[Prediction and change of threshold](1452-prediction-for-a-phase-locked-listening-tree.md) · [Play](../../docs/volume/moire.html) · [Fresh traces](../../ribbon/tree/results/attention_fresh.json)

On base b521557a the counter worker exported the frozen meadow relay, the toy worker connected the firefly, and the reviewer traced the feedback and timing controls. The supervisor tested the combined loop. No retraining. The tree chooses which leaf can report a flash on the next observation. This is a closed simulation with one stationary source at a time.

The first run acquired all 384 targets. Only 128 stayed put. A flash after a long silence can give a weaker response than a flash at startup. Lowering the threshold from .06 to .03 on those checkpoints yielded 384 complete passes. On three new tree placements the same pairs passed 384/384 again, including glint clearance, departure and capture of the next light. These are exhaustive addresses per layout, not independent animals or unseen weights.

Instant feedback held 384/384 before the blink and 0/384 through it. Continuous scanning and sampling every hop both held zero before it. The fast arm also changes total ticks and misses the startup flash. It cannot isolate delay alone. Replaying the same heard bits with a decoy target preserved the decisions. For seed 1 at leaf 12, three misses left the relay near .72. After refilling, ten consecutive misses brought it to .014 and the following arrival moved to 13.

Run from the root with unused output names. The first saved run predates the additional departure checks. The browser test requires Playwright and Chrome. It matched 402 imposed ticks and all discrete decisions in the 316-sample trace across placements 5201 and 5601, with maximum relay discrepancy below 0.000001. It also exercises the blink, removal, bypass and manual controls.

~~~
python -B ribbon/tree/listening.py first.json --threshold .06
python -B ribbon/tree/listening.py tuned.json --arms counter
python -B ribbon/tree/listening.py fresh.json --start 5600
python -B ribbon/tree/beat_counter.py
python -B ribbon/tree/check_listening.py
~~~
