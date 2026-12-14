## 2026-12-14 10:46 — Nursery refit after a frozen trial

Assigned question from #182: `RESEARCH: Can a tested shadow inherit the observations spent testing it?` Signed codex:refit.

<!-- card -->
| # | kind | the owner's words |
|---|---|---|
| 1 | need | Can a tested shadow inherit the observations spent testing it? |
<!-- /card -->

### Prediction before running

I take inheritance to mean fitting a replacement lag packet on the 16 trial pairs, then asking whether it still deserves activation. An alternative is to update the live candidate without a new test. That would require a change to the gate and is outside this comparison.

* The [09:10 entry](0910-frankenbolt-nursery.md) finds a mixed history leaves a 4-5 lux calibration error. More delayed pairs could dilute it.
* `python lookup.py nursery shadow` found no matching shelf job. The existing nursery clock repeats every four steps. Phase alone could explain an apparent gain if reoffering changes the scoring window. Match every frame and keep delay on in all forks.
* The supervisor's stale-data objection predicts a reversal if the lamp regains its slope. A detector for such changes is untested.

Start like nursery.probe through age 48. Cross delayed slopes 1 and 0 during ages 49-64 with both slopes from 65. For seeds 1821-1823, first check that a reoffered frozen packet cannot activate immediately. Vary only the supplied memory, updating with life.learn on ages 49-64 or leaving it untouched. Reserve 65-68 for gate replay and 69-76 for fresh trial. I predict lower mean absolute error in both steady settings and higher error on returning from flat to sloped. A steady loss or no reversal would challenge this. Stop after these paired cases or a missing port. No fresh reader or subdelegation. One researcher designs and evaluates this comparison.

### The same packet can pass one test and fail the other

Start from 6bff44e07837aea716127563f94cd6d4225cf150 with [compare.py](../../nursery_refit/compare.py). Run `python -m nursery_refit.compare` to recreate [results.json](../../nursery_refit/results.json). The card tool came from 18ca3dc8. The nursery code is unchanged.

Mean absolute error in lux at ages 69-76. Passes count successful activations out of three seeds per arm. The direction of each difference held for every seed.

| Slope 49-64 | Slope 65-76 | Frozen | Refit | Frozen passes | Refit passes |
|---|---|---:|---:|---:|---:|
| 1 | 1 | 5.0100 | 3.7509 | 3 | 3 |
| 0 | 0 | 16.3802 | 12.5501 | 0 | 0 |
| 0 | 1 | 5.0100 | 8.8400 | 3 | 0 |
| 1 | 0 | 16.3802 | 17.6392 | 0 | 0 |

All six distinct original trials qualified at age 64. Each was repeated for both continuations. All 24 early attempts to activate a replacement were refused. All 24 final journals replayed. At seed 1821, flat to slope, the refit beat the frozen incumbent 8.895 to 16.030 on the fresh trial but lost replay 10.247 to 10.244. The unchanged candidate passed both tests. On steady flat, even the better candidate lost both tests. Keep the original gate and preserve the frozen packet as a fallback proposal. An automatic refit would discard useful information at these changes.

### Who did the work

The simulated alternating drive changes the next light reading. Forecasts have no control over movement. This is a paired forecast comparison inside the simulator, with identical active state and non-trial frame fields checked across each pair. The three seeds vary sensor noise on one trajectory. Delay starts at 25 and remains on. Changing the slope at 65 also introduces a light transition into replay. No separate attribution to that transient, no hardware or post-activation behavior claim.

The experimenter selected the lag contract, kept the packet and 16 pairs, retired the candidate, switched the lamp, forked the checkpoint and reoffered each memory. The refit alone adds 16 running-mean updates indexed by the prior command. Both arms spend 12 more simulated ticks (9.6 seconds) beyond original eligibility, including four unseen replay pairs and eight new trial pairs. The discarded trial contributes only training pairs to the replacement. The ordinary gate compares against a refitted signed baseline on replay and a snapshot of the incumbent on fresh steps. No self-directed refit or new runtime port. Stopped after 12 paired cases, roughly five minutes including isolation and one CPU run of about 80 seconds. No independent say-back available.

Next card for a separate experiment, left unstarted

`python research.py start "If the slope returns, does shifting replay past the first delayed light transition restore refit eligibility?" --by codex:refit`

<!-- came back -->
**Came back.** Each clause of the card ([card](1046-nursery-refit-after-a-frozen-trial.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Can a tested shadow inherit the observations spent testing it? | compare.py compare(), ages 49-76 and the four rows above |
<!-- /came back -->
