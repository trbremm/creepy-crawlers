# Elastic and plastic hypervolume shelf

[Play the newest 19](../docs/journal/index.html#material-4) · [Previous 23](../docs/journal/index.html#material-3) · [Earlier 25](../docs/journal/index.html#material-2) · [First 21](../docs/journal/index.html#material) · [Browser adapters, controls and measurements](TOYS.md)

[Inventory](index.json) · [Every component](probes.json) · [Matched comparisons](comparisons.json) · [Notebook](../log/2026-12-16/1004-elastic-reach-and-plastic-rest-across-the-shelf.md)

Can a passing signal leave the next one a different path? Try the same part with a 20 ms touch and a 400 ms push. Run from the repository root.

~~~python
import numpy as np
from hyper_shelf import load

for duration in (.02, .4):
    p = load("wave_body_avg_s2")
    x = np.zeros(len(p.xyz))
    x[0] = 1
    p.material.advance(x, duration)
    p.material.advance(0*x, 1)
    print(duration, p.material.rest[0], (p.weights()["base"]-p.source["base"])[0])
~~~

To let activity itself supply the next load, try this cylinder strip. Each slice has its own material. Save and restore include packets in flight and neural activity.

~~~python
from hyper_shelf.chain import Chain
chain = Chain("wave_body_avg_s2", gain=.005)
for i in range(100):
    tail = chain.step([np.sin(i*np.pi/9), 0])[-1]
print(tail)
state = chain.save()
print(chain.step([0, 0])[-1])
chain.restore(state)
print(chain.step([0, 0], bypass=True)[-1])
~~~

## What this shelf contains

All 333 pairs in [the nine capability shelves](../volumes/SHELVES.md) have derived entries. Each pins the existing local weights by SHA-256. Keep library/parts alongside this directory. Source flags include 102 ready, 147 experimental and 84 held. Supersession is an independent flag on 30. **Every derivative is experimental.** The compiler, original checkpoints, genomes and installed creatures are unchanged. Other collections such as robot genes and language circuits use separate formats.

| Sites | Count | Where displacement enters the returned checkpoint |
|---|---:|---|
| Learned cylinder positions | 262 | Slice base drive |
| Learned cylinder positions | 26 | Ribbon bias |
| Fourier sheets | 27 | Sample 16 or more angles per sheet and project the displacement back into drive coefficients by least squares |
| Learned angles on a supplied ring | 6 | Touch head output bias |
| Supplied ring in unit index order | 12 | Nine radial hidden biases and three tentacle first-layer biases |

The last two embeddings use radius .6 at height .5. Unit order is arbitrary in the synthetic rings. No evidence makes it a meaningful anatomical neighbourhood. Fourier truncation can smooth a local change. Only the base-drive cylinder has an integrated activity feedback runner here. Elsewhere callers supply signed loads and consume weights() on each update. A snapshot alone cannot continue learning. Treat shared tensors as read-only.

## Mechanism and controls

[Material](material.py) adapts the compact XYZ and time overlap in [hypercloud](../volumes/hypercloud.mjs) and the yield idea in [Pandora physiology](../pandora/PHYSIOLOGY.md). This is a designed drive layer. Learned points stay fixed. A signed bend at each site changes its effective spatial reach and the time profile of outgoing loads. Past loads and emission shapes remain fixed. The receiver uses its current stretch.

* Each 10 ms step integrates past signed loads over a squared, clipped ellipsoid. Delay spans 40–70 ms, half-width 20–30 ms, pair reach .65–1.15. Self contact is included. Normalization adds .25 to incoming mass.
* Bend relaxes over 80 ms toward the bounded sum of rest, .75 local load and .25 incoming field. Beyond .3 strain the excess moves rest at a rate proportional to absolute local load, with a .4 s time constant and ±.35 cap. Zero local load closes writing. Quiet leaves the new rest intact.
* Gain multiplies bend before addition to drive. Default .05 reproduces the stress test. Try .005 for smaller perturbations. Bypass disconnects readout while material keeps tracking. Start a fresh instance to clear it. Use plastic=False, space=False or time=False to remove rest writing, spatial dilation or temporal dilation respectively. Use whole multiples of step in seconds.

## What changed

All 333 short pulses moved drive without writing rest. After the longer push and a second of quiet, maximum absolute drive changes ranged from .01150 to .01745. A reverse push changed the sign of mean rest in all 333. Serialization repeated the quiet continuation exactly. The component probes changed all 333 continuous outputs. These are sensitivity tests, with synthetic inputs and common wiring. They do not grade each job. See [replay](replay.py) for the untyped ring, isolated tentacle layers, baked field and radial logits.

The wiring matters. The largest initial change, .9792 on antenna_v2_s2, fell to .00291 with the recorded five slots and central readout. Both the wiring and field schedule changed. Of 289 strip probes, 234 had recorded slots. The remaining 55 used field–part–part. All 289 changed on replay. A missing output list selects all part slices.

On three wave geometries a single driven site retained .297–.330 bend after one second of quiet. Elastic only retained less than .000004. Cutting spatial dilation changed peak absolute trace differences by .0063–.0251 and cutting temporal dilation by .0082–.0302. Against 2.5 ms steps, maximum error fell from .00333 at 10 ms to .00115 or less at 5 ms. This checks one load schedule.

| Wave start | Bypass tail RMSE | Elastic only | Full | Full at .005 |
|---|---:|---:|---:|---:|
| 1 | .1373 | .1073 | .1069 | .1309 |
| 2 | .1360 | .1287 | .1283 | .1336 |
| 3 | .1666 | .1924 | .1923 | .1657 |

All 12 slices stayed below .25 in every arm. One 18-tick sine, 100 ticks of 20 ms, last 60 scored against one tick of lag per slice. Restart after tick 65 reproduced the remaining 35 exactly. Starts 1 and 3 are held. Almost all the shift is already present with elasticity alone.

The scanner changed seven categorical outputs across three models on geometry 109. On ten fresh geometries per model, reducing gain from .05 to .005 reduced changes from 109 to 11 across 61,440 individual decisions (next phase and pulse). All 304 taught rows stayed correct in every comparison. The other input combinations have no school target here. The flips record phase, byte and output index. Prefer bypass when exact preservation matters.

## Reproduce

~~~powershell
python -m hyper_shelf.build
python -m hyper_shelf.compare
python -m unittest hyper_shelf.test_shelf volumes.test_shelves
~~~

Use ordinary Python with assertions enabled, NumPy and CPU PyTorch. The scripts replace only the local generated JSON files. Next test whether two histories change a later **useful** readout on a fresh memory task with elastic and frozen controls. No body, hive, task-specific retraining or hardware was used.
