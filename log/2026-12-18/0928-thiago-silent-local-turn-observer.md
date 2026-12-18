## 2026-12-18 09:28 — Thiago silent local turn observer

Build an offline, opt-in silent observer. Reuse 2aa356f5 Companion and the
0909 control of disconnecting learning. Lookup found no turn supplier.
L05 suggests using the same offline reader in the installation and test.
Before testing I expect completed turns to predict the next submitted
choice before it is revealed, with abstentions when no choice is clear.
A different session must not finish the pending forecast. Test duplicates,
pause, removal, missing consent, fresh processes, unavailable encryption,
malformed input and storage inspection on invented messages only.

## Results

The local Windows observer uses the 2aa356f5 Companion with a private
DPAPI file. Only closed-vocabulary direct choices or explicit edits teach
action preference. The separate form predictor can also learn from unknowns.
L209 checked with negations, quoted and unfamiliar phrases. Stop records a
forecast before the next submission. The hook ignores assistant text.
Run python -B -S -m unittest thiago.test_observer thiago.test_pilot
oppenheimer.test_thiago oppenheimer.test_dependence on Windows.

Nine observer tests and sixteen existing tests passed. Four identical
invented requests across fresh processes produced one correct action
forecast out of three eligible, with two abstentions. Five questions
produced two correct form forecasts and zero eligible action guesses.
A different session could not consume the forecast. Replayed events,
missing consent, malformed data and unavailable encryption produced no
new observations. Disable left the input stream unread. Correct and forget
invalidated affected scores. A separate disposable check ran the generated
PowerShell hook commands for one turn, with empty stdout and stderr.
Pandora's ten growth checks passed with a temporary Needs database.

Codex-assisted engineering. No external runtime model or previous history
was used. Real hook delivery after owner trust is untested. This is a
synthetic interface check only. No inference about personal benefit.
Test independently delivered, interrupted and repeated turn IDs before
claiming coverage. The storage and session limits are in thiago/OBSERVER.md.
