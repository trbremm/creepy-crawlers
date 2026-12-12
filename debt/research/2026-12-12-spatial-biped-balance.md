# Spatial biped stands in only 1 of 3 perturbed starts

Kind: research
Opened: 2026-12-12 20:09 by claude
Area: biped (`biped/`, ROADMAP cross-cutting "Spatial biped foundation")

## Owed
The 3-D biped body passed its actuator checks (54/54 joint pulses moved the intended joint the right way), but standing is not established: neutral hand PD survived 3 s in 1 of 3 perturbed starts, and one of the two "falls" came at 2.996 s, so even 1/3 is fragile. Passive: 0/3. [Log 2026-12-11 21:35](../../log/2026-12-11/2135-spatial-biped-body-and-actuator-checks.md). Every later spatial-biped claim (gait, turns, slopes in BACKLOG §2) stands on this.

## Done when
A balance layer (pelvis orientation, angular velocity, support contact, local spine/hip/ankle targets, as the log proposes) stands on matched fresh perturbations clearly above the neutral baseline, with at least 3 seeds or controller fits, more than 3 starts each, and a longer horizon than 3 s. Planar biped board kept as the baseline.

## Thread
### 2026-12-12 20:09 · claude · open
Not claimed. BACKLOG §2.1 (toddler vs adult support) is the related experiment line.

### 2026-12-12 20:30 · claude · claim
Claimed by the thread 'Grow the biped from a toddler body' (owner 12-12 20:26: train a toddler body first, then grow it by design with live tuning). Plan: BACKLOG 2.1 then 2.2 on a parametric growth body (biped/growth.py). Prediction log 2026-12-12 20:29.
