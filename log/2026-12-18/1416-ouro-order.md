# Does a learned event relation survive new rhythms?

Lab 317 at c3a28a09. Owner requests a task force joining the self-timed
river with error-grown tissue. Prior 1402 found a reversal advantage
that failed with irregular gaps. Prior 1332 showed clean four-symbol
transmission with eight frames. L233 suggests refitting timing controls.
Pandora ask river supplied the stream source. Oppenheimer's broad brief
was less relevant than these two original logs.

Blind adviser proposed crossing cues with independent pauses. Project
adviser proposed A/B, then C/D, then repeat or invert, and warned
about supplying the event clock. On exchange: require opposite forecasts
when flipping only A/B for each gap combination, and clamp arrival times
to remove symbol lag. Predict event-triggered delay lines transfer where
tick delays fail. Withhold the third impulse entirely until prediction.
Count all trials and require a four-way choice, including misses.
Test extending to an extra distractor before claiming abstraction.

## Interface and prediction

Use `python -B -m ouroboros.order` with NumPy and Node 22.17,
and Turing's 7a18d9cd available in local Git as for
[the river](1314-ouro-seams.md). Compare parsed order.jsonl.
The [launcher](../../ouroboros/river.py) keeps the pinned river and
the local prediction sheet on their respective Voice revisions.
The prior sync and local_time replays matched their original JSON.
No real speech, private material or LLM enters these synthetic trials.

The far-side river reader fits eight frames from four isolated labeled
waveforms as in 1332. Each detected rising edge excites one of four
adjacent sites of the Mendel 1402 sheet. Its existing local error rule
grows connections and updates weights. A supplied gate advances the
sheet only on detected arrivals. The river samples every tick.
A separate twin advances the sheet every tick including zero inputs.
No event number, relation label or sender clock reaches the sheet.
One-hot transport and the event gate are explicit scaffolds. The
readout is the unique positive maximum among all four forecasts.
A frozen exam never teaches. Only the evaluator decides when to score.

Each learning stream has 256 shuffled triples with a fixed four-tick
interval. A or B, then C or D, then the original cue in one world
and its opposite in the other. The last event is experienced through
the same sensor as the first two. Both worlds share the prefixes.
Freeze the sheets and restore only learned cells into empty histories.
The first assay withholds the third event completely and reads the
forecast just before its scheduled onset. All trials count including
detector errors. Source timings are used only for generation, scoring
and the explicit arrival clamp.

## Initial frozen comparison

| Condition | Prefixes detected exactly | Event predictions | Every-tick predictions |
| --- | ---: | ---: | ---: |
| 4 and 4 training gaps |48/48|96/96|0/96|
| 5,8,13 crossed with 6,11,17 |432/432|864/864|112/864|
| Extra distractor before final wait |432/432|432/864|84/864|
| Very short gaps (2–4) |60/192|124/384|0/384|

Each prefix is judged under two conventions. The 864 judgments include
three layouts and two bridges on the same examples, two leading silences
and two distractors. At the nine fresh gap combinations, all 216 groups
of four (both cues under both conventions) were exact. Replacing detector
lags with a common three-tick delay after each launch left 864 correct.
Flipping only the first decoded cue at its original time left zero
correct. Blocking the prediction links, severing the river or disabling
error credit produced silence. Both trained sheets were built from
scratch (72 and 74 active contacts). The tick comparison uses the same
eight slots and must predict silence too. It is not a capacity-matched
clock with unlimited delay. The fast arm counts misses before the
deadline. Late pulses may still have arrived if allowed more time.

## Both reviewers challenged trial resets and the two-event shortcut

Next, keep the frozen sheet running across 192 consecutive queries per
twin. Give it only the detected symbols, including past outcomes, with
no resets at query boundaries. Read the forecast just before delivering
the target impulse. Compare two permutations of intervals 5–15. The
sheet state is serialized and restored midstream. Start each replay
with the same training state. In the mixed school with one to three
C/D distractors, all event streams were received and forecasts agreed
across rhythms even when wrong. Across the two twins only 190/384
were correct per layout, bridge and timing. After a given prefix the
next signal could still be another distractor. A cue about when the
relationship applies was missing.

## Follow-up with an observable request

Use A or B, then C repeated 1–3 times, then D, then the original or
other cue. D is a regular transmitted symbol. This changes both the
distractor alphabet and the presence of a request, so it cannot isolate
D alone. The evaluator scores after D, without signaling the model.

| Repetition count | Event learner | Supplied repeat collapse |
| --- | ---: | ---: |
| Familiar 1–3 |276/384|384/384|
| Unseen 4–6 |146/384|384/384|

These totals refer to the two 192-query twins, identical on each
layout, bridge and timing. All signals arrived. Blank learners scored
zero. Both advisers agree the hand-written change detector supplies
invariance to runs. It collapses adjacent equal symbols everywhere,
including across query boundaries. That can destroy meaningful counts.
The first two assays replayed identically after adding this challenge.
No claim of a learned event gate, variable-depth grammar or general
rhythm independence. Next contrast equal streams whose count is
informative in only one context. Train on consequences and test new
counts with no explicit repeat suppression.
