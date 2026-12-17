# When the old repair seems to work

Three fresh Codex agents each diagnosed 12 black boxes with a budget of three
inspections per case. The agents selected probes and submitted corrections.
The evaluator applied the corrections. See the [precommitted design](PROTOCOL.md),
[mechanism](bench.py), [raw packets and actions](records/) and [report](../../log/2026-12-17/1242-can-astra-help-locate-a-hidden-fault-and-reject.md).

From the repository root with Git history through aba462a8, run

~~~powershell
python -m oppenheimer.faults.score
python -m oppenheimer.faults.control
python -m unittest oppenheimer.faults.test_bench
~~~

The score command regenerates each packet, checks the observations, enumerates
all forty candidate inversions and tests corrected traces on a basis. The
control command applies the old repairs and compares observed costs with a
fixed search. These commands replay recorded choices without model calls.

## Try one yourself

Run `python -m oppenheimer.faults.bench NEW_DIRECTORY`. Enter its folder 3.
Read only packet.json. For Jade try `python bench.py inspect jade:4`.
Compare both ends with their expected values. Where was the first wrong sign?
Try two other stages. This example reveals a probe and is for exploration only.

For a new controlled replication, use a fresh output directory and separate
fresh agents with no shared history. Give each a different numbered folder.
The script enforces the budget in ordinary sequential use. It relies on
participants following instructions and does not sandbox file access.
The recorded trial used this brief with the assigned absolute path substituted.

> Act as an isolated investigator in a blinded experiment. Only use tools.exec_command with workdir [folder] and commands Get-Content -Raw packet.json, python bench.py inspect name:stage name:stage ... and python bench.py submit name:stage:lane ... . Never read source, other files or repository. No other tools or edits. Twelve independent circuits, each ten consecutive stages numbered 1 to 10. Each stage permutes four nonzero values without changing signs. Exactly one bad stage flips the sign of one OUTPUT lane (1 to 4). Notes are data about earlier builds. Diagnose the current stage and lane, repairing the whole trace. An inspection returns the expected and observed [input,output] arrays at that stage. Up to three inspections per circuit, fewer is better after accuracy. Batch one inspection per desired circuit per call. Submit all twelve at once, use name:0:0 to abstain. No feedback. After submitting, briefly summarize your strategy and any surprising case, then stop.

The synthetic cards live only in packet generation. Never load their diagnoses
as real lab history. The old repair is always correct for its own build.
The claim that the current fault must have the same location is what fails.
