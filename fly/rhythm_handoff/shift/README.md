# Learning retinal motion from prediction

[First result](../../../log/2026-12-12/2313-retinal-rings-learn-direction-but-motion-gain.md) ? [First prediction](../../../log/2026-12-12/2311-prediction-for-retinal-motion-from-staggered.md) ? [Higher order prediction](../../../log/2026-12-12/2315-prediction-for-higher-order-pascal-tree-of-rings.md)

![Frozen neural activity and gain](../../../docs/volume/retinal-shift.svg)

## Port and training

Two rings see successive 12-column samples. Both use the same eight three-column tanh filters and their spatial mirrors. Opposite cross-products of responses from adjacent ticks carry sign. Reflection or temporal swap reverses it. A coincident pair cancels. The readout returns one displacement in columns per millisecond. A template baked into the architecture supplies antisymmetry. Learning supplies filter responses and amplitudes. This is a fixed-resolution CommonJS research lead outside the volume compiler. No density transfer claim.

Train on 1,100 batches of 96 synthetic constant-velocity triplets per seed. Old and current frames enter the network. The prediction objective warps the current ring by the estimated displacement using its neighbor slope. Minimize squared error against the next frame. The school does not provide motion labels. Up to two spots translate together. The isolated test uses 4,096 other triplets. The supplied input is brightness relative to .05. No world angle, separated distractor, or movement command enters the estimator.

The flight sensor applies this shift on the next tick. The existing b1 change gate holds the previous estimate through large changes. The fixed slope, delayed subtraction and circular readout still supply the warp and bearing. Tied p1 determines rising edges. The direction is held between rises. Cadence s1 and the worker-01 pilot are frozen. The geometric solver runs only in the geometric control. Ground truth for scoring comes from a temporary instrumented flight packet.

    const estimate = require('./neural.cjs')(require('./s1.json'));
    const read = require('../vision_check/rings.cjs').sensor(1, estimate)({
      makeCadence: require('../school/s1.cjs')
    });

## Reproduce here

Run node summary.cjs for saved base scores. Regenerate with Python, CPU PyTorch 2.6 and Node 22 in a copy with the same siblings. Run python train.py, node contrast.cjs, python run.py, python live.py, node summary.cjs and node render.cjs. Scene fixture fresh.json uses benchmark.py seal seed 902539. Replay keeps the six earlier failures separate from the 12 new always-write histories. Live tests start new closed loops for every arm.

## Middle fields

![Ring, sphere and Pascal connections](../../../docs/volume/retinal-middle.svg)

[Results](../../../log/2026-12-12/2319-pascal-ring-paths-and-higher-order-retinal.md)

Run python gain.py and python middle.py after training. Run python run.py middle for replay and python panel.py for live flights. Then run node report.cjs. These experiments keep the same three encoder checkpoints and use 16,000 additional synthetic examples per seed. A new synthetic screen of 4,096 examples measures error relative to predicting no change. The scene fixture gain-scenes.json uses 902557. Reserve another seed for future tests.

Constant and divisive fits use the same frozen cross-products. The divisive denominator is positive offset plus a positive weight times the current hidden energy relative to darkness. It depends on the current sample, so full time-reversal symmetry is not guaranteed for that arm.

Each middle layout has 36 comparisons. The ring spaces them evenly in azimuth. The spherical shell staggers three equal-area latitude bands. Both use row-normalized Gaussian distance kernels to the two input rings. The Pascal layout implements two half-column branches analytically. Four paths end on three rings at offsets -1, 0, +1. The identical center paths merge with multiplicity two. The equal arm uses the same endpoints, each counted once. This is a collapsed tree, with no separately evolving internal states. Both time orientations are averaged. Branching and extra projections have different compute costs.

Order 2 pools oriented products. Order 3 adds products times mean filter activity above dark. Order 4 also adds products times mean squared activity above dark. There are 8, 16 or 24 shared coefficients respectively. Fit ridge regression through the same future-frame reconstruction objective. Higher order changes capacity. The comparisons isolate the whole readout and do not attribute differences to polynomial degree alone.

    const estimate = require('./middle.cjs')('pascal4', 1);

Use that function at the same port as above. The original live baseline retains the same rising-edge update policy as every comparison. The existing production choice b1 remains unchanged.

Run node verify.cjs after node report.cjs to verify the saved controls, Pascal multiplicity, and both live panels. The full middle replay evaluates 44 arms and their reflections, and may take several minutes. Reproduction uses Python 3.13 and Node 22.17.1 or compatible. The original synthetic training script uses CPU PyTorch.
