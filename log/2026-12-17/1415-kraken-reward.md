# Does rewarding swimming help the Kraken travel?

> Let's add a gland to reward swimming

Prediction at ef01d145. Lookup kraken glands reward returned L231. Reuse the [whole-body measure](1310-kraken-paddles.md) and [gland controls](1216-kraken-glands.md). Interpret swimming as persistent mass travel in any direction during active arm work. Two successive half-second displacements must agree. Expect a transient release on the first sweep, none on periodic returns, dragging or jet travel. I predict strengthening recently coactive synapses will increase late travel compared with disconnected receptors. A constant matched dose doing as well would weaken a timing claim. Measure actual displacement separately from rewarded activity. No supplied action, direction, phase, or wave.

First run. V1 travelled farther over 16 seconds in all three layouts, but lost two of three on seconds 8 to 16. A constant matched dose beat two total distances. Checking the supplied proxy on 2 cm sinusoidal rocking at periods 24 through 200 ticks exposed a loophole. At 100 ticks the mean level over 1000 updates was .314. Revisit L231 mass and source history before claiming useful progress. Predict that discounting positions revisited within five seconds, excluding the most recent half second, will remove sustained release for these loops while preserving straight travel. Test the same layouts and three new rotations. This supplies a recent-position memory and penalizes tight circles too. Keep V1 reproducible.

## What is supplied

The [Pandora intake](../../pandora/kraken_reward.py) uses the existing experimental swimmer route. [Mendel](../../mendel/kraken_reward.cjs) validates the parent genome and organ parameters. The [live organ](../../docs/kraken/reward.js) reads a supplied whole-body position sense from the simulator. Every 20 ms it takes the positive part of the dot product between successive half-second displacements. V2 caps this by squared separation from the nearest mass position between half a second and five seconds ago. Divide by the capped value plus one square centimetre. Concentration moves 12% toward the result each update. The hand, inactivity and jet clear it. This is a designed internal incentive, with privileged position information. An external push followed by coasting during active strokes could still fool it.

Each existing delayed input in each lobe tracks the product of arriving activation and the receiving cell's change with a .04 exponential update. The previous trace times circulating level times .012 changes its weight offset, bounded at plus or minus .2. This signed update can weaken or strengthen the link. Memory is local to the individual, saved with the gland and lost at rebirth. No direction, muscle target, stroke or explicit oscillator enters that rule. The original prediction glands still work. Blocking reward prevents new writes, leaving earlier changes intact. The arm-only toy now starts with Swim reward. Select Forecast with glands to get the parent.

## What happened

[First version](../../kraken/results/reward-v1/results.json) and [revised version](../../kraken/results/reward-v2/results.json). The first three rotations were reused, the last three were new. Whole-body displacements in centimetres over 16 seconds and over the last eight seconds alone.

| Food rotation | Parent | Reward | Matched constant | Late parent | Late reward |
|---|---:|---:|---:|---:|---:|
| 0 | 8.27 | 11.10 | 15.36 | .91 | .57 |
| .37 | 7.12 | 12.04 | 16.80 | 1.51 | .90 |
| -.61 | 9.67 | 18.05 | 13.00 | .68 | 1.41 |
| .19 | 9.02 | 10.00 | 12.30 | .53 | .40 |
| -.48 | 13.34 | 21.48 | 36.03 | 1.13 | .85 |
| .82 | 8.93 | 7.96 | 13.33 | .35 | .96 |

Mean net 13.44 cm vs 9.39 for the parent and 17.80 for a constant dose. Mean absolute work rose from 1807 to 2039. The late prediction failed, .85 cm for both parent and rewarded. Every rewarded run hit the offset limit somewhere. No meals in rewarded runs. A constant uses the mean concentration delivered in the paired live swim, including early zeros. This offline control requires future information. The recorded mean field for constant is its own unused secretion. Its delivered dose is live.mean. The blocked copy exactly reproduced parent positions at each sampled second, work and meals.

The revised organ stopped sustained release for 2 cm sinusoidal rocking with periods 24, 25, 26, 50, 75, 100, 150 and 200 ticks. This check covers the last 500 of 1000 updates. First excursions can still count. It can undervalue efficient tight turns. One founder, no proof of sustained skill or superiority of contingent timing. Next test whether weight saturation prevents later adaptation.

## Rerun

From the repository root with Node 22 and Python 3.13, use new output folders.

~~~sh
python -m pandora.kraken_reward out/swim-first 1
python -m pandora.kraken_reward out/swim-revised 2
~~~

Compare parsed results.json to the records. The [assay](../../kraken/reward-test.mjs) denies network calls, checks developed parameters against the toy, rejects bad genomes, tests synthetic paths, compares receptors and checkpoints, and requires exact restart over the final 40 updates. Serve docs over HTTP and open /kraken/. Switch Block reward receptors during a swim to hold the offsets while the level changes.
