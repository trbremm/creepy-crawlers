# Pandora studies her own tools

Can a workbench find a reason for a lost answer and use it to recover the
answer? The first instrument experiments on three of Pandora's recall
operations. It works offline with Python 3.11+ and a Node version with
permission support. Start in the repository root with a fresh folder.

~~~powershell
python -B -S -m pandora cognition ../my-study
python -B -S -m pandora cognition ../my-study --verify
python -B -S -m pandora cognition ../my-study --try analogy 15
~~~

Try changing **15 to 7**. The first removes examples 1 through 4. Pandora
predicts that restoring just example 4 will repair the suggestion and
actually does so on a disposable copy. The second keeps example 4, so
the other set of evidence still suffices. Neither invokes the suggested tool.

You can also compare `--try phrase 8` with `--try menu 8`. Add the values
in this table to combine changes. The accepted range is 0 through 31.

| Value | Phrase or menu | Analogy |
| --- | --- | --- |
| 1 | Uppercase | Remove example 1 |
| 2 | Surround entries with spaces | Remove example 2 |
| 4 | Add a question mark | Remove example 3 |
| 8 | Reverse order | Remove example 4 |
| 16 | Substitute a member | Remove example 5 |

The menu test changes identifiers, including case and punctuation. It
supplies the displayed list and exercises Pandora's actual selection memory.
The phrase test teaches a reviewed route in isolated storage. The analogy
test uses validated local examples and the existing suggestion engine.
A sixth example remains available in every analogy trial. The controls add
a whole independent support set, remove all evidence or swap explanations.

## The cognitive cycle

1. **Predict.** Consider all subsets of individually important changes, plus
   a disconnected supplier. Predictions are yes, no or unresolved.
2. **Ask.** After a baseline, the recursive hive tests a disagreement,
   preferring the most even split. Only earlier answers are visible.
3. **Challenge.** Probe combinations that still appear harmless, in order
   of size. Record the smallest combinations that break recall.
4. **Compress.** A larger failure containing a known blocker need not
   become another rule. Keep all source observations for inspection.
5. **Repair.** Find the smallest set of changes to undo that intersects all
   current blockers. Check it against the real supplier. Compare the same
   number of undos in fixed order and check every cheaper option.
6. **Revisit.** Verify on new terms in a separate process. When another
   source can supply the missing evidence, relearn and compare the old rule.

The generic [learner](cognition.py) accepts one to five named changes and
a Boolean observation function. A new [supplier](self_study.py) needs an
isolated baseline, repeatable changes and an independently defined readout.
No commands are loaded from reports. A run uses temporary Needs storage
and writes a new study.json. Verification recomputes the original study
and compares a third set of inputs. Use only in a dedicated CLI process,
since the test changes environment variables and patches a menu producer.

**Limit.** The learner assumes that adding more changes cannot undo a failure.
A pair of changes that cancel each other can defeat it. The negative control
in [the tests](test_cognition.py) illustrates this. All repairs have unit
cost and restore previously available evidence. A restored response can
still be factually wrong. This is a research capability, without authority
to change live routes, install a supplier or repair an animal.

[Recorded runs](cognition-study.json) · [Prediction and results](../log/2026-12-18/0939-cognition.md)

## Can two changes restore a lost answer?

Run a new investigation with the same CLI. Keep this study separate
from the older one. The second command replays all measurements and
checks a third vocabulary after restart.

~~~powershell
python -B -S -m pandora cognition ../my-recovery --recovery
python -B -S -m pandora cognition ../my-recovery --recovery --verify
python -B -S -m pandora cognition ../my-recovery --recovery --try pair 3
python -B -S -m pandora cognition ../my-recovery --recovery --try decoy 3
~~~

Try **1, 3 and 7** on the pair study. The first three bits replace
the first three words respectively. Add 8 to use capitals or 16 to
widen spaces. A paired substitution is another reviewed phrase for
the same tool. A third changed word breaks that match. The decoy returns
a different tool. The triple study needs all three substitutions.
The single study has just the original route. Phrase, menu and analogy
remain available with the earlier meanings of their flags.

The new reader searches for the fewest input coordinates that still
distinguish every success from every failure so far. It probes combinations
of those coordinates even when individual changes already failed. It
then changes all omitted coordinates together and looks for disagreement.
These checks cannot establish that an omitted coordinate is always harmless.
The reader records untested cases. A fixed synthetic exception in the
report shows a missed recovery and the extra questions needed after the
exception is revealed. A changed answer at the same address calls for
a supplier check before any new claim.

In a disposable copy the interactive test always checks the actual
destination before suggesting an undo. A mismatch asks to reopen the
case. It never writes new routes to your own workbench. The original
study remains the default so you can compare both assumptions.

[Measurements](recovery-study.json) · [Costs and limitations](../log/2026-12-18/0958-recovery.md)
