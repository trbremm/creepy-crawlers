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
