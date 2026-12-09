## 2026-12-09 19:41 — Plastic links for any shelf strip (wrapper)


Owner 19:39: plasticity "stacked at different levels of the movements and behaviors, not just at the central controller". Job 0 of the
revised plan (neurons/PLAN.md). `library/plastic_strip.py`: PlasticStrip(strip, rule, links='input'|'all'|mask, B) wraps a
density.DenseStrip or fieldpart.CloudStrip; W_eff = W (1 + tanh S), S per link per body written by plastic.Rule; part points' rate
(h+1)/2, field points' rate |h|; tiredness() gives per point the mean link factor.
Check (`python library/plastic_strip.py`, relay_avg_s3 chain of 4, fields random, 30 ticks, B 4): with eta ~ 0 the wrapper equals the strip
to 1.2e-7 at 1x (96 points, 322 plastic input links) and 2x (192 points, 1238 links).
Split agreed with the decision thread (18:39): it owns the meadow reflex (eye -> fear hold) and the chooser, importing the rule read-only;
this thread owns the rule, this wrapper, and the gait/leg and steering levels. Next: steering level (a steer part that stops following a
lure that never pays), then a leg cell whose drive tires with use.
