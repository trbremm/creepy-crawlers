## 2026-12-09 00:20 — Fruit fly landing school (loom cell) and gust school: design and predictions


Owner 12-09 00:17 ("Do that", to: landing school, then a school that tunes the wiring between parts for gusts). Follows log 2026-12-09 00:03.
(Written while the loom-cell seeds were starting; nothing had been scored yet.)

**Landing problem.** The fly cruises at ~0.25 m/s and passes through the fruit (eating within 2 cm counts). A fly should arrive slowly.

**School 2, the loom cell** (`fly/loomcell.py`): cell [F(loom), P, P]; field = each eye ring's mean brightness above the floor x 3 (a
near fruit is wide, so the ring brightens: 0.19 far, 0.40 at 5 cm, 0.72 at 2 cm). Output g = share of cruise speed to keep, a ramp from
1 at 6 cm to 0 at 1 cm, one tick late. Averaged links, density ½x-3x, 3 seeds, 3,000 steps.

**Compounding with shelf parts only:** g -> the shelf's number-to-angle cell (`nangle_avg3x_s2`) -> control arrow u at angle arccos g.
Two twist joins turn the eye's arrow by +phi and -phi (the second with the control mirrored) into one more arrow adder: R(+phi)v + R(-phi)v
= 2 g v. That scaled eye arrow feeds the lean adder (gain GE/2). The climb input (dip code) goes through one twist: x = g * eye-up.
So the new skill costs one small school; the scaling is geometry plus two shelf parts. Board: 6 adders, 1 loom, 1 number-to-angle.

**Score:** soft landings per 20 s = fruit reached with speed < 5 cm/s; also fruit eaten and mean speed at contact.
Arms: no brake (the 12-09 board); brake with exact g from the true distance and exact twists/sums; brake with trained parts (3 seeds; the
loom, adder and eye from the same seed, nangle s2) at 1x, 2x (and ½x, 3x).

**Predictions:** (1) loom cell RMSE <= 0.08 at 1x-3x in >= 2/3 seeds (the input change between 6 and 10 cm is small, so the top of the
ramp will be blurred); (2) no brake: almost no soft landings (contact at ~0.2 m/s); exact brake: most contacts soft (< 5 cm/s), fruit
eaten drops by 20-40% (slower final approach); (3) trained brake within 25% of exact brake's soft landings in 3/3 seeds at 1x.

**School 3 (after), gusts:** ES on the board's 8 wiring gains (log-scale steps), parts frozen, score = fruit - 2 x crashes under GUST 0.3,
training worlds distinct from the test worlds 500-509; prediction: crashes fall by half, fruit up, and the same gains do not hurt calm air.
