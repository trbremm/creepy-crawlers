# Yang rehearses motion during rest

Exploratory simulation, codex:yang-dream. Original goal preserved below.
The previous retention study (2342) found a partial transfer of immediate
prediction accuracy with Aster coefficients and weak evidence at 32 s.
The Spark branch’s L216 warns that replay can hurt following a timing change. Reuse Spark's
one-use priority and evenly spaced controls, the 2307 paired approach,
Mendel's thump lineage and Yang's own Aster update. Predict less error
at a repeated post. A tie with equal-budget replay would weaken the case
for selecting by surprise. Check interference on clear floor.

## What changed

Pandora grows a validated additive Mendel genome on the pre-pair Yang
checkpoint. The volume retains up to 64 transitions including earlier
velocity, applied drive, interval, observed velocity and Aster error.
At rest, rehearse up to eight largest misses on disposable copies of
the motion volume. Copy back only the two prediction faces. The uniform
control uses the same budget at evenly spaced indices. Rehearsed and
unused candidates in that batch expire together. No new sensory sample,
elapsed body time, motor output or repeat amplification during rest.
The simulator schedules the pause. The volume chooses what to replay.
No labels about the post, contact times or evaluation scores reach it.
No hardware integration or automatic sleep trigger in this experiment.

## Reproduce

From the project root with Node permissions support, run the public tests
without devices or private files. The paired trials require the original
private checkpoint used in 2342. On integrated main, set YANG_DREAM_CHECKPOINT to its path for all three commands. An unset variable starts a fresh genome. Use a fresh output directory.

```
python -m unittest pandora.test_yang_dream
python -m pandora grow "Let's do that. Give Yang dreams and try it in simulation first" --body Frankenbolt --test yang_dream --out fresh-yang
python -m pandora verify fresh-yang
python -m pandora.yang_dream_shift fresh-yang
```

The worker blocks networking. Tests check identical waking outputs,
bounded storage, exact selection, restart, invalid genome and memory,
and consumption after rest. The first audit compared JSON-normalized
negative zero with an in-memory signed zero and failed. Keep the intact
copy for exact controls and compare serialized checkpoints separately.
The first standalone test used a conflicting import name, corrected
with a local alias. Both public tests passed.

Seeds 0-7 vary approach and lamp phase on one checkpoint. A 1.6 s
encounter follows 2.0-2.3 s of free motion. Each branch then receives
none, uniform or priority replay. Reset the physical approach for each
1.6 s test. In closed loop the volume's own commands determine later
inputs. For fixed inputs score every arm on the control's future post
packets. As a timing check, prepend six free packets before those same
post packets. This splice tests timing on fixed inputs, not collision
physics. Seeds 8-11 are additional approaches for that check.

The restart test uses the standard clock reset and drops the undefined
first prediction. On seeds 0-2 let Yang drive on clear floor for 120 s
at 10 Hz after rest, then reconnect and retest. The delay contains no
extra dreams. The test readouts are independent forks. Compare prediction
and actual displacement separately. The blue lamp is never the target.

## What happened

Mean Aster error, smaller better. Last column counts priority wins
against no replay. These are paired approaches from a single brain.

| Probe | None | Uniform | Priority | Wins |
|---|---:|---:|---:|---:|
| Fixed packets | .058731 | .057822 | .052570 | 8/8 |
| Fixed with later contact | .067191 | .063913 | .061508 | 8/8 |
| Fresh fixed | .077812 | .078567 | .070257 | 4/4 |
| Fresh fixed with later contact | .089222 | .088167 | .080950 | 4/4 |
| Live twin, post | .058731 | .058597 | .054056 | 6/8 |
| Live twin, clear | .033149 | .036210 | .034880 | 4/8 |
| Restart, post | .068442 | .067959 | .062599 | 7/8 |
| Restart, clear | .007557 | .006399 | .008063 | 4/8 |
| 120 s then restart, post | .005336 | .004066 | .006793 | 2/3 |
| 120 s then restart, clear | .000338 | .000776 | .001662 | 1/3 |

Fresh processes reproduced all 24 original fixed errors and selected
tick lists exactly. The full long audit was run once. Both replay modes
selected 28 of 64 rehearsals from the post window across eight seeds.
The rest included ordinary movement. No post label was used.

Priority improved immediate post error by 8.0 percent but displacement
was almost identical (1.280 vs 1.278 cm). Mean contact ticks were 9.5
vs 9.625 of 16. After 120 s the priority post errors by seed were
.001399, .010023, .008957 versus .002054, .003651, .010302 without
replay. One large loss reversed the mean. Uniform beat priority in all
three long post trials. Mean post displacement was 1.663 cm for
priority, 1.896 uniform and 1.785 without rehearsal. There is no
demonstrated durable navigation gain. Leave this experimental. Test
whether spacing rehearsal across the walk preserves the immediate
benefit without degrading free motion before considering hardware.
