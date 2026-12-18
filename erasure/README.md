# Project Erasure

The task force removes hand-authored decisions from active learning and
behaviour paths. Start at the consumer. Name what currently supplies the
answer, replace one decision and show what breaks when its replacement is
disconnected. Keep reference implementations available for comparison.

## Work register

| Local queue | Decision and evidence | Next test |
|---|---|---|
| 247 · HighLife school · replaced in the default path | [The old school](../playground/highlife/swaps.py) tried input exchanges and accepted them after 16 agreements without a contradiction. [The replacement](projection.py) learns weights directly. | [Isolated rebuild](test_erasure.py), [replay](evidence.json), [split results](results.json) and [limits](../log/2026-12-17/2232-project-erasure-highlife-without-a-handwritten.md). |
| 248 · fatigue · replaced in both defaults | [FeedbackLatch](../decide/choose.py) uses a frozen comparison in opposite input orders. [The browser](../docs/decide/index.html) uses the same part and feedback. The original comparison supplied thresholds, zero start and gain. | [Confirmation](fatigue/confirm.py) matched 76,800 samples on two boards. Keep the float32 counterexample in [the regression test](fatigue/test_default.py). |
| 21 · fly pursuit · replaced in the rhythm flight | [The colony](../fly/rhythm_handoff/pursuit/pilot.cjs) blends chase and hover from hunger and cue strength. The [old pilot](../fly/rhythm_handoff/results/20261212/worker-01/pilot.cjs) remains the reference. | [Live check](../fly/rhythm_handoff/pursuit/live.json) passed 36 visual flights. Probe the seven near-threshold differences in [fixed.json](../fly/rhythm_handoff/pursuit/fixed.json). |
| 264 - rest calibration | [The school](rest/school.py) fits both levels from transitions and gain from measured differences. The comparator and zero start stay fixed. | [Refit and change the teacher](rest/test_school.py). Test smaller differences before claiming exact recovery. |
| 263 - steering and altitude | [Five learned outputs](../fly/rhythm_handoff/flight_school/train.py) drive the pilot and update two memory channels. | Disconnect climb and displace the body. A lamp catch alone misses lost height control. |
| 323 · repeated arrivals · experimental binary port | [One inhibitory contact](../volumes/event_sheet.mjs) follows the echo colour. The old change rule and four-way forecast stay available. | [Cut, swap and freeze](../log/2026-12-18/1559-eraser-event-gate.md). Test the same marker for both tasks before widening the claim. |

## How to work a case

1. **Investigator** traces a live action or training label back to a branch,
   threshold, prompt, injected feature or fallback. Check the actual default.
   Preserve the old behaviour, a hard example and a failure prediction.
   Claim the shared assignment once with `python lab.py claim KEY --worker NAME`.
2. **Builder** checks existing parts and grows or trains the missing supplier.
   Keep the same input budget and report all supplied structure. Keep the
   hive out of the running brain. A stored answer, renamed predicate or
   precomputed sensor decision leaves the case open.
3. **Challenger** tries a contradictory example, a fresh world and a cut
   where appropriate. Rebuild without the old source and fallback, restart,
   and inspect the consumer. Record regressions and what remains supplied.
   Leave unsuccessful candidates as comparisons. Use independent pool review
   before qualifying any reusable part.
4. Save the evidence, notebook and experiment genome. Ship through Pandora.
   Record the decision in Oppenheimer and the queue. A deferred item remains
   deferred until someone resumes and claims it.

World laws, numerical simulation, transport, validation, safety checks and
independent scoring have separate jobs. Preserve them. Flag any that also
select a creature's actions. The game rule can label examples and evaluate
a run. It must stay outside the player's decisions.

## Reproduce the first case

From the repository root with Node and NumPy, run

```
python -m unittest erasure.test_erasure
python -m erasure.freeze
python -m erasure.trial
python -m playground.highlife.check --erasure
python -m pandora ship build
python argiope/browser_check.py
```

The reference checker also uses torch. The browser test uses Playwright.
The writer reads [384 development examples](examples.json). The evaluator
checks them against the original split. It also reproduces the older school.
Only the lab loads the previous readers in the browser.

The offline teacher searches up to two weighted sums with coefficients
chosen from minus one, zero and one. It minimizes within-group label
impurity, preferring fewer nonzero weights on equal scores. Unseen groups
and ties get no inferred label. This search explicitly permits counting.
On nine bits it considers 9,841 directions per stage. That cost grows
exponentially. The playing colony still uses prescribed receptor wiring,
12 pulses, a supervised reader and a sign test. The next training challenge
is to recover rare exceptions without sacrificing previously correct rows.

## Try the two replacements

In [the meadow](../docs/decide/index.html), start with trained feedback.
Switch to the hand latch to replay the same day. The eye and choice seeds
can change while the new latch keeps comparator seed 2. The earlier ring
options remain available for comparison.

In [the flight](../docs/fly/rhythm.html), clear the hunger box, launch
and let the light flash for a second. Restore hunger and watch the chase.
Choose Dark and lift the fly. The trained pilot sees height, flow, the visual
cue and pursuit drive. Its memory still uses supplied integration and bounds. The saved [morning](../rationality/morning.html)
uses the same pilot. The historical lab's fixed-input measurements retain
their original pilot.

Run `python -m erasure.fatigue.test_default` and
`python fly/rhythm_handoff/pursuit/run.py restart` from the repository root.
Run `python erasure/consumers.py` with Playwright for both browser consumers.
Embed the fitted readout with `python erasure/export_rest.py`.
Rebuild the site with `python -m pandora ship build`, refresh the flight
bundle with `python rationality/build_flight.py` and ship again if the
bundle changed. The [audit](../log/2026-12-17/2258-erasure-audit-of-the-meadow-and-flight-consumers.md)
links the two branches to the delivered controls.
