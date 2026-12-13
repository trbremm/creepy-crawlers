## 2026-12-13 12:06 — Pillbug rolls on BOLT's motor bill: mass, momentum and motor work


Owner (12:03): "that needs a second order then, and inertia. We have been approximating that instead." and "Bolt should be related to this". Follows log 11:08 (flat per-height climb charge).

## Change
- `docs/pillbug/sim.mjs`: `rollCost: 'motor'` charges the electrical work of the shell's two drive motors, from BOLT's own motor model (`docs/bolt/recall/motor-energy.js`: 3.8 V, 4.5 ohm winding, 2.4 V per m/s back-EMF, no regeneration). Each twin tick: the force the motors ask of the 0.19 kg ball (the twin's motor term before gravity, traction-limited) -> per-motor current F/2k -> power I^2 R + F.v/2. Gravity and momentum come from the existing spatial twin (5/7 g along the slope), so a downhill run carries speed into the next rise. Joules -> reserve: `ENERGY.rollJoule` = 1.54, calibrated on 9 smooth trips so flat rolling costs what the old flat rate did (0.062 J/m <-> 0.095 reserve/m). The 11:08 per-height `climb` term is gone.
- Library default stays `rollCost: 'flat'` so every recorded probe keeps its old cost model (energy, terrain, gap and probe.mjs encode it and fail under 'motor'); the toy uses 'motor'. The implant-probe hillside bar is back to 30 s.
- Toy readout: rolling motor work (mJ) and height climbed.
- Lookup: BOLT motor-energy log 12-12 14:21/14:26 and pool item "BOLT learned pace cuts drive energy"; reused the motor model, not the pace part.

## Result (BOLT 4 s brain, far shelter, 3 worlds x 3 brains = 9 trips per row)
| ground | cost | arrived | lowest reserve | walked share | reserve spent rolling | J/m rolled |
|---|---|---|---|---|---|---|
| smooth | flat / motor | 9/9 / 9/9 | .55 / .55-.56 | .15 / .15 | .179 / .179 | .062 |
| gravel crossing | flat / motor | 9/9 / 9/9 | .43-.44 / .32-.36 | .49 / .49 | .108 / .197 | .112 |
| hills | flat / motor | 9/9 / 9/9 | .49-.51 / .29-.35 | .16 / .15 | .214 / .395 | .113 |
| hillside | flat / motor | 9/9 / 9/9 | .20-.37 / .01-.23 | .41 / .40 | .163 / .323 | .122 |
On the hills 0.225 J of the 0.257 J motor work (88%) is spent on rising ground. Behaviour does not change: walked share .15-.16 either way. Same reason as 11:08: the roll want has no slope, speed-loss or effort input, and fatigue raises it.

## Odd
`pillbug/gap-probe.mjs` with 'motor' as the library default failed "body must not overlap a stone"; a direct check of 12 gap runs (4 apertures x 3 fixtures, implant brain) shows no overlap under either cost. Not chased; debt item opened.

## Next (second order as a sense)
The twin already reports acceleration. "Pushing hard but slowing down" is the second-order cue that the ground fights back. BOLT's effort eye (`sphero/effort-eye.py`) is the shelf candidate to read it; feeding it into the want port would be the untrained test.
