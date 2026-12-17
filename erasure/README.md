# Project Erasure

The task force removes hand-authored decisions from active learning and
behaviour paths. Start at the consumer. Name what currently supplies the
answer, replace one decision and show what breaks when its replacement is
disconnected. Keep reference implementations available for comparison.

## Work register

| Local queue | Decision and evidence | Next test |
|---|---|---|
| 247 · HighLife school · replaced in the default path | [The old school](../playground/highlife/swaps.py) tried input exchanges and accepted them after 16 agreements without a contradiction. [The replacement](projection.py) learns weights directly. | [Isolated rebuild](test_erasure.py), [replay](evidence.json), [split results](results.json) and [limits](../log/2026-12-17/2232-project-erasure-highlife-without-a-handwritten.md). |
| 248 · fatigue · deferred | [make_latch and Brain.reset](../decide/choose.py) select the hand latch by default. BitLatch retains manual comparisons. WindowLatch and CompareLatch already exist. | Compare both on identical reset, threshold and hysteresis traces. Run fresh live starts on both boards at the required densities. Test a cut, disable fallbacks and account for the supplied power-on reset before changing defaults. |
| 21 · fly pursuit · deferred | [The pilot](../fly/rhythm_handoff/results/20261212/worker-01/pilot.cjs) gates pursuit with hunger and cue magnitude. | Follow [the open test](../BACKLOG.md#rhythm-fly-pursuit). Hold steering and altitude fixed. Cross hunger with mirrored cues and flow. Require live capture, rejection and satiety with the old gate absent. |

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
