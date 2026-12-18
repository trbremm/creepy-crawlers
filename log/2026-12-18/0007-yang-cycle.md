# Alternating ordinary and high-error motion rehearsal

Follow 2687d8eb, log/2026-12-17/2353-yang-dream.md. On the source branch L216 recommends
equal budgets and timing shifts. L217 separates storage from selection.
The predicted benefit is keeping more of the immediate improvement
after a two-minute walk. A single unusually good walk could also lower
the mean. The paired brain keeps 64 transitions. Reserve the top four
by forecast error. Rehearse four evenly spaced examples from the
remaining chronological list, then the reserved four. Eight distinct
updates per rest. The two phase names are analogies.

Run with the private starting checkpoint from the original audit. On integrated main, set YANG_DREAM_CHECKPOINT to that local path for both commands.

```
python -m unittest pandora.test_yang_dream
python -m pandora grow "Do that, and add that as a regular part of Dreamscape" --body Frankenbolt --test yang_dream --out fresh-cycle
python -m pandora.yang_dream_shift fresh-cycle
```

The route now includes all four arms. This comparison reused the three
original control records and ran the new arm on identical seeds. Fresh
processes reproduced every immediate fixed-input score and selected
tick list, plus the full short trial for all four arms on seed 3.

| Aster error | None | Uniform | Priority | Cycle |
|---|---:|---:|---:|---:|
| Fixed packets | .058731 | .057822 | .052570 | .053809 |
| Fixed delayed | .067191 | .063913 | .061508 | .062728 |
| Fresh fixed | .077812 | .078567 | .070257 | .072735 |
| Fresh delayed | .089222 | .088167 | .080950 | .084161 |
| Immediate post | .058731 | .058597 | .054056 | .054146 |
| Immediate clear | .033149 | .036210 | .034880 | .035020 |
| Restart post | .068442 | .067959 | .062599 | .064170 |
| Restart clear | .007557 | .006399 | .008063 | .007357 |
| 120 s then restart post | .005336 | .004066 | .006793 | .003709 |
| 120 s then restart clear | .000338 | .000776 | .001662 | .001282 |

Eight paired approaches, four extra fixed probes and three long walks.
Cycle won 6/8 immediate post comparisons against no replay. At two
minutes its post errors were .001543, .007385, .002201. It beat uniform
only on the last seed and won the mean. Immediate post displacement
was 1.290 vs 1.278 cm without dreams. Clear-floor interference remains.
No robust navigation or durable memory claim. The regular Dreamscape
guest uses the same sleep code with its own genome and room history.
Keep that test separate. No motor or live checkpoint changes.
