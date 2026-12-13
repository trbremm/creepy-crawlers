## 2026-12-13 11:08 — Pillbug pays to roll uphill: does it switch to crawling untrained


Owner (11:07): "rolling uphill should increase the effort accordingly. I want to see if it will change to crawling without us training that specifically."

## Design
- `docs/pillbug/sim.mjs`: the rolling shell pays for height gained, `ENERGY.climb` per metre of rise (no refund downhill), on top of the flat `roll` cost per metre. Walking stays as before (it already costs 2x per metre). Nothing retrained; the frozen roll want, shell and drive parts are unchanged.
- Lookup (`python lookup.py pillbug roll energy slope`): no lesson; log 12-12 14:04 (pays to curl, saves on a long roll) is the cost model this extends.

## What the frozen want part already says (probe, 3 seeds)
`board.roll(scent .3, need .8, fatigue f, rough 0, contact 0)` for f = 0, .2, .4, .6, .8, 1:
seed 1: .79 .83 .86 .90 .92 .95; seed 2: .80 .84 .87 .90 .93 .95; seed 3: .81 .85 .89 .92 .95 .98.
The school taught "tired -> roll more" (rolling is cheaper per metre on flat ground). Slope is not an input.

## Prediction
The bug will NOT choose to crawl uphill: the extra cost lowers the reserve, fatigue rises, and the want to roll goes UP. The only way it stops rolling is the reserve reaching zero (motor power fades, the shell stalls). Would change my mind: any roll -> walk switch on a climb with reserve above zero.

## Result (node probe, BOLT 4 s brain, far shelter, 3 world seeds x 3 brain seeds = 9 trips per row, 90 s cap)
| ground | climb cost | arrived | trip s | lowest reserve | walked share of distance | reserve spent rolling |
|---|---|---|---|---|---|---|
| hills | 0 | 9/9 | 11-13 | .49-.51 | .16 | .21 |
| hills | 1.2 (new default) | 9/9 | 11-13 | .35-.40 | .16 | .34 |
| hills | 4 | 9/9 | 11-12 | .04-.13 | .15 | .65 |
| hillside | 0 | 9/9 | 18-35 | .20-.37 | .41 | .16 |
| hillside | 1.2 | 9/9 | 19-33 | .16-.33 | .39 | .21 |
| hillside | 4 | 8/9 | 19-24 | .09-.59 | .37 | .31 |

Prediction held: paying for the climb drains the reserve (by 0.13 on the hills at 1.2, 0.43 at 4) but the bug keeps rolling just as much (walked share .16 -> .16 -> .15). It never chooses to crawl because of the slope. The frozen want part cannot see slope, and its fatigue input pushes the other way (tired -> roll more).

## What could make it switch without new training (not done, owner's call)
Same probe on the want part: rough ground under the feelers drops the roll want from .88-.91 to .00-.06 (3 seeds); contact alone to .20-.26. So the bug already has an untrained "don't roll here" input; it is wired to gravel, not to slope. Routing "the ground ahead rises" into that port would be a hand-made wiring choice (a scaffold), to be declared as such. Also seen: the shell reflex stays closed once rolling (shell .66-.87 for wants .3-.9), so a lower want may not uncurl a rolling bug; that would be the next thing to check.

## Probes after the change
`pillbug/implant-probe.mjs` failed its "arrives within 30 s" check on the hillside: seed 3 (intact/cut/extended) now arrives at 33.2 s (was 27.1 s) because the climb costs reserve and a weaker motor rolls slower. The bar for the hillside task is now 40 s, with a comment; all other bars are unchanged. energy, terrain, gap, scent, agency and probe.mjs pass unchanged.
