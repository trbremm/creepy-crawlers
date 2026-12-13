## 2026-12-13 11:26 — Elastic links rescue the leg at half density; specialist exchange on classifying parts

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L57 Below 1x a field part behaves like its sample: 8 points per ring sit wider apart than the narrowest link bump, so each placement is a different part. Arc links (each point stands for its arc) rest
  lesson L26 The field leg's ½x loss sits inside the leg's own slices, not its connections, and starts anywhere below 1x (¾x = ½x). **Do:** fix the part's interior, not the port. ([density curve], [debt item])
  lesson L44 Below 1x a field part behaves like its sample, not its field: each ½x leg cloud is a different leg all day, and turning its 8 points alone moves the bug from 4 to 14 food (1x: 11-12 at every turn)
  reflex L09 (you changed library/school.py) Exact-rule controls inside the board show which skill is missing before any school is run (exact leak 17.2 vs exact delay 13.7 food). **Do:** put the ideal version of each candidat
  reflex L10 (you changed library/school.py) When an experiment surprises you, the next job is often already on the shelf or is a smaller operation another creature needs. **Do:** run `python lookup.py` on the operation, not 
  reflex L19 (you changed library/school.py) The seed picks the solution: 3 of 9 twist-tree seeds fall into one failing family visible by step 1,000. **Do:** screen seeds early and report failures by family. ([SCHOOLS 9])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Follows [1104](1104-arc-link-schools-and-elastic-links-design-and.md). Owner 11:20: "Should we classify volumes by linear/non linear after the plasticity good results?", then 11:22: "Yes that's what I want. Act as a specialist coordinator". Raw: `library/results/bug_density/*arm-settle-*`, `*leg_field_arc_*`.

**Results (leg_field_half2_s3 unless named; bug food at ½x, A / C, worlds 500000+, 10 each; 1x cloud 11.6 / 11.0, untreated ½x 5.3 / 5.9).**

| ½x treatment (`bug_density.py LEGARM=`) | free numbers per cloud | food A / C |
|---|---|---|
| none | 0 | 5.3 / 5.9 |
| `settle-rowsum`: each point's links scaled so its row sum equals the 1x cloud's at the nearest angle (no fit) | 0 (geometry) | 5.7 / 6.0 |
| `settle-global`: one gain fitted offline to the part's own 1x outputs | 1 | 5.3 / 6.4 |
| `settle-point`: one gain per receiving point, fitted the same way | ~80 | **9.6 / 10.2** |
| `settle-link`: one factor per link | ~thousands | 8.8 / 10.6 |
| `quad`: arc links (no fit) | 0 (geometry) | 11.1 / 10.6 |

The fit replays 16 recorded teacher-driven leg input sequences (seed 777), 150 Adam steps, target = the same part at 1x without jitter (its own schooled self, no task). The test is food in the bug on worlds the fit never saw. Replay error vs a 12x cloud on 3 clouds: none .238/.142/.142, global .166/.142/.144, rowsum .205/.123/.172, per point .098/.096/.100. Fitted per-point gains vs the row-sum ratio: r = 0.11, 0.81, -0.04. Prediction in 1104 was "per point only partly": wrong, per point does as well as per link.

**Arc-link schools (`ARC=1`, 3 seeds from scratch, STEPS 3000 ROUNDS 4 LEG_BEST 1).** Straight walk 6.3 / 11.3 / 12.0 m (teacher 19.8; point-link schools from scratch were as weak). In the bug (arc links at run time, Q auto): arc_s2 ½x 7.0 / 6.6, 1x 6.6 / 6.7 (flat but low); arc_s3 ½x 2.3 / 2.0, 1x 9.4 / 9.6. Growing from half2_s3 under arc links broke the walk (2.6 m). So schooling with arc links did not by itself make a leg placement-proof (1 of 2 testable seeds flat). Parts leg_field_arc_s1..3, leg_field_arc_init_s4 saved not ready.

**Specialist exchange (SPECIALIST_COORDINATOR.md; two advisers, the domain one blind).**
- Domain (neural fields / quadrature), first reading: E1 each receiver's row-sum quadrature error (predicted analytic row-sum gain recovers most; fitted gains correlate > 0.8 with it); E2 a near-critical leg amplifying a loop-gain error (predicted one global gain rescues). Warned that a saturation fraction likely points the wrong way (saturated units are insensitive to gain).
- Project, first reading: the 12-09 calibrations (`log/2026-12-09/0823`) found degree (row-sum) and spectral normalisation worse than averaging off 1x and one scalar no rescue at ½x; so prefer "how a part responds to settling" over linearity; compute a linearity index L on driven states only as a candidate cause.
- First divergence tested: does a 0- or 1-parameter correction rescue? No (table). Domain abandoned E1 and the global form of E2 by its own bar; project noted 0823's "½x is not a gain problem" holds for one scalar, not for per-point gains.
- Narrowest claim (both): for this leg, ½x lost a per-point, cloud-specific gain that cannot be predicted from row sums, not information; one part, 2 bugs x 10 worlds, 3 clouds for replay.
- Remaining disagreement on the owner's question. Domain: classify by **bandwidth** (the highest ring harmonic a part depends on vs the sampling limit at its lowest density); the per-point gains probably repair the first-harmonic (arrow) projection that sparse sampling distorts; deciding measurement: an analytic harmonic-1 gain (no fit) per cloud. Project: classify by **settle rank** (the smallest step on the ladder 0 / 1 / N / links that brings back the part's own 1x behaviour), with linearity L and bandwidth as predictors to test. Both: "linear vs nonlinear" is not yet a useful axis; nothing has tested it.

**Next (the comparison both endorse).** Shelf-wide ladder on the 0823 set (relay_avg, wave_body_avg, sum_avg s1-3), field legs, field relay, angle, and the dial heads (L28) as a predicted failure; predictors (L on driven states, bandwidth, the analytic harmonic-1 gain) computed before results; fit inputs disjoint from test; scores on each part's own bar; controls: gains fitted to shuffled targets, and a read-out-only fit with the same parameter count.
