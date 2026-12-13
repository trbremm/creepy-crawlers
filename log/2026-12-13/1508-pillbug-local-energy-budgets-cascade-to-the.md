## 2026-12-13 15:08 — Pillbug local energy budgets cascade to the roll want: design and predictions

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L120 (you changed pillbug/budget-probe.mjs) A cost the want part cannot sense moves the reserve, not the choice: charged for climbing, the pillbug spent more reserve but rolled as much (walked share .16 -> .15, 9 trips); its
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner (13:59, relayed): "Energy budget should be local too (to each part) and cascade to the decision". Follows 10:07 ("rolling uphill should increase the effort accordingly ... see if it will change to crawling without us training that specifically") and 11:03 ("that needs a second order then, and inertia"). Builds on logs 11:08 and 12:06.

## Lookup
- L120 (fires on pillbug/*): a cost changes the choice only if a sense feeding the want carries its cause. This whole entry is a test of it: which signal, from which part, through which port.
- L03 (inputs at the schooled range): the strain/load signals enter the frozen want through its texture port, which was schooled on 0..1 gravel; loads are scaled to 0..1 (fraction of full push).
- L97 (slow drives on one cord): not used; each signal here has its own port.
- Nothing on the shelf for local budgets; the 11:08 port probe (rough ground under the feelers drops the want from .88 to ~0) is the untrained "don't roll here" input reused.

## Change (all opt-in, defaults unchanged; no part retrained)
- `docs/pillbug/sim.mjs`:
  - `budgets` option: the legs and the shell drive each work from a small local store (capacity in reserve units), refilled from the body reserve at a fixed rate; a store below `floor` limits that part's power.
  - `cascade` chooses what goes up to the frozen roll want:
    - `none`: the stores limit power only;
    - `fatigue`: every strain (1 - store) goes into the tiredness port;
    - `resist`: leg strain goes to tiredness, drive strain goes to the texture port;
    - `load`: the second-order sense goes to the texture port. It is the drive's push minus mass x measured acceleration minus drag, along the motion, as a fraction of full traction. On a slope it equals the uphill pull of gravity and does not vanish when the shell slows. It is kept as a leaky trace with time constant `loadTau`.
    - `legLoad`: the walking legs feed the same trace with their own lift (g x rise / distance / traction).
  - `legClimb`: legs pay m g h at the drive's joule rate (efficiency 1, a lower bound), so neither gait climbs for free.
  - New world `ramp`: one smooth climb (rise 0.10-0.22 m over 1.1 m by seed) to a plateau with the shelter.
  - `motorForce` is split out of `rollWatts` (same numbers).
- `pillbug/budget-probe.mjs`: the arms below, BOLT 4 s brain (implant intact), motor roll cost, legClimb on, 90 s cap.
- Constants (hand-set, declared): capacity legs .06, drive .2; refill legs .04/s, drive .15/s (about 1.5x each part's flat cruise draw: drive .11/s rolling at .65 m/s, legs .025/s); floor .1; loadTau 1 s (`memory` arm: 4 s).
- The joins into the want's ports are hand wiring: scaffolds, declared.

## Pilot (world seeds 1-3 x brains 1-3, density 16; these runs shaped the design)
- reserve (control): ramp walked share .14, up-slope walked share 0, 9/9 arrive; L120 holds again.
- none: the drive store dips to .23, nothing changes. With refill x.25-.5 the shell stalls on the ramp and never gives up (0/9 and 3/9 arrive, still rolling).
- fatigue: identical to reserve (the port means "tired -> roll").
- resist: a THROTTLE, not a switch. The want falls (.85 -> .66), the drive slows (speed .14 m/s), and the store sits at .88 where draw = refill. With a weak drive (refill x.25) the want parks at the shell's tipping point (~.6): 51 curl/uncurl switches, 0/9 arrive.
- load: switches on the climb, but the trace fades while walking, so the want comes back and the bug dithers: 31 switches on the ramp, 0/9. memory (tau 4 s): 34 switches, 0/9.
- shared (load + legLoad): switches once and crawls the climb (up-slope walked .71 on the ramp, .35 on the hills, 1 switch). Smooth and gravel are unchanged. But crawling up costs more: on the steepest ramps the reserve empties (3/9 arrive, in 19-24 s, against 9/9 rolling in 7 s).

## Predictions for the confirmation runs
Fresh ramp worlds 4-9 (rise .105-.216), board densities 8, 16, 32, 48, brains 1-3; plus capacity x.5 and x2.
1. reserve, none, fatigue: up-slope walked share 0 on every ramp trip (L120).
2. resist: no up-slope walking; trip time longer than reserve.
3. load (tau 1): more than 5 switches per ramp trip on average.
4. shared: up-slope walked share above .5 on at least 90% of ramp trips, at every density. Smooth and gravel rows equal the reserve control to two decimals. Arrival falls with rise: full arrival only for rises up to about .16.
5. Capacity x.5 and x2 change shared's up-slope share by less than .1. The load signal does not depend on the stores.

Would change my mind:
- shared switching on smooth ground;
- resist producing a clean single switch on fresh worlds;
- density moving the switch, since the shell tipping point is a frozen-cell property.

## Results (fresh ramp worlds 4-9 x brains 1-3 = 18 trips per row; board densities 8/16/32/48; `node pillbug/budget-probe.mjs`, files `pillbug/results/budget-*-20261213.json`)
Ramp, density 16 (other densities below and in the files):
| arm | arrived | trip s (90 cap) | walked share | up-slope walked share | switches/trip |
|---|---|---|---|---|---|
| reserve (control) | 18/18 | 7.0 | .14 | 0 | 1 |
| none (stores, no cascade) | 18/18 | 7.1 | .15 | 0 | 1 |
| fatigue | 18/18 | 7.0 | .15 | 0 | 1 |
| resist (store strain -> texture port) | 15/18 | 21.2 | .14 | 0 | 1 |
| load (drive only, tau 1 s) | 3/18 | 78.5 | .05 | .03 | 25.8 |
| memory (drive only, tau 4 s) | 9/18 | 52.4 | .14 | .06 | 21.4 |
| shared (drive + legs) | 8/18 | 59.4 | .33 | .44 (.01-.74) | 7.4 |

Shared, per world (density 16): up-slope walked share and arrivals by rise:
- rise .105-.111 (w4, w5): .01, 15-17 switches, 3/6 arrive.
- rise .153 (w6): .45, 9 switches, 2/3.
- rise .171 (w9): .69, 1 switch, 3/3.
- rise .207-.216 (w7, w8): .73, 1 switch, 0/6: the reserve empties on foot.
- Other densities, shared on the ramp:
  - 8: 9/18 arrive, up-slope .48, 5.6 switches; its gentle worlds walk part of the climb (.37-.38).
  - 32: 6/18, .40, 9.6 switches. 48: 7/18, .40, 9.7 switches.
  - At 32 and 48, the rise .171 world (w9) moves into the dithering group (.47, 10 switches, 2/3).
  - The controls (reserve, resist) are identical at every density; load and memory alone dither at every density (26-36 and 8-21 switches).

Controls:
- Smooth and gravel crossing: shared equals reserve on all 18 trips each (walked .15 / .49; arrivals, times and lowest reserve equal to two decimals).
- Hills (18 trips): shared walks .28-.32 of the up-slope, 16-18/18 arrive, 24-32 s against 12 s rolling.

Sweeps on shared (ramp, density 16):
- Store capacity x.5 and x2: identical behaviour (only the store minima move). The stores play no part in the switch; the load sense does it all.
- Refill x.25 (weak drive): none 6/18 arrive (stalls rolling on the climb, never gives up), resist 6/18, shared 8/18. Shared wins on the mid ramps (w6 3/3 vs 0, w9 2/3 vs 0) and loses on the gentle ones.
- Refill x.5: none 12/18, resist 9/18, shared 7/18.

## Against the predictions
1. ✓ reserve, none and fatigue never walk up a slope (0 of 54 ramp trips each across densities).
2. ✓ resist never walks up a slope; trips take 3x longer, 15/18 arrive. It is a throttle: the want falls only until the drive's draw matches its refill.
3. ✓ load alone dithers: 26-36 switches per ramp trip.
4. ✗ partly. Shared walks more than half the climb only on the steeper half of the worlds (rise .17 or more at densities 16-48). On gentle ramps the load puts the want at the shell reflex's tipping point (~.55-.65): it curls and uncurls without ever walking. Smooth and gravel are unchanged ✓. Arrival did not follow "up to .16 arrives": the steepest climbs fail on foot, gentle ones fail by dithering.
5. ✓ capacity x.5/x2 changes nothing.
- ✗ for "density moves nothing": the steep (rise .2+) and gentle (.11) worlds behave the same at every density, but the boundary between switching and dithering moves. The rise .171 world switches cleanly at 16 and dithers at 32 and 48; at 8 the gentle worlds walk part of the climb. The tipping point is a property of the frozen cells and shifts with their sampling.

## What it says (cognition, not tuning)
- **A part's empty store is not a reason to change gait.**
  - Passed up as tiredness, it says "roll more" (the trained meaning).
  - Passed up as resistance, it closes a loop: lower want, slower drive, less draw, strain relieved. The creature slows to what the part can sustain. That is a regulator, not a choice.
- **What switches the gait is a second-order sense:** push minus the push spent on its own inertia. Slowing down does not make it go away. With it, the frozen want chose to crawl uphill untrained, through a port schooled on gravel.
- **A choice holds only if its cause is still sensed after the switch.** When only the shell feels the load, the load stops the moment the bug uncurls, and it re-curls (25+ switches). When the legs feel the same pull, the bug walks the climb with one switch.
- **A mid-sized cue lands on the frozen shell reflex's tipping point, and nothing commits.**
  - Same story as the chooser ring (log 01:01: it keeps its pick only once it leaves the supercritical regime).
  - Decisions need hysteresis, and nothing on this board supplies it.
- **The transferred meaning misfires.** On gravel, walking escapes the cost. On a slope both gaits pay the lift, and walking also costs 2x per metre. Crawling uphill emptied the reserve on the steepest ramps (0/6 against 6/6 rolling).
  - To choose a gait well, a creature must sense whether the other gait escapes the cause: comparative sensing, not "this hurts".
  - It pays only when the shell drive is too weak to carry the climb (refill x.25: 8 vs 6 of 18).

## Toy
- `docs/pillbug/`: new Ramp arena and a "Load sense" control (Off / Shell / Shell + legs) with a readout of felt load and the two stores.
- Default Off keeps the toy as it was. The toy's ramp (seed 12, rise .145) shows the dithering case.
- Offline bundle rebuilt (`python pillbug/build.py --offline`).
- All existing pillbug probes pass unchanged: probe, energy, terrain, gap, implant, agency.

## Next
- A commitment element between want and shell (the chooser ring's hysteresis, or a plastic link that tires the losing posture) for mid-sized cues.
- A comparative cue: legs' load vs shell's load per metre, so the creature crawls only where crawling escapes the cost.
