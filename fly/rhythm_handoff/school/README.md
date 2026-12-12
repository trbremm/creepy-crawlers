# Fly cadence school

Load a fresh reader per fly with `const read = require('./s1.cjs')()`. Call `read({pulse, dt: 0.001})` every tick, with a boolean rising edge. Multiply bearing by the returned evidence. See [timing and flight limits](../API.md) and [results](../../../log/2026-12-12/2239-learned-fly-cadence-in-live-flight.md).

An event register shifts the last three elapsed gaps and supplies time since the last pulse, in deciseconds capped at 10. Empty slots are zero. Two copies of a shared 3–24–16–1 tanh network read adjacent pairs and age. The readout applies sigmoid to the lower logit. The register supplies memory, the minimum requires agreement and the weights supply interval discrimination and decay. Silence suppresses output without clearing the register. A long gap shifts through on restart. This is a fixed discrete network with no point density parameter.

Training labels reward unlike short and long neighbours while recent. Blanks, stale gaps and late reads are negative. Only training sees categories. Adam uses 2,400 batches of 512 per seed at 0.015. All final checkpoints are embedded CommonJS modules. The worker-01 detector, bearing, hunger gate and pilot remain handwritten. The scoring harness copies only the chosen reader into each flight packet.

## Reproduce from this directory

- Run `node switch.cjs` for the wider grid and 16 no-reset food/grouped/food sequences per reader. See switch.json for [tick in ms, evidence] at each edge, quiet latency and restart checks. Switch scoring checks edges three and four of each block.
- Run `node bounds.cjs` for all 6,724 legal integer gap pairs in A-B-A histories at ages 0, 40, 80, 120, 158 and 320 ms. This additional check followed the wider screen.
- Run `python score.py` in a clean copy without the four score JSONs (s1 through s3 and reference). Keep fresh.json. The scorer refuses to overwrite results. Each txt records hashes. The fixture was sealed with benchmark.py seed 717213 before training. Use a new seed for future qualification.
- To retrain, run `python train.py` in a separate copy with reader.template. This writes the three modules. Original environment used CPU PyTorch 2.6.0 and Node 22.17.1.
