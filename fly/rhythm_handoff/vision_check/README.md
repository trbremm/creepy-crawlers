# Rhythm fly vision checks

Use this assembly from this directory. Start a new sensor per flight.

    const detect = require('./tied.cjs')(1);
    const read = require('../bearing/sensor.cjs').sensor(
      require('../bearing/b1.json'), detect
    )({makeCadence: require('../school/s1.cjs')});
    const [forward,left] = read(ring,.001);

The detector accepts two successive 12-column rings and reports a rising pulse. Each frozen p1 to p3 supplies its present weight and bias. Subtracting the previous mean first forces exact cancellation of an additive constant in real arithmetic. This is a geometric constraint on a trained readout. No retraining or access to scene labels. The original sensor default stays p1 for historical runs. The worker-01 pilot still provides hunger, flow and altitude responses.

Run node verify.cjs here for saved evidence. To regenerate in a copy alongside the same siblings run python fresh.py, python run.py isolate, then node verify.cjs. The fresh fixture came from python ../benchmark.py seal fresh.json --seed 902461. Reserve a new seed for future qualification. Each seed file pairs the original and tied live trajectories. They can end pursuit at different times. Expected edges stop at capture. The simulator continues for 2.8 seconds total. The isolation file uses the separate earlier failure set and the unmodified p1. First disagreement means over 15 degrees between cue vectors of length above .8, in milliseconds.

[Predictions](../../../log/2026-12-12/2254-vision-check-prediction.md) and [results](../../../log/2026-12-12/2255-vision-check-results.md).
