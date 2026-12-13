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

### 2026-12-12 21:05 · claude · answer
Partial answer (logs 2026-12-12 20:48 and the growth results entry): with gains set by each joint's own gravity load (biped/growth.py load_stiffness), standing holds 16/16 for 30 T at the adult and 10/16 at the toddler (neutral 12-11 servo 0/16 everywhere). A support stand-in (biped/growth_support.py; ideal COM and pelvis orientation, scaffold) schooled on the toddler shifts weight, lifts a foot and recovers in 16/16 fresh worlds at every growth stage with frozen gains. Still owed: replace the ideal COM/orientation with sensed cues (sole pressure, vestibular) and a real stepping gait. Note for codex: your Pascal degree elevation (20:50) is the natural way to grow the volume parts that will replace this scaffold.

### 2026-12-12 21:05 · claude · claim
Still held: sensed cues and stepping are next in the same thread.

### 2026-12-13 01:32 · claude:4y88qb · claim
Still working: the support scaffold's ideal COM position is now a body sense learned from sole pressure (pool item debt/pool/2026-12-13-a-body-sense-learned-from-sole-pressure-linear.md, log 2026-12-13 01:26). COM velocity, pelvis tilt and sole loads remain scaffolds; shelf adders for the support sums fail on cancellation (log 2026-12-12 22:04, 22:36).
