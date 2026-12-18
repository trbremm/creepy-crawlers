# Can internal pressure carry a missing meal into a moving arm?

Prediction before simulation. Reuse Gauss [continuous junction](https://github.com/trbremm/creepy-crawlers/blob/7905711404afa157e23a71a5bf73e52b4fc8ae8b/log/2026-12-18/2333-voronoi-moire.md), its calibrated geometry and the [three omission starts](../2026-12-18/2332-kraken-omission.md). Lookup L208 suggests tracing the receiver through motor output. Pandora's storage-pressure match handles resource thresholds, not neural communication. No action targets. Mendel v12 adds one moving junction per lobe. One sender swells with ongoing cortical change and the local gland difference. The other receives the previous taste prediction error and pressure from the two adjacent lobes. Return the adapting gauge to existing cortical receptors. Keep v11 gland learning intact.

Expect measurable cortical and torque changes before a first bite. Cut only the taste input to pressure and predict the cortical divergence at the next tick after the first missing taste. Compare a severed pressure output, separated lobes and the sum of two independent copies driven separately. Expect less interaction than total transmission. Recompute the interaction on identical recorded drives. A change in live behaviour alone cannot identify the mixing term. Test three related starts, two silent offers then two paid. No gain selection by food score. Preserve spontaneous activity and check a restart without an external pulse or food.

Additional prediction after initial live and cut scores. Hold the recorded cortical and gland source fixed. Remove only the largest omission pulse of the first silent offer from the wall input. Expect one update per lobe hop in the pressure replay, disappearance of the distant response with lateral pressure cut, and reproduction of every original gauge before intervention. This isolates a route from the existing direct neural lateral pathway. No clean speed of propagation is inferred for the whole animal.

Second prediction. The initial runs left 88 to 90 percent of cortical samples beyond absolute .99. Try a separate v13 genome with divisive shunting on recurrent input. The strength depends on current absolute local compression. Predict fewer saturated samples and larger local response to a small injected current. Check the same starts with shunting removed, the pressure output cut, and a constant per-lobe conductance matched to the time average of the live shunt. Expect weaker effects when conductance is static. No behavioural gain assumed. All arms retain other learning.

Follow-up after the saturation test. The matched constant controls also released saturation, yet obtained zero meals against two. Replay just the recorded shunting conductance, leaving direct pressure stimulation online. Expect exact replay when aligned. Circularly move it 20 ticks earlier within each 241-tick offer or exchange opposite lobes at matched times. I expect at least one of the two meals to disappear under a timing change. Offline diagnostic only, never a deployment mechanism. Preserve the same starts.

## One missed taste in the ring

[Read the wave](../../kraken/results/pressure-v1/wave.png). Cajal held the cortical and gland source and original taste history fixed, removed a single error at the pressure inlet, and allowed the junctions to respond. Intact replay reproduced every gauge of the first offer exactly. In A, removing the largest error in lobe 6 at tick 195 changed that lobe's stimulation at 196, neighbours at 197 and the opposite lobe at 200. B and C showed the same relative arrivals. On both genomes the opposite peak was only about 0.35 percent of the source peak. Disconnect the neighbouring chambers and the change remains local. The supplied 50 Hz update order gives 20 ms per step. This measures the pressure route in isolation, not a universal speed through the swimmer.

In separate live pairs, removing only the taste input to pressure preserved the original omission pathway but changed cortical outputs, torque requests and joint state at ticks 130, 130 and 132. First taste errors above 1e-9 occurred at 129, 129 and 131 respectively. Differences are RMS above 1e-10. Changes during a step are sampled together. These are first detectable differences, not estimates of useful signal size.

## What was connected

Mendel v12 grafts a calibrated three-chamber junction onto each of eight lobes without changing their trained contacts. One wall feels mean absolute cortical change plus the fast minus slow gland signal. The other feels signed taste error plus nearby pressure activity. Pressure acts on the shared cavity. Its adapting signal passes back through all 32 existing receptor sensitivities per lobe with bounded gain .18. V13 also divides recurrent drive by one plus .6 times absolute gauge magnitude. No muscle labels, food orientation, added oscillator or action selection enters the organ. The older sensory pressure channel remains intact. These couplings and gains were supplied. No claim that the animal learned them. This is a new optional genome on the live swimmer. The default browser genome is untouched.

Gauss source 7905711404afa157e23a71a5bf73e52b4fc8ae8b supplied [clipped walls](https://github.com/trbremm/creepy-crawlers/blob/7905711404afa157e23a71a5bf73e52b4fc8ae8b/volumes/power_cells.mjs) and [calibration controls](https://github.com/trbremm/creepy-crawlers/blob/7905711404afa157e23a71a5bf73e52b4fc8ae8b/log/2026-12-18/2327-voronoi.md). The browser-local port adds serializable wall positions. Its continuous 7/8 and 7/10 sweeps reproduced Gauss's entire recorded JSON, including difference amplitudes .001603 and .004450. No imposed gratings drive the Kraken. On all recorded live inputs the joint response minus added single responses had RMS .00074 to .00086 against a gauge RMS of 1.36 to 1.41. Straight controls stayed below 1.2e-14. This identifies a small interaction. We did not isolate a particular beat in the animal.

## What changed in the swimmer

Four seconds without food or external pulses produced a measurable change in torque in all three bodies at the first sample. The mass centre path changed by less than .001 m per body. We did not find improved propulsion. A save after 100 steps reproduced the next 100 measured frames exactly through JSON restart. The two genomes then ran separate trials on the same three prior histories with one refill, two offers with taste and calories withheld, then two paid offers per body. Cutting pressure reproduced the original two silent offers exactly.

| Condition | Cortex samples beyond absolute .99 | Mean local slope | Meals out of six |
|---|---:|---:|---:|
| Pressure cut | 89.16% | .03357 | 0 |
| V12 stimulation | 89.13% | .03376 | 2 |
| V12 added single responses | 89.16% | .03357 | 2 |
| V12 isolated lobes | 89.17% | .03378 | 0 |
| V13 stimulation and shunt | 78.33% | .05745 | 2 |
| V13 constant shunt per lobe | 78.43% | .05658 | 0 |
| V13 shifted shunt | 78.35% | .05722 | 2 |
| V13 opposite shunt | 78.34% | .05723 | 2 |
| V13 taste input to pressure cut | 78.35% | .05725 | 1 |
| V13 isolated lobes | 78.48% | .05674 | 1 |

Local slope is the analytic derivative of tanh at the recorded output, averaged over the 256 cortical cells and 964 updates per body. A higher slope means greater sensitivity to a small current at that site with all other inputs fixed. No inference about perception or global sensitivity follows. Static shunting released almost as much saturation. Exact replay of the shunt reproduced every recorded frame. Circular advance by 20 ticks within each offer or exchanging opposite shunts preserved both meals despite altered torque. The yokes use archived traces including future samples and serve only as offline controls. V13 with shunting removed matched v12. Earlier arms reproduced exactly on rerun after adding the controls.

These selected histories share training and the same two paid opportunities per body. The additive twin earned the same meals, and shunting also failed to improve that score. The finding is a working internal route and altered responsiveness. General feeding benefit, learned use of mixing and useful timing remain open. Next vary the interval to the first real meal on unused starts, comparing the active junction against summed singles and a replay from a different history.

## Replay

From the repository root with Node and Python, choose fresh directories A and B.

~~~sh
node kraken/pressure_reference.mjs
python -m pandora.kraken_pressure A 12
python -m pandora.kraken_pressure B 13
python cajal/pressure_check.py A B
python cajal/pressure_chart.py A
~~~

Compare parsed results to kraken/results/pressure-v1 and pressure-v2. Plotting uses Pillow and Windows Segoe UI. Cajal records preselected locations and performs external cuts and replay. No automated probe search. Local Node runs deny network access. GPT assisted design and analysis. Exploratory lead pending independent verification.
