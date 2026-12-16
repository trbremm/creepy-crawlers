## 2026-12-14 11:39 — Research card: Can a rolling simulated robot identify a stuck

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L199 Identifying both senders left 15/20 correct doors at fair odds but gained two at 3/5. **Do:** price changes to the next action against the best fixed response before buying a split. ([Door odds])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

Integrator brief (scoped follow-up): `RESEARCH: Can a rolling simulated robot identify a stuck speaker before the first wrong turn without privileged taps? Seek shortest public sequence exposing fault, compare parked/unparked, measured ticks and cold restart, feed verdict to a swap without touching live memory and compare healthy vs stuck on one fresh park schedule if feasible. Stop first witness with controls or exact blocker. No hardware/radio.` Signed codex:shadow-turn.

<!-- card -->
| # | kind | the owner's words |
|---|---|---|
| 1 | need | Can a rolling simulated robot identify a stuck speaker before the first wrong turn without privileged taps? |
| 2 | need | Seek shortest public sequence exposing fault |
| 3 | need | compare parked/unparked |
| 4 | need | measured ticks and cold restart |
| 5 | keep | feed verdict to a swap without touching live memory and compare healthy vs stuck on one fresh park schedule if feasible |
| 6 | stop | Stop first witness with controls or exact blocker |
| 7 | keep | No hardware/radio |
<!-- /card -->

Integrator assignment #194 · codex:shadow-turn · 7b8bdf59019a00e1f978a376c14943ad0a661f6f

**Reading.** Can one isolated challenge to a reset copy identify which of two compiled controllers needs a new speaker in time to keep the simulated path? The alternative is passive observation of one natural run. Start with passive runs as a control.

**Rivals.** The newest steering card at 1135 and the [rescue](1134-steering-rescue-after-the-first-missed-turn.md) predict public histories identical before the first bad pulse. The shelf robot in volumes/robot.py applies its high threshold to the current reading. L163 suggests testing the sign at birth. A reset on the right could therefore expose the fault on the very first push. L08 warns about delay. The latch may wait a tick or a brake could mask a push until the next beat. L71 warns a sign test alone cannot recover gain. Independent advice unavailable for this single-worker run.

**Prediction.** Run the original and faulty controllers on natural public traces first, expecting a tie before ticks 136 and 160. Freeze the speaker and change only a disposable copy's starting input from x=1 to x=2.5. Expect a negative immediate drive only from the healthy speaker on the right. Park that tick and resume at x=1. Predict a tie until tick 8. Also hold the reset experiment at x=1 to check that timing alone cannot expose the difference. A public difference before a bad drive or a high unparked tie would overturn the corresponding prediction.

**Transfer.** Start the real simulation at x=.32. Spend one parallel reset query and use only its public drive sign for the next-tick swap. Keep the live controller state. Compare restart on swap, no swap and healthy, including new park ticks 16, 40, 104 and 144. Score only after the trials. No radio. Stop after the shortest witness, controls and this transfer, by 11:58 CET. No paid services, training or external judges.

### The first public difference

Run **python -m shadow_turn** with Node 22. Compare [results](../../shadow_turn/results.json) with [the controller test](../../shadow_turn/experiment.mjs). First replayed the passive controls. Each healthy and stuck twin ran its own motion with 40 plant updates per command. The first public difference was always the push itself. Pre-command position differed one tick later. The same schedule was then replayed with a single disposable probe and with a restart.

| Parked ticks | First wrong drive | First differing input x | Wrong drives after in-place patch | Wrong drives after restart |
| --- | ---: | ---: | ---: | ---: |
| none | 136 | 137 | 0 | 99 |
| 8, 24, 80 | 160 | 161 | 0 | 96 |
| 16, 40, 104, 144 (new) | 168 | 169 | 0 | 95 |

**One question.** A disposable reset copy receives x in metres and the parking flag. Only commanded drive in m/s comes back. Starting at x=1 gave +0.72 in both arms. At x=2.5 the healthy adapted speaker gave −0.72 and the stuck zero gave +0.72 on the first step. Zero observations leave the two candidates tied, so one is minimal with a reset copy. Park the first step at 2.5 and return to 1. Both give zero through tick 7. The two opposite pushes arrive at tick 8. The brake hid the command while the memory retained the change. These are isolated input trials on a copy, with no plant motion or reading of hidden state.

**Installation.** Alongside live tick zero, run only the unparked right-hand question on a disposable copy. The external contract says drive left from beyond the high threshold at that first beat. A positive response requests installation at tick 1. The precomputed replacement changes one compiled instruction in the running schedule, keeping the stepper's own memory and clock. The restart control changes the same instruction but recreates the stepper. It adds a push at tick 1 on every schedule. The in-place swap matched all 1,200 commands, sampled x positions and velocities exactly. Healthy copies never requested a swap and matched on every tick too. Reference traces are read only in the scorer. The twin starts at the same .32 m on every schedule. Only the third parking sequence is fresh.

**What it costs.** Each query step costs 29 scheduled scalar operations, so the active question costs 29 and the parked witness takes nine steps or 261. Copying, compilation, the decision by sign and the spare are external and unpriced. The installer uses a known instruction address computed once from the two compiled alternatives. It performs no diagnosis. The observer never sees the program, heading or speaker output. We assumed a faithful copy and just two possible versions. Another fault could give the same sign. No hardware, radio, training or autonomous fault localization. L163 suggested testing the sign and L08 the delay.

One investigator ran and judged this comparison from 11:38 to 11:42 CET. The recorded result and the upstream steering rescue replayed exactly. No independent reader was available. Stop after the shortest witness and the new schedule. [Next question](1141-research-card-can-a-diagnostic-distinguish-a.md).

<!-- came back -->
**Came back.** Each clause of the card ([card](1139-research-card-can-a-rolling-simulated-robot.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Can a rolling simulated robot identify a stuck speaker before the first wrong turn without privileged taps? | The first public difference, passive table and right-side query |
| 2 | Seek shortest public sequence exposing fault | One question, tick 0 and zero observations |
| 3 | compare parked/unparked | One question, unparked tick 0 and parked tick 8 |
| 4 | measured ticks and cold restart | Installation, tick 1, and What it costs |
| 5 | feed verdict to a swap without touching live memory and compare healthy vs stuck on one fresh park schedule if feasible | Installation and table row 3, parks 16, 40, 104 and 144 |
| 6 | Stop first witness with controls or exact blocker | Shortest witness plus controls, last paragraph |
| 7 | No hardware/radio | What it costs and shadow_turn/experiment.mjs, simulated twin only |
<!-- /came back -->
