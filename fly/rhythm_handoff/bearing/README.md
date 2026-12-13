# Rhythm fly bearing

Use the following from this folder, with 12 brightness columns every millisecond. Create a fresh sensor per flight.

    const read = require('./sensor.cjs').sensor(require('./b1.json'))({
      makeCadence: require('../school/s1.cjs')
    });
    const [forward,left] = read(ring, .001);

The default onset reader is p1. The school fits one shared quadratic response to absolute column change and a threshold on the resulting vector length. The teacher uses the light transition during training only. Each of three starts uses 20,000 pairs with angular shifts up to .012 radians. Ring geometry supplies the axes. Crossing the fitted threshold stores the normalized arrow, otherwise the previous direction persists until another write or a reset. Cadence scales the output, including silence. The worker-01 pilot still supplies hunger, flow and altitude control. Simultaneous flashing sources and large head movements are untested.

Run node verify.cjs for saved evidence. To regenerate in a copy alongside the same siblings, run python train.py (NumPy, also creates temporary pairs.json), python run.py, python run.py --controls and node verify.cjs. The saved fresh.json came from python ../benchmark.py seal fresh.json --seed 902437. Reserve another seed for further tuning. The simulator schedule is only used to render the light. The original sensor runs separately for replay and baseline flights.

[Results and controls](../../../log/2026-12-12/2249-rhythm-vision.md). The background comparison reuses synthetic screen 3117 and changes only the past coefficient in the tied control. No flight in this folder uses that modification.
