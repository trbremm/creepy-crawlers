## 2026-12-12 18:27 — Headroom scaling and a cautious regulator that lost to fixed settings


[Headroom prediction](1822-prediction-for-scaling-fear-by-headroom-before.md) · [Learning prediction](1823-prediction-for-a-history-dependent-meadow.md) · [Methods and scripts](../../decide/ATTENTION_GATES.md#can-recent-experience-improve-the-choice-of-baseline) · [Control results](../../decide/results/attention_gates/headroom/summary.json) · [Adaptive results](../../decide/results/attention_gates/adaptive/summary.json) · [Frozen weights](../../decide/results/attention_gates/adaptive/regulators.pt)

One frozen seed 29 transformer pair, two sensor boards. Live tests on fresh worlds. Intervals use 10000 paired world resamples keeping both boards and all training starts together. No inference across architectures.

Control. On 512 fixed inputs both original endpoints and the zero-fear baseline matched. In 512 live trials on 64 worlds, additive high baseline with plain response clipped on 22575 of 135672 live ticks. Headroom scaling clipped on zero of 136143. Food per run, additive to scaled, was 489/64 to 566/64 on board one and 652/64 to 709/64 on board two. Plain reference food totals were 574 and 654. Pooled gains were 1.05 food (95% interval 0.40 to 1.71) and 1.20 points (0.20 to 2.21). Scaling also changes unsaturated gain. Scaled beat plain by 0.80 points (-0.57 to 2.14), including a loss on board one. No evidence that clipping alone caused the earlier loss.

Regulator. 384 matched training pairs shared 20 seconds before the switch to low or high for 20 seconds. One pair died before the decision. Of the 383 remaining, low won 46, high won 28 and 309 tied. Training signal was sparse. Three starts 11, 29, 47. The networks saw fear and hunger histories only. The teacher for each pair was 1 if high won, 0 if low won and .5 for ties. All networks froze before live evaluation.

![Earlier inputs and points](../../decide/results/attention_gates/adaptive/memory.svg)

Same-current-input probe. Raising earlier fear from .01 to .30 at hunger .08 lowered the spatial share by .029, .028 and .004. At hunger .18 the same change increased it by .053, .051 and .026. The predicted monotonic relationship failed. Earlier hunger did not consistently lower caution. The last second was identical and the held controls stayed unchanged.

Live evaluation. 64 new worlds on each board, 9 policies per world, 1152 runs with the spider. All used midpoint for the first 20 seconds. Low, midpoint and high averaged 6.859, 7.930 and 6.719 points. Adaptive starts scored 6.891, 7.195 and 7.125. The same three networks with memory inputs fixed at the training mean scored 7.734, 7.359 and 7.539. Each adaptive start lost to its paired held control on both boards. The pooled difference was -0.474 (-1.096 to 0.138), with -2.48 seconds of life (-4.76 to -0.36). Adaptive minus fixed midpoint was -0.859 (-1.607 to -0.107). The adaptive policies ate 9.14 food on average versus 9.69 for midpoint. Of 1644 living adaptive decisions, 175 had higher recent hunger than the training maximum. The controllers were trained on endpoints and deployed as mixtures. These are possible explanations to separate.

Keep the fixed midpoint as the next experimental control. No shelf change. Next compare the same frozen prediction as an endpoint choice versus continuous mixing, with matched held controls. Twelve checks passed. The existing library/lib.py hold metadata file warning recurred.
