# Project Descartes

Which memory answers my actions? Try the same creature three times from the lab root with Python and NumPy.

```powershell
python -m descartes.tracking 0 keep 57
python -m descartes.tracking 0 switch 57
python -m descartes.tracking 0 cut 57
```

Change the trial (0 through 255) or intervention tick (32 through 103, counting from zero). Each line is a frozen learner. Each character uses only the last 32 observations. The marker is for the viewer. L and R indicate one supported side, a dot means neither passed and ? means both passed. On trial 0 with a switch at 57, watch the four dots before R. Move the switch to 48 and look for overlap instead.

## What supplies the decision

[World](world.py) compiles the existing binary latch, checks every reachable edge against the streaming runner and batches its transitions. Only the environment knows the command wiring. [Learning](reader.py) pools anonymous screens across trials. It learns a table of log frequency ratios for local observations paired with actual versus shuffled commands. Each feature uses the previous and current action and visible bit. Counts start at one. Both screens contribute equally. No correct side, reward, simulated state or reference prediction reaches training. All three [tables](weights.json) are frozen.

[First test](discovery.py) adds up each side's learned evidence and picks the higher score. This can only answer a relative question. [Second test](challenge.py) asks whether each side beats all 127 random alternative histories for the same observations. [Tracking](tracking.py) repeats that comparison every tick, carrying both physical memories through a wiring change. The choice of features, random exploration, scoring rule, window and statistical threshold are supplied. The old handwritten reader stays in probe.py for historical comparison only.

This is an isolated circuit experiment. The randomization test assumes independent uniform commands. A copy can also carry information about them. Passing says a stream tracked the commands, without establishing a unique cause or a sense of self.

## Reproduce

```powershell
python -m descartes.discovery train
python -m descartes.discovery test
python -m descartes.discovery play WHBH WHRH
python -m descartes.challenge
python -m descartes.tracking
```

Train prints candidate weights. The other commands read the saved file. Play shows signed differences with private commands on the left and a recording on the right. All runs used NumPy 2.5.4. No model selection. Each evaluation set is shared across the three training seeds.

- [First predictions and failures](../log/2026-12-14/1051-descartes-learns-from-unlabeled-pairs.md) and [counts](discovery.json). First and second are channel positions with live first when connected. The optimistic exploration rule lost to random in two seeds.
- [Testing each screen](../log/2026-12-14/1053-descartes-tests-whether-either-memory-responds.md) and [counts](challenge.json).
- [Hidden switch](../log/2026-12-14/1053-descartes-follows-a-hidden-change-of-control.md) and [counts](tracking.json). A first correct report may be temporary. Multiple looks raise the chance of a false alarm.
