## 2026-12-09 22:01 — Choice dial at half density: energy kit and heat


Thread "Analyze energy balance in assembled creatures", round 2 job 2 (person 20:59 "Move forward with energy"; coordinator: the dial's ½x head death).
The choice dial (decide/dial.py, PR 98) is a twoway_s* relay ring of 12 slices carrying a half-ring head. At ½x some heads die
(decide/results/dial_bench.json: alive_end s1 .94/.94, s2 .38/1.0, s3 .81/.88 of 16 dials; 1x-3x all 1.0).

Design (energy/dial.py, renamed energy/dial_energy.py on 12-12; nothing trained):
1. Kit on the ring: Jacobian rho of the forward step at visited head states (energy.jacobian), saturation share, mean |h|,
   points per slice, head length after each tick. Rings: 3 parts x m .5/1/2/3 x 6 cloud seeds (½x) / 2 (others).
2. Walk test: 32 dials, 1000 random +-1 ticks (the dial moves only by ticks), alive = head length > .3; where (which slice) heads die.
3. Heat: links x k (fw.W and bw.W), k .7-1.5, at ½x; walk test + decide bench (tracking). Then a no-teacher rule for k per instance
   from the ring's own state (e.g. match the 1x held head length / rho of the same part), judged on fresh cloud seeds 100+.

Predictions: ½x ring runs COLD for the head (head length shrinks per tick on sparse slices; rho of the relay step lower) rather than hot,
because a half-ring domain needs the front to regrow each tick; deaths happen at slices with few or lopsided points. A link scale k ~1.2-1.4
will keep heads alive at ½x but blur fronts (tracking worse) and may latch (rho >= 1) at 1x. If deaths are angle-lopsidedness (port
ring tilt, as density-fields found), no scalar k fixes it, and even rings (fieldpart) would be the fix.

## Results (12-09 22:05-22:15; written up 12-12, work paused by a usage limit)

Kit (energy/results/dial_kit.json; 3 parts x 6 clouds at ½x, 2 clouds at 1x-3x):
- The ½x ring is NOT hot: rho of the forward step .78-.89 (1x .81-.91), saturated points 1-6% (1x 1%). Prediction "cold head" partly right:
  a clean head shrinks faster per tick at ½x in some clouds (after 24 ticks .58-1.40 vs 1x .99-1.28); slices are lopsided (tilt mean .25-.47, max up to .93).
- Random +-1 walk (32 dials, 1000 ticks) is much harder than the decide bench: ½x heads die in all 18 rings (alive 0-.56), and twoway_s3
  also dies at 2x-3x (alive .16-.91). 1x: all alive.
Heat sweep (energy/results/dial_heat_s*.json; links x k, 3 parts x 4 clouds at ½x, 2 at 1x):
- 1x sits just above a cold cliff: k .8 kills every head, s2 dies already at k .9; k >= 1.35 starts losing heads in the walk (hot).
- ½x decide bench (directed travel): heads alive at k 1.0 in 5/12 rings fully (.31-1.0), at k 1.2 in 11/12 (.94-1.0), tracking unchanged (right 1.00).
  The random walk stays bad at any k (<= .56).
No-teacher rule for k (decide/dial.py head_k, DHEAT=sleep): (a) match the 1x held head length -> picks k 1.0-1.1 (too small);
(b) probe heads moved in random runs, smallest k that reaches 90% of 1x length -> never reached, falls to the grid end. The self-probe does not
predict bench survival: FAILED. A fixed k 1.2 at ½x helps but is a hand rule.
Reading: like the calibration thread's oracle sweep, ½x head death is not a gain problem; it is the lopsided ½x cloud (density-fields root cause).
Not yet run: even-half subsample of the twoway part, and a dial from the field relay (frelay_L1H3, G negated) - script /tmp only, crashed on a
path clash (energy/dial.py shadows decide/dial.py as module 'dial'). Meadow test at ½x with DHEAT not run.

## Correction 12-12
The "lopsided ½x cloud" reading above did not replicate: on 18 fresh rings slice tilt does not rank survival (zeta line, LOG 2026-12-12 21:37).
The even-half and field-relay tests were run 12-12: LOG 2026-12-12 22:55 (evenness helps 2 of 3 parts, field dials are density-flat but weak on reversals).
