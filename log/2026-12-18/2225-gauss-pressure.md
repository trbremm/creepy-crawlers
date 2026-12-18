# Can an insulated volume feel a busy neighbour?

Owner asks whether signal pressure can become volume pressure through insulated clusters. Exploratory isolated material test from 3c1409c0b. Lookup found no direct match. Pandora growth surfaced storage pressure, a different quantity. Oppenheimer points to [plastic seams](../2026-12-15/0000-plastic-seams.md), which changed conductance. Reuse the actual Mendel Voice elastic tissue, keep conductance zero and give adjacent compartments a movable partition. Treat mean squared displacement as swelling, with the same scale for all chambers. This is a chosen material analogy.

Prediction before running. Intervenability suggests a busy neighbour should attenuate an early pulse more than a distant one. Reverse its polarity and the effect should persist. Clamp the shared walls and the effect should vanish. A silent receiver should stay exactly still, unlike a direct leak. Compare the same pressure history shifted in time to separate timing from total dose. Sweep probe delay and watch for release. No brain, learning or hardware claim.

First sweep. Near fell 11.8% at delay 2 and rose 1.13% at 16, where far was still down 1.73%. Before the next check, predict that removing direct relief of damping under tension will shrink the boost. Compare a constant equal-integral pressure perturbation. Test a weaker swelling law and a slower wall without tuning the original.

The boost persisted at +0.85% with compression-only damping. Predict that restoring the partitions to equal volume immediately before the probe removes the residual advantage while preserving all tissue states.

## The wall changes what the next pulse can do

Run from the root with Python and Node 22.

~~~powershell
python -m gauss.pressure
python -m gauss.pressure --mobility 0
python -m gauss.pressure --mobility .09
python -m gauss.pressure --swelling .16
python -m unittest gauss.test_pressure
~~~

[Bench](../../gauss/pressure.mjs) and [recorded sweep](../../gauss/pressure.json). Trace columns are tick, five pressures, five volumes before movement and the receiving far-face peak after that tick. Each tick contains three Voice substeps. Five separate 5 by 5 by 7 Spark meshes form a chain. A unit initial velocity at inlet zero of chamber 1 or 4 excites the sender. Chamber 0 gets its own unit pulse after the stated delay. No connecting signal springs. Only the local pressure difference moves a shared wall. A positive move adds space on the high-pressure side and removes exactly that much on the other. The total stays five.

For mean squared displacement A, preferred volume is 1 + .32 A/(A+.005). Normalized pressure is preferred minus actual volume. Move .18 times the pressure difference per tick. The local velocity retention factor is min(.98, .87 exp(-pressure)). These are hand-supplied constitutive choices in a dimensionless simulation. The mesh does not physically remesh or conserve mechanical energy. The wall is an extra state variable.

| Delay | Nearest | Four walls away | Same excess pressure shifted 16 ticks | Walls reset just before probe |
| --- | ---: | ---: | ---: | ---: |
| 2 | -11.80% | -0.08% | +0.11% | -5.45% |
| 16 | +1.13% | -1.73% | -9.40% | -0.03% |

Percent change in maximum absolute displacement across the far face over 64 ticks versus identical receiver stimulation without sender activity. Shifting the signed excess above the idle-sender pressure trace wraps circularly. Replacing it by its mean gave -0.80% and -1.00%. Both are external replay controls. The wall reset kept every lattice state and allowed subsequent motion. With half swelling, the near changes were -7.37% and +0.70%. Half mobility gave -8.36% and +0.09%. No independent replicates or uncertainty claim.

Clamped walls removed the effect throughout. Without a local pulse the receiver stayed still, while a direct 5% velocity leak gave a peak of .00411. Reversing sender polarity preserved the pressure and receiver trace at delay 4. Restoring all tissue and volume states at tick 3 matched uninterrupted execution there. Disconnecting pressure from damping removed the sender effect at delay zero.

The membrane retains a trace of past activity that changes the response to a new pulse. Pressure still conveys timing and intensity, so this is not information isolation. No learned benefit established. Next hold total activity fixed and compare nearby synchronized and staggered pulses to see whether a third cluster can discriminate timing without receiving their signs.
