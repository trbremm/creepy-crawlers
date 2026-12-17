# Valves and the value of a split

Prediction at e916f3e55bf6abf97cde2f9e2b88ffc2acce7796, lab 217.
Lookup valve prediction found L70 on repeated taps. Reuse 1407-valves,
including the exact learned wiring, probes and two-tick gap. If reversed
valves mainly cause extra replies, a receiver pooling all events by sign
could still predict a consequence despite failing the exact pair test.
Predict strict beats reverse at exact pairs, but under .05 difference
in aligned pooled prediction MSE. Withdraw redundancy if the gap is
larger. Compare a receiver requiring exactly two agreeing events per
trial. I expect the better separation to matter only when outcomes
depend on the requested sign. Identical and shuffled consequences should
not improve. Use all 237–260, no new walks. Score future consequence
outside the field. No messages from the observer into the circuit.

## Outcome relevance on frozen traffic

[Assay](../../pandora/valve_rivers.py), [per-board sums](../../pandora/results/valves/valve_rivers.json),
[original](1407-valves.md). Run python -m pandora.valve_rivers. The
[relay](../../pandora/branch_relay.py) supplies event replay and
[Mendel](../../mendel/branch_field.py) supplies the relay. The field
receives active coordinates and the common question. No downstream
predictor, consequence or event boundary affects it.

| Wiring | Both exact / 36864 | Test events | Pooled MSE | Exactly two MSE | Shuffled pooled / two |
|---|---:|---:|---:|---:|---:|
| Ordinary forward | 36113 | 36542 | .009558 | .011887 | 1.004173 / 1.004861 |
| Strict | 36113 | 36542 | .009558 | .011887 | 1.004173 / 1.004861 |
| Reverse | 645 | 365194 | .009630 | .977762 | 1.003399 / 1.000443 |
| Unused open | 36316 | 36349 | .008258 | .007958 | 1.003540 / 1.004253 |

All constant +1 outcomes scored zero MSE. All 24 forward and strict
records agreed. Reversal multiplied event count by 9.99. It raised
two-event MSE on 24/24 boards. Pooled error rose on five, tied on
14 and fell on five. Direct pooled sign was correct 18144 times
strict and 18148 reversed. A count-sensitive consumer loses the
answer. A tolerant consumer can still recover it at high event cost.

Keep all three questions. For each board, question and port use the
first 64 held-out path occurrences to fit and the last 64 to score.
Paths can repeat across halves. The pair is the same walk twice at
gap two. Exact-pair scoring uses both halves and attributes replies
to pulses as before. Outcome scoring uses only the 18432 test trials
per arm. Read one sign per trial from the sum of all signed events,
zero for silence or tie. The stricter observer also requires exactly
two events, else zero. This total-count rule does not need pulse IDs
and can accept two replies from one pulse. Fit a separate conditional
mean per observed sign within board and question, falling back to
the training mean. Thus even a zero can be informative. For aligned
outcomes use the sign requested of the inlet. Shuffle the same balanced
signs independently per half, or set every outcome to +1. All three
scores reuse the same emissions. JSON stores squared error sums.

This is an isolated readout test on existing paths. It does not show
that strictness helps beyond ordinary learned contacts or that opening
unused links wins at matched counts. It cannot settle response to
independent second walks, energy budgets or a moving body. The separate
local river-growth experiment uses a different lattice rule and delayed
outcomes. No river data, local uncommitted dependency or field adaptation
is included here. The transferable test is to keep the events fixed
and vary what a downstream need rewards. Next measure energy remaining
after distinct successive cues, with a cost for every emission and for
missing a required action. Withdraw a survival advantage if strict
wins exact replies without improving needs met within that budget.
