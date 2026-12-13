# Retinal pulse detector

Use `const detect = require('./p1.cjs')` then `detect(previous, current)` on consecutive 12-column brightness rings, 1 ms apart. Emit false on the first frame. Supply the boolean and elapsed seconds to the [frozen cadence reader](../school/README.md). To assemble, use `require('./sensor.cjs')(detect)({makeCadence: require('../school/s1.cjs')})`.

Averaging supplies orientation invariance. A logistic neuron learns one weight per frame and a bias. Positive logit means pulse. No debounce or reference detector participates. The original thresholds in sensor.cjs update bearing only. The worker-01 pilot handles hunger, flow and altitude. This port cannot distinguish sources of identical total light. Evidence covers single flashing targets with optional steady clutter and the arena renderer at contrasts 0.65 and 1.0.

## Reproduce from this directory

- Run `node verify.cjs` on saved scores. See [results](../../../log/2026-12-12/2243-retinal-pulses-reach-the-learned-cadence-reader.md).
- In a copy, run `python run.py` and `node verify.cjs` to regenerate the sensor and scores. The harness extracts the original bearing code, runs the existing flight simulator and uses its brightness schedule and capture time only for scoring. Reference flights supply fixed histories to all three readers. Separate live flights close the loop. Off tests only hungry food flights. JSON records include tick indices, errors and outcomes. hashes.json identifies board files and frozen weights. The fixture used benchmark.py seal with seed 902431. Reserve another seed for any further tuning.
- Run `python train.py` in a copy to reproduce p1 through p3 and screen.json with NumPy. Each seed trains on 1,200 batches of 128 synthetic moving Gaussian spots with optional clutter. Gradient descent on logistic loss uses step 0.25. Independent labels come from light state transitions. The single-frame controls use identical samples. The screen includes weaker contrasts down to 0.45.
