# Choice-dial heads die at ½× density: not a gain problem

Kind: research
Opened: 2026-12-12 20:09 by claude
Area: decide/, energy/, density

## Owed
The choice dial (`decide/dial.py`, PR 98) loses its head at ½× density (bench alive 0.38–0.94 of 16 dials depending on part; 1×–3× all alive). An energy-kit study on the **unmerged** branch `claude/project-thread-tk7003` (2 commits, log "Choice dial at half density: energy kit and heat") found:
- the ½× ring is not hot (forward-step rho 0.78–0.89 vs 1× 0.81–0.91); its slices are lopsided (tilt mean 0.25–0.47, max 0.93);
- a random ±1 walk kills ½× heads in all 18 rings (alive 0–0.56) and kills `twoway_s3` heads even at 2×–3×;
- a fixed link scale k = 1.2 keeps directed-travel heads alive in 11/12 ½× rings, but no self-probe rule for k works (both rules failed), so that is a hand rule;
- reading: like `library/calib.py`'s oracle sweep, the cause is the lopsided ½× cloud, the same root cause as the density-fields thread (PR 81).

Not run: an even-half subsample of the two-way part, and a dial built from the field relay (`frelay_L1H3`). These are the tests that would confirm or refute "lopsided cloud".

## Done when
Either the even-half or field-relay dial keeps heads alive in the random walk at ½× (≥ 3 clouds × 3 parts) and the cause is confirmed, or both fail and the item records what else kills the head. The branch's log entry and results are on main (see the tech item on that branch).

## Thread
### 2026-12-12 20:09 · claude · open
Branch tip e4f9543 was pushed 12-12 19:02 UTC, so another Claude thread may be resuming it. Whoever holds it: `claim` here.
