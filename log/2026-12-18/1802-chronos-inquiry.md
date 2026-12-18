# A small movement to check a doubtful sense

Prediction #335 from 56ac0f1e. L162 limits a probe to available senses.
L148 and #333 require noisy outage, matched substitution and a delay
control. Reuse the 700-site active body, guarded timing and a 175-site
Voice leaf as an exploratory motor pathway. I expect a small reverse
flex after a mismatch to help if the coupling can still carry the flex.
Compare no probes and the same contacts and impulse budget at unrelated
times. Also cut the return path. Count actions, correct replacements,
false reports, actual movement, timing and restart. Expect no reliable
distinction if all movements including tests are replaced. Simulation
only. Develop 11 then check #333 seeds and three fresh assemblies.

Development 11. Live 32/32 with large impulses intercepted and all
small ones passed, 0/32 under complete interception. Noisy loss gave
zero false reports instead of 11. A fixed replay shift of 137 ticks
had little chance to be timely. Before testing 601/607/613 and new
701/709/719 freeze a tougher control. Permute times within each half
preserving simultaneous groups, site and impulse count. Test ordinary
external taps and a link alternating between loss and substitution every
173 ticks. The selective intervention now uses absolute impulse size
only. No changes to the learner or readout.

## Results

Numbers below are for three fresh assemblies 701/709/719. Each cell
gives correct reports over actual replacements, then false reports.
For loss alone, only false reports are shown.

| Scenario | Live | No flex | Permuted times | Return disconnected |
|---|---:|---:|---:|---:|
| Noisy pickup failure |0|33|9|33|
| Large impulses intercepted |96/96 +0|33/96 +0|92/96 +0|33/96 +0|
| Every impulse intercepted |0/96 +0|33/96 +0|9/96 +0|33/96 +0|
| Switching |39/46 +1|23/46 +10|43/46 +1|23/46 +10|

Each of those four live conditions elicited 96 reverse flexes, one per
doubt. Neither healthy self motion nor independent taps on a healthy
link elicited any. The volume kept checking after repeated failures.
It has no learned stopping strategy. A withheld report is not proof of
an identified fault. The response indicates whether a negative impulse
returned through the pickup. Full interception also removes that answer.

On 601/607/613, disabling checks reproduced #333 motion commands through
tick 2303 and its noisy failure and replacement reports with the added
18 tick delay. Live reduced 31 false reports to zero and increased
31/96 to 96/96 on selective interception. Switching gave 41/46 with one
extra versus permuted 36/46 with six extras. The fresh reversal of this
ranking leaves optimal timing unresolved. Only one permutation per seed.
These are paired continuations, not independent samples for each impulse.

## Inspect one movement

In 701 under selective interception a push occurred at site zero at tick
171. A discrepancy reached the reader at 181. The small reverse flex at
183 returned a pickup sample of -0.151 at aligned processing tick 192.
The volume reported the replacement at 199. The displacement hash
differed from no exploration. The subsequent ordinary movement sequence
changed in four of six assemblies. Cutting only the influence of answers
on trust preserved exploratory impulses and the entire face motion
hash and removed the benefit.

## Mechanism and limits

The Mendel card adds a 175-site Voice leaf to the existing active
700-site field and elastic body. After 3000 practice ticks the reader
uses learned delays, expected pickup size and displacement predictions.
A candidate replacement or low pickup confidence following a push
excites the corresponding leaf input. A crossing one layer inward
drives a reverse impulse of 0.2 versus ordinary 1.0, with local
inhibition. No test schedule enters the live volume. Actual deformation
feeds back to the field. The reader receives only delayed sensory
frames and command copies. It learns the ordinary pickup scale, then
expects a signed reply at least half the scaled test impulse. The most
recent reply leaves a shared decaying positive or negative trace.
Reports wait 18 extra ticks, 28 total. A weak trace defers to the old
reader. These thresholds, wiring, uncertainty cue and decision rule
are supplied. Probe timing arises in the live circuit. No learned
curiosity objective, energy savings, hardware or promotion claimed.

For the first 1152 ticks of each continuation, loss leaves only noise.
Selective interception replaces each impulse of magnitude at least .5
with equal external input while smaller impulses pass. Full interception
also replaces the probes. The alternating case changes between loss
and selective interception every 173 ticks, potentially mid-check.
The second half restores the link. All arms get the same noise sequence
and reporting window. The offline permuted control preserves sites,
simultaneous groups and dose in each half. It can act before uncertainty.
The cut control replays the live flexes with reply influence disabled.
The recorded face magnitude includes pre-existing motion and cannot
measure work. Next compare policies that stop redundant checks and age
old answers under switching. Test an independent cue for full blockage.

## Reproduce

    python -B -m pandora.inquiry --held --out replay.json
    python -B -m unittest pandora.test_inquiry pandora.test_synchrony pandora.test_proprioception pandora.test_reafference pandora.test_embryo pandora.test_chronos pandora.test_chronos_score pandora.test_chronos_worlds

Compare parsed replay.json to fusion/inquiry/held.json. Without --held
the development seed is 11. The harness resumes after the first flex,
before feedback, and checks arrays and final state. A separate process
test isolates the leaf path. 31 tests and Pandora growth checks passed.
GPT assisted design and code. Execution was local.
