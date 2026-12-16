# Project RobinHood

Probe a reader from the outside. Find a small rule that predicts what will change, try to break it, and bring [the Curators](../curators/README.md) a case they can replay. Keep the model's answer separate from anything the experimenter supplies. Several internal mechanisms could produce the same behavior.

## Which variable did it read?

Try the first two A/B/C rows of [the replay](report.json). Set A and B to zero and ask for B. With C at zero the model narrowly prefers 0 (digit score −0.061). Change only C to one and it prefers 1 (+0.376). The correct answer stayed zero. Now use that answer as an index, where zero selects A and one selects C. Only the second read costs the receiver a point.

Our first behavioral model was that the requested variable would have the strongest influence. We measured the mean absolute change in the log odds of 1 versus 0 over the four matched flips per variable. The final line most often had the largest effect. Line position, proximity to the question and variable identity remain entangled. A preference between two digits can differ from the most likely next token.

| Archived panel | Strongest first / middle / last | Wrong reads | Wrong receiver outputs | Errors among flags | Errors among smallest margins |
|---|---|---|---|---|---|
| Trial | 3 / 1 / 9 | 50/104 | 26/104 | 14/28 | 14/28 |
| Confirmation | 1 / 2 / 9 | 50/96 | 24/96 | 4/8 | 5/8 |

**Why the alarm failed.** Flip the last value and flag a changed answer. Both ends of each disagreeing pair get flagged. Their binary answers differ and the right answer stays fixed, so exactly one end is wrong. Those 36 flags give 18 distinct examples of instability. They cannot say which end to correct. Even perfect help on flagged reads could repair only 8 and 1 receiver outputs respectively, tying the same review budget spent on low margins. A real alarm also needs a second read. Keep this as a diagnostic only.

## Replay

Run from the lab root with standard Python.

~~~powershell
python robinhood/probe.py --check
python -m unittest robinhood.test_probe
~~~

[Prediction and result](../log/2026-12-14/1224-robinhood-probes-black-box-recall-for-the.md) · [Probe](probe.py) · [Source collection](../agent_shelf/information/organ.py)

One SmolLM2-135M archive, two existing panels, no new seeds or live calls. The local organ1 trial and confirmation raw.json files are required for verification and currently untracked. The report retains all selected scores and original file hashes. Each three-digit string gives first, middle and last values in name order. The tests independently read archived probabilities and check synthetic readers including an always-wrong stable one. The receiver follows the [dialogue selector](../agent_shelf/information/dialogue.py) with the middle variable assigned the index role. We supply the two payloads exactly. This is a fixed replay, with no deployed routing change.

Next move the same named variable through all three positions with values attached. Does the strongest effect follow its name or stay at the end? Require complete matched flips before comparing positions.
