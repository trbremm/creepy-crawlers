## 2026-12-19 08:39 — Chronos offline audit #823

Prediction before replay, codex:chronos19. Lookup for Chronos inquiry
budget found no supplier. The nursery restart lead checks a different
sensor. Reuse f432d933's inquiry cut and budget runs. Expect fewer
misses plus extras for inquiry than when motion is held fixed and the
reply is cut. Expect lower priced loss under budget than when replies
are withheld at equal movement cost. A tie rejects that advantage.
Count wrong answers separately because waiting avoids mistakes.
Compare Spark II and Lumen outputs on fixed packets before changing
any receipt. Expect unchanged responses with only excite added to
4ab0f71b0 Voice. Keep hardware off.

### Reproduction

Run from the root with Node 22.17.1 and Python 3.13, both commits
available in Git. Use normal Python with assertions enabled.

    python -B -m unittest pandora.test_spark_ii pandora.test_lumen
    python -B chronos_audit.py

The worker assembles a temporary tree from the study and main. Main
already has displacement. Transplant only excite from f432d933 into
the main Voice to retain contact and strain checks. All five existing
unit tests passed. Spark II and Lumen each matched on 20 fixed packets,
including rows, states, noWrite, and a fresh worker after packet ten.
This is a fixed-input smoke test. Both source fingerprints still need
full audits if Voice changes. No receipts were changed.

The budget control replays the live schedule and clears each pending
debit with a null reply. It matches moves, probes, truth, doubts and
raw answers. It cuts memory, so it cannot isolate initiative alone.
The inquiry control uses the original disconnected trust update with
matched probe schedule, motion hash and final body. Simulated only.
Codex assembled the audit and checked results. No GPT in either runtime.

### Budget

Stress 907, 911, 919. The original arms matched the saved rows.
Each challenged arm used 12 movements costing 1.68. A wrong answer
costs 1 and silence costs 0.32. Scores cover 192 events per challenge
within three related histories. Here is the full cost including motion.

| World | Live wrong | Live silent | Live cost | Reply withheld wrong | Withheld silent | Withheld cost |
|---|---:|---:|---:|---:|---:|---:|
| Outage | 0 | 24 | 9.36 | 0 | 192 | 63.12 |
| Large movements replaced | 0 | 24 | 9.36 | 0 | 192 | 63.12 |
| Switching | 48 | 24 | 57.36 | 0 | 192 | 63.12 |
| All replaced | 168 | 24 | 177.36 | 0 | 192 | 63.12 |

No checks cost 61.44 with zero wrong and 192 silent. In switching,
shuffling cost 84.88 with 56 wrong and 85 silent. Regular spacing
tied live on cost, wrong and silent. Healthy runs used no probes.
The prediction of fewer wrong choices than waiting failed. The price
advantage in switching depends on what silence costs. Complete
interception reversed even that advantage.

Held 811, 821, 823. All original rows matched. On each of outage,
large replacement and switching, live spent 12 probes and made no
wrong or silent choices in 96 events, costing 1.68. Complete replacement
gave 96 wrong and cost 97.68. Withholding replies after the same
12 probes always gave 96 silent, zero wrong and cost 32.40 per
challenged world. Healthy runs used no probes.

### Inquiry and next gate

Source panel 601, 607, 613, 701, 709, 719. Entries give missed
events / extra reports. Each challenged world has 192 probes per
arm. Healthy and taps had no probes or errors.

| World | Live | Replayed schedule shifted | Motion matched, trust cut |
|---|---:|---:|---:|
| Outage | 0 / 0 | 0 / 17 | 0 / 64 |
| Large movements replaced | 0 / 0 | 35 / 0 | 128 / 0 |
| Switching | 12 / 2 | 13 / 7 | 47 / 19 |
| All replaced | 192 / 0 | 175 / 0 | 128 / 0 |

For #797, keep fresh change times, a stationary control and pre-feedback
next-choice scoring. For #798, the cut matches motion at test time.
Both pupils have already had the same practice. A matched passive
training fork with a gain change and return remains outstanding.
Keep the draft with this integration check pending the full Voice audits
and a checked integration PR. No physical trial or source receipt change.

All six inquiry rows matched on replay, including the exception
under total replacement. Both panels and fixed worker checks ran
separately. Use --section panels or --section fixed to split the audit.
Insight found complete fields and three unmapped parts. No new part
or timing claim is being qualified by this replication.
