## 2026-12-12 20:06 — Fly vision ladder: efference copy forward and inverse cells, design and predictions


Thread "Build fly-style vision from simple schools" (person 12-09 21:09-21:11; plan `vision/PLAN_flyvision.md`). The person's design core: the
signals must steer the insect, with cause and consequence; "causing needs a two way route: you see what you cause and you use what you see
to try to cause the same pattern". That is a forward and inverse model pair with an efference copy.

**The first uncertain link.** The shelf already has the bottom two rungs of a fly eye: the lamina (change per column, `glam_s2`) and the
medulla (wide-field turning, `gmed_port_s*_c13`), ~0.9 direction right at 2x (LOG 12-08 17:27). Nothing yet lets the animal tell its own
turning from the world's: when it turns, the eye reports flow exactly as if the world turned. A reflex that steadies the view would then
fight every voluntary turn. So the next link is the efference copy.

**Principle.** The animal knows what it just commanded, so "what will I see because of my own move?" can be schooled by babbling, with the
frozen eye as the only teacher (no simulator truth). The inverse ("how should I move to see that?") is schooled through the frozen forward
cell alone (distal teacher), so the two teach each other in order.

**World** (`vision/drum.py`). A bug in a textured drum, eye ring N = 12, the frozen shelf stack. Own turn rate w follows command u with a lag
(w += (0.4 u - w) / 3); the drum may turn by itself at d; scene slide v = d - w. Probe (`results/drum_probe.json`, 4 eyes x 3 densities):
the eye reports self turns with gain 0.47-0.68 and a lag of 3-5 ticks.

**Cells** (`vision/efference.py`). Standard port: [F, P, P, P, P], input (0.8 u, 0) in the field slice, output = arrow x of slice 4.
Warm start from the shelf relay `relay_avg_s3` (a delay line: the forward model is mostly "the same command, later, scaled").
Density-averaged links, new density per batch (0.5, 0.75, 1, 2, 3x, jitter 0.05). 1,500 steps, batch 32, 120 ticks.
- FORWARD F: babbling commands in a still drum (eye s1 at densities 1, 2, 3; 1,536 recorded sequences); target = the eye's number.
- INVERSE G: wanted self-flow s (cord.line steps and ramps) -> command; loss F(G(s)) = s 6 ticks late, through the frozen F only.
- Scaffold reference for F: the best 16-tap linear filter from commands to the eye number (least squares on the same pool).

**Tests** (fresh drums and textures, never trained): eye s1 at 1, 2, 3x and the other eye seeds s5, s7 at 2x; cells at 0.5, 1, 2, 3x.
(1) corr(F(u), eye) in a still drum. (2) Babbling plus a drum turning by itself (60% of drums, up to 0.3 per tick): the residual
r = eye - F(u) against the world's turn d (best lag) and against the own turn w. Smoke test with an untrained F: raw eye vs world
0.45-0.51, raw vs own turn 0.59-0.70; FIR reference residual vs world 0.64-0.70, vs own turn -0.12 to 0.13.
(3) G in the real drum: the eye's number while the bug turns by G(s), against s; and "mimic": s = a flow pattern the eye recorded while the
drum turned by itself, which the bug must reproduce by turning in a still drum.

**Predictions.**
- F learns 3 of 3 seeds: corr with the eye 0.70-0.80 at 1-3x (the eye is noisy; the FIR reference gets 0.74-0.84), within 0.05 of the
  FIR. At 0.5x a drop to 0.5-0.7 (cells weaker at half density). Residual vs world 0.60-0.70 (raw 0.45-0.51); own-turn leak |corr| < 0.15.
- F transfers to eyes s5 and s7 at 2x within 0.05 (similar gains), though s7's gain is lower.
- G: 2 of 3 seeds reproduce the wanted flow with corr >= 0.7 in the real drum; mimic a bit lower (recorded patterns are noisier).
- Would change my mind: if F learns only the mean (corr < 0.5) the relay warm start is the wrong seed and the cell needs a different start;
  if the residual still tracks the own turn (|corr| > 0.3), the efference copy does not cancel and the board below is moot.

**Then the board** (only if F and G pass): optomotor reflex u = c + k G(-r) in a turning drum, with and without F (von Holst's test:
without the copy the reflex fights voluntary turns c), and the eye mirrored (the inverted-head fly: positive feedback, spinning).
