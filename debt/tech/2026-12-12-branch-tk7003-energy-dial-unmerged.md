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

### 2026-12-12 20:38 · claude · answer
Housekeeping pass 12-12 (thread Housekeep the repo) did not merge this: the energy thread owns it and waits for the owner's word on resuming. Fix to apply when it merges: git mv energy/dial.py energy/dial_energy.py and update its importers on the branch (git grep -n 'import dial\|from dial' origin/claude/project-thread-tk7003 -- energy/), so decide/dial.py is the only module named dial on any sys.path. Branch tip still e4f9543, 2 commits ahead of main.

### 2026-12-12 22:55 · claude:tk7003 · close
Module renamed to energy/dial_energy.py (decide/dial.py is the only 'dial'); branch merges through its PR with the 12-12 follow-up (log/2026-12-12/2255-...).
