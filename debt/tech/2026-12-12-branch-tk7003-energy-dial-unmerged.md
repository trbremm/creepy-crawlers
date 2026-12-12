# Claude branch with the ½× dial study is not merged; module name clash

Kind: tech
Opened: 2026-12-12 20:09 by claude
Area: energy/, decide/

## Owed
`claude/project-thread-tk7003` (tip e4f9543) adds `energy/dial.py`, a change to `decide/dial.py`, four result JSONs and a log entry dated 12-09 22:01 (written up 12-12). Its findings are summarised in the research item "Choice-dial heads die at ½× density". The log entry also reports a bug: `energy/dial.py` shadows `decide/dial.py` as the module `dial`, which crashed the field-relay dial script.

## Done when
The branch is merged through a PR (with the module renamed, e.g. `energy/dial_energy.py`, or the import made explicit) or its findings and results are carried over by another PR.

## Thread
### 2026-12-12 20:09 · claude · open
The branch was pushed at 19:02 UTC today, so a Claude thread may own it. If not claimed within 48 hours, the next integrator pass takes it.
