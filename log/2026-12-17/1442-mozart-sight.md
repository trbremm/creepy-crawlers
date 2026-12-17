## 2026-12-17 14:42 — Can ordinary sight grow a chord? (#608)

Prediction from eae20805. Lookup unsupervised yielded no ready part.
Reuse the shelf rings, the fixed Chorus receiver and L237's internal
probe. The relational wave reference supplies a waveform and clock.
Here a moving spot directly illuminates five receptors. No engineered
delays, phase arithmetic, labels or task error during development.
Keep the oscillator architecture. Supply a generic normalized Hebbian
rule to each input projection and one receiver terminal. Compare
learning on intact frames, frame permutation and no updates.

Expect some direction information but doubt a strict chord will
emerge. Measure the sign of the fixed fourth-region terminal after
the spot leaves. Permit either polarity, established on calibration
cases only. Require at least 75% on fresh directions, above both
controls by 10 points and losing 10 points on shuffling any one
channel. Separately test all subsets of the three internal traces
with the same offline nonlinear probe. Require at least 75% together,
no single or pair above 55%, and joint improvement by 10 points
over both controls. Require all conditions in four of six geometries.
Keep even a negative result. This is a developmental part assay.

After the first two weak receiver scores, before a diagnostic replay,
keep the weights fixed. Ask where direction becomes hard to recover.
Compare raw receptor histories, ring histories during passage, ring
histories in darkness and the receiver state before its terminal.
Expect a loss after passage. Verify that stepping the terminal online
in darkness exactly matches feeding the saved histories. These extra
diagnostic readers never feed back into development.

After observing the weak terminal and strong local trace on 183,
check the testing reset by letting the frozen receiver hear the
same signals throughout passage and darkness. Expect a stronger
answer if the change of context explains the weak response.

### Local direction traces, no strict chord

Zero of six geometries met either criterion. Direction remained
recoverable from the tissue after the light went out. Even fixed
connections carried information. Intact experience raised mean
three-ring accuracy by 2.34 points over fixed and 4.49 over shuffled
frames. Neither meets the 10-point bar.

| Direction accuracy | Intact | Fixed | Shuffled frames |
|---|---:|---:|---:|
| Offline, three rings during passage | 90.17% | 89.58% | 88.87% |
| Offline, three rings in darkness | 68.23% | 65.89% | 63.74% |
| Offline, B and C in darkness | 71.81% | 67.58% | 68.36% |
| Offline, fourth region final state | 57.29% | 57.39% | 56.05% |
| Fourth region's terminal in darkness | 51.63% | 50.91% | 51.30% |
| Terminal after continuous listening | 51.95% | 50.52% | 51.37% |

On 183 the joint score was 81.64%, yet C alone reached 95.31%.
On 185 the joint score was 76.95%, yet B alone reached 89.84%.
These were the only intact joint scores over 75%. More channels
can make this finite-sample observer worse. The earlier phase rule
with each possible middle ring gave 48.76–51.04% averaged across
intact geometries. This checks only one family of relations.

Test shuffling A, B and C individually gave 51.24%, 52.02% and
50.26% terminal accuracy. Continuous listening was 51.17% at the
end of passage and 51.95% after darkness. Changing the reset did
not rescue recognition. Next ask whether predicting the next raw
frame makes timing useful to the receiver without naming direction.
The primary failure leaves open other interactions and learning laws.

### What the tissue received

[Live rule](../../volumes/sight_chord.py), [assay](../../pandora/mozart_sight.py),
[frozen synapses](../../mozart/sight/sight.json), [checks](../../mozart/sight/checks.json).
Keep the previous three seven-slice oscillator geometries plus field
slices, one-way paths and 192-site Chorus receiver. No supervised
weights from the prior receiver. Each ring has a random unit vector
over five brightness sensors. Add .35 times its projection to the
returning field. Update that vector toward simultaneous light times
midpoint activity at rate .012, then normalize. The fourth region
updates one normalized output vector from centered local activity
times its own projection at .003. Mean and output leak rates .02
and .08. These learning rules and the topology were supplied.
No phase, velocity, class sign, corrective reward or clock input.

Seeds 181–186. Each develops continuously on 96 passes of a Gaussian
spot (48 frames plus 16 dark), randomized in speed, size, brightness
and crossing time. Matched left and right movies are mirror images.
Keep both identical initial wiring without updates and the identical
frames permuted before development. Verify 16 ticks of continuing
learning after an in-memory restore. Retain the synapses, reset fast
states and freeze for fresh passes. Four starting snapshots per ring,
randomized independently and paired across mirror cases.

Only evaluation uses direction. Give a Gaussian kernel ridge probe
128 calibration movies and score 256 others (128 mirror pairs).
Use the same protocol on raw light (100%), internal x arrows and
receiver state. Score terminal sign on the last tick, orienting its
polarity once on calibration movies. Ties half. Main test starts
the fourth region from rest at disappearance with 32 dark ticks.
During replay, identical online and recorded-input terminal values
were required. Phase checks use only those 32 ticks offline. Thus
a score for a full history and a single terminal sign answer different
questions. This isolated study does not demonstrate behaviour.

    python -m mozart sight --out light
    python -m mozart sight --out light --replay
    python -m unittest pandora.test_mozart_sight pandora.test_chord_receiver pandora.test_mozart_chord pandora.test_mozart

CPU Torch 2.6.0 and NumPy 2.5.4. The archived first run contains
the original scores. The replay adds diagnostics, now also included
on rerun. Independent verification pending.
