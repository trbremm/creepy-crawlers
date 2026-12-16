# Horizon · remembering an imagined event

[Prediction](../log/2026-12-16/0000-horizon-present.md) · [Recipe](../mendel/horizon.py) · [Live ring](../volumes/horizon.py) · [Twin results](present/results.json) · [Fixed history controls](control.json) · [Source exchange](source.json)

The owner suggested growing two imagination trees at design time, with the stem at their shared present. A later observation adds a harder requirement. Can the creature remember both that it imagined something and what it imagined?

## An exact loss of information

Hold the observed event and delivered actions fixed. Exchange the already action-weighted surfaces arriving from the two directions of time. All 210 pairs differed by more than 1e-10 somewhere. Yet across all recorded updates, the largest change in elastic bend, slow rest and returned pulse was **zero**. Rotating only the forecast surface by half a turn changed slow rest in all three lives (maximum absolute differences .117, .233, .162).

The reason is local. For a forecast F, observation O and reconstruction B, the load at one angular site is

    tanh((F − O)/scale) × tanh((B − O)/scale)

Swapping F and B preserves the product. Even a perfect reader of these rings cannot generally tell which pattern belonged to which source. This is a fixed-input intervention at the junction. The two predictors elsewhere retain distinct weights. Their ability to recall a particular episode remains unknown. The archived experiment logs are inaccessible to the creature.

## What ran

Pandora grew the [harmonic founder](../frankenbolt-harmonics/README.md) through Mendel. The existing live volumes supply motion and learn the two prediction fields in three noisy 500-tick closed-loop T1 simulations. The 30 imagined nodes use shared predictors per direction. Each fork level now spans 4, 8 or 12 more ticks beyond a single initial step. This first implementation adds four rings of 128 sites to the existing founder. The 258-tile expansion and spatial bridge study remain open.

    forecast at t − h  ─────→  actual event at t  ←───── reconstruction at t + h
                                      │
                            local residual product
                                      ↓
                       elastic bend → plastic rest
                                      ↓
                     next harmonic return → stem

Every 25 ticks, retain the forward tree. At twice each lag from launch, collect the backward tree. At the next scheduled junction process all available matches in order. Discard the pending forecast after its deepest match. For each branch attenuate its angular surface by 1/(1 + mean squared motor mismatch / drive²) before averaging. Hypothetical movements may differ from the actual commands. The live reverse field has experienced the intervening history.

Angular Fourier orders 1, 2 and 4 share the ring. Elastic retention per update is .5, .75, .875 and .9375. Rest moves 8% toward bend. Normalized inverse ranks mix the four shapes into a bounded modulation of the returning carrier before saturation. Uniform and reversed budgets also change the pulse. No special advantage for finite zeta weighting is established. Reach and decay are inherited constants here.

Removing slow rest changed motor requests in 54 of 57 four-tick probes, including every probe following the first in each life. Per-life median peak effects were .00108 to .00148 mm/s. Exact restoration succeeded. Maximum trajectory separation from the previous founder was under .002 mm, including the timing change. Fixed-history replay with both imagined inputs zero retained .923 to .970 cosine similarity to the complete rest trace. The common observation explains much of its shape.

## Missing moment

Freeze both predictors halfway through each life. Start each at zero velocity and use only the last left-hand command throughout. Hide the interval between two endpoint accelerations. Score their midpoint on the later trace. This separate diagnostic uses the frozen fields directly, bypassing ring and tree routing. Values are pooled vector RMSE in m/s². Rows overlap within lives.

| Time on each side | Forward | Reverse | Average prediction | Mismatched reverse | Predict zero |
|---|---:|---:|---:|---:|---:|
| 20 ms | .06569 | .07661 | .05861 | .05636 | .06238 |
| 100 ms | .07046 | .06931 | .06105 | .06114 | .06093 |
| 260 ms | .05280 | .04587 | .03965 | .03869 | .03922 |
| 500 ms | .05006 | .04347 | .04002 | .04183 | .03925 |

Averaging beat either direction alone. At every depth a half-series shift or predicting zero did at least as well. Cancellation remains a plausible explanation. There is no demonstrated gain in useful recall or travel.

## Next seam

Keep the symmetric product and test a second oriented trace proportional to the difference between the two bounded residuals. Swapping sources should reverse only that trace. Compare straight, one reversed seam, two reversals and a physical side exchange. Preserve total capacity. Then give the same present after imagining different unrealized actions, flush pending trees, and ask for delayed recovery of both source and specific content. Include an experienced-only twin, matched sensory energy, a trace cut and restoration. Only a volumetric receiver that can use the distinction earns a memory claim.

## Reproduce from the repository root

    python -m pandora grow "Go ahead with the updated concepts of project horizon" --body Frankenbolt --test horizon --out horizon-fresh
    python -m pandora verify frankenbolt-horizon/present
    python frankenbolt-horizon/control.py
    python frankenbolt-horizon/source.py

The two control scripts read the saved lives. Fresh replay matched the stored traces. The midpoint checks reload the brain, routers and pending ring state while the simulator and measurement schedule continue. No hardware was connected.
