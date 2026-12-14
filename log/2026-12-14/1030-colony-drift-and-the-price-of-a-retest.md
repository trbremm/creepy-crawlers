## 2026-12-14 10:30 — Colony drift and the price of a retest


### Prediction before replay · #179

Can the socket decide when to retest a trusted provider after a silent change?
`python lookup.py colony retest provider` found the original probe debt and no ready
timer. Reuse Colony II's actual receiver, inquiry gate and price rule. L50 calls for a
best fixed control. The decision to reopen wire 0, the equal weighting of a switch
and its stationary twin, and the feedback clock are supplied by the experimenter.
The missing port would infer which wire is at risk and how often from experience.

First replay fresh.stale at 9918e92afaddff7f8563bf89f2b0f7c3e0ed37b5. Then keep both
passed observations, changing only the first reply's age from one tick to four.
With equal switch risk I expect the same failure. Following the exposed decisions
comparison in c012b4fc:ouroboros/METABOLISM.md, keep two forecasts of actual receiver
outputs (000 and 110) and change only when the first outcome arrives. At four per
wrong forecast and three per retest I expect paying to help only when both forecasts
precede feedback. An age-only rule tying across the crossed cases, or recovering
the switch with only wire 1 available before commitment, would change my mind.
Stop at this comparison. The cheapest rival always waits.

### Fixed-input lead

Run `python -m colony_drift.replay` with Python and Node at project root.
It first regenerates fresh.stale through graduation.cjs and checks exact agreement.
000 gave 1, 010 gave 0 and both passed. The old gate scored all eight rows zero.
Its switched board produced 01010101, missing 000 and 110.

[Twins](../../colony_drift/twins.cjs) holds the provider at 10 or switches it once
to 00 between those calls. Each eight-episode menu crosses both worlds, both ages
and both feedback schedules. Age is a timestamp label only. Each episode starts
with two common history calls costing six, excluded from incremental losses below.
Both jobs require predicting the **actual downstream bit**, even when the board is
wrong. This measures stale forecasts, not repair. The external judge executes the
current board for free and releases feedback after job one or after both. Override
is off, so the first output directly updates the wire 0 forecast once released.

| Open menu | Wrong forecasts / 16 | Retests | Charge | Charge + 4 per error |
| --- | ---: | ---: | ---: | ---: |
| Wait | 6 | 0 | 0 | 24 |
| Always | 0 | 8 | 24 | 24 |
| Only age 1 | 3 | 4 | 12 | 24 |
| Only age 4 | 3 | 4 | 12 | 24 |
| Only two exposed | 2 | 4 | 12 | 20 |

The four age policies exhaust deterministic choices given age alone. Always
already asks a perfectly revealing row. No single fixed purchase does better.
The winner spends six on stationary twins without benefit. On changed twins
it misses the first job twice when correction is immediate. With all eight
episodes stationary, waiting would be free. At switch probability p, break-even
price for a perfect test is 4p times the exposed count, here 2 or 4.
A supplied one-half prior makes the crossover possible. No hazard was estimated.

In the hidden menu every legal row has x unequal to y, hence wire 1. Both
providers return zero there even if the raw reply is visible. This holds until
job feedback arrives. All policies miss six. Waiting and the exposure rule
pay zero, forced always pays 24 and each age control pays 12. Giving every
control the same veto would tie waiting here. [Traces](../../colony_drift/evidence.json)
pair every choice, reply and forecast before and after the switch.

[Replay](../../colony_drift/replay.py) checks the original compiled board against
colony.consumer and lowers the existing price.cjs gate through colony.study
and basis.language, seven steps, all four inputs agree. Its enumerated output
table drives the purchase decision. The host supplies expensive and shared
flags, maps shared to two vulnerable forecasts, reopens the first wire,
filters the legal menu and uses the existing inquiry chooser. Colony.world
supplies XOR and the actual OR consumer. Colony.session bills one tick and
three units per paid test. Compiler work, local scans and storage are unpriced.

The comparison earned the expected distinction in one finite replay, about
four minutes including isolation and recording, seconds of CPU-light testing,
no paid service or token meter. Stop here. Following the manager's budget,
compare with waiting before extending. The next missing input is a risk
estimate when age and switch frequency actually covary. Fresh providers,
independent verification and learning remain open.
