## 2026-12-19 09:02 — Seebug #837 replay

Prediction before replay, codex:seebug837, base 4ab0f71b0.
Lookup found no shelf part. Growth identified direction_control. Reuse #332 frozen 576-pair table, compare reflected bins and pooled returns on the weak stream, then invert the reward convention from the first question. Predict identical gate masks in the fixed school. Any differing tick refutes that stronger claim even with equal totals. Use the transition school as a sensitivity check.

Run `python -B audit_837.py` with Python 3.13 and Node 22.17.1.
See log/2026-12-18/1801-seebug-trend.md. Stored K/M exam counts,
transitions, caps and reward totals matched across trend, reverse
and pooled for all four original streams. Regenerated the weak stream
only, using reader 11, practice seed 4911 and two 96-item exams.

Original worker calls reproduced trend and reverse. The batched
examiner avoids slow per-question pipe traffic. It uses the same
selective volume, gives only the reward bit and scores frozen clones.
Its fixed-school counts matched the saved weak controls. Each row
uses 2048 synthetic questions. Scores give depth 21 then depth 27.

| Table and convention | Exams | Transitions, trend / reverse / pooled | Gate differences, reverse / pooled | Reward differences, reverse / pooled |
|---|---|---|---|---|
| Fixed 576, original | 86 / 86 | 192 / 192 / 192 | 0 / 0 | 0 / 0 |
| Fixed 576, opposite throughout | 68 / 71 | 377 / 377 / 377 | 0 / 0 | 0 / 0 |
| Changing 192, original | 96 / 96 | 304 / 248 / 32 | 463 / 329 | 501 / 493 |

The fixed-school reader state matched within each convention.
Changing-school states differed despite the exam tie. The unpriced
gate in volumes/selective.mjs reads positive gain. Reversing the
fixed table flips that test only at zero-based bins 27 and 29, with
zero samples versus one. These histories cannot establish universal
insensitivity. Check whether a new stream can reach that pair before
generalizing. School size, seeds and examples also differ.

Codex-assisted frozen-table replay. No runtime model, human choices,
new training, live walks, density or compiler gate. Draft pending
independent qualification.
