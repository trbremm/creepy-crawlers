## 2026-12-16 23:25 — Overlapping harmonics do not hold a volume at the edge better than one steady gain

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L117 (you changed added line matches ~grow|molt|prune) At growth, carry what the small self learned only where it differs from the grown genome, then practise: in the live bug (½x → 1x leg) that gate reached the learned-at-1x ceiling i
  reflex L124 (you changed added line matches ~recency|reversal|attention|recall) Memory read by a mean cannot change its mind: after two cues swapped, attention over the day recalled the new place 0.00-0.01; fading enough to fix it forgot one-off lessons (.82-.
  reflex L208 (you changed pandora/__main__.py) A walking toddler bypassed its intended brain. **Do:** swap the hive choice, cut communication in the developed genome and disconnect the field. Check delivered motor forces and po
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Prediction: [2233](2233-prediction-overlapping-harmonics-against.md). Write-up with tables: [chorus-criticality/README.md](../../chorus-criticality/README.md).

## Run

`python -m pandora grow "<owner sentence>" --body Frankenbolt --test chorus --out chorus-criticality` (OMP_NUM_THREADS=1, 4 workers, ~30 min). Code: `mendel/chorus.py` (card: cloud + harmonics as pitches), `volumes/chorus.py` (live volume, readers, Jacobian view), `pandora/chorus.py` (route), `docs/volume/chorus.mjs` + `volumes/check_chorus.mjs` (browser volume replayed against Python, max difference 1.1e-7 over 9 arms × 300 ticks). Two earlier sweeps (pilot grid centres 0.9-1.5) were discarded because every best setting sat on the grid's top edge; the final grid is centres 1-3.

Selection: seeds 1-3, N=1,000, 13 arms, centre × spread, 867 runs. Test: seeds 4-6. Big: N=4,000 and 16,000, seeds 4-6. 9,000 ticks per stream, a train and a fresh test stream per run.

## Numbers (fresh seeds 4-6, score = memory + parity averaged over four windows)

- fixed 1.5: 16.67 / 17.09 / 17.07 at 1k / 4k / 16k
- moving moiré .3: 9.47 / 9.93 / 10.21; its shuffled copy 10.51 / 11.49 / 11.69
- static moiré .3: 14.93 / 14.42 / 15.35; breathing .3: 9.26 / 9.17 / 9.10
- slow homeostasis: 6.85 / 8.90 / 9.47; fast 6.78 / 7.47 / 7.71
- every harmonic arm selected its smallest spread (0.05)
- switch dip (late − early, 16k): fixed +1.8 quiet / +0.3 loud; slow homeostasis −1.5 / +1.8; moving 0.0 / −0.1
- Spearman with quiet score over 867 runs: Jacobian radius −0.71, Lyapunov −0.70, zeta at 1 −0.11

## Odd or suspicious

- The gain-aware reader is unfair to the "parity of the input" arm: its gain is a parity of recent bits, so the reader is handed parity targets (the [1,2] character is exactly the delay-1 parity target). Ignore the aware numbers for walsh.
- The reader reads 300 points at every size, so scores do not grow with N by construction; the comparison is between arms at one size.
- "Inertia" as I measured it is confounded: the early window's delays reach back into the previous regime. That is why fixed also "dips" 1.8 after entering quiet. Read arms against fixed.

## What it means

The edge was not the productive place. Fixed gain 1.5 sits at the quiet edge by itself (saturation), and in loud no gain does much better; homeostasis that holds Lyapunov ≈ 0 everywhere is the worst arm. Moving harmonics do kill the inertia (no switch dip) but each passing band rewrites what it crosses, and coherent bands hurt more than scrambled ones. Next, owner's turn 23:06-23:07: frame from a ratio that emerges from branching → round 2 (`--test chorus_ladder`), below.

## Round 2: ladders at one ratio (owner 23:06-23:07, "fundamental ratio ... emerge from the branching ... logical branching")

`python -m pandora grow "<owner sentence>" --body Frankenbolt --test chorus_ladder --out chorus-ladder`, seeds 7-9, sizes 1k/4k/16k, 90 runs, ~9 min. Ladder = space (body width → 2 neighbour spacings), time (1,500 → 2 ticks), information (parity of the last 1, r, r² … ≤ 8 bits), equal weight per domain, ratios φ, 2, e, 3, spreads .15 and .3. Write-up: [chorus-ladder/README.md](../../chorus-ladder/README.md).

- fixed 16.62 / 17.88 / 17.42; ladder .15 between 14.3 and 15.5 for every ratio; ratios within 0.5 of each other, best ratio changes with size → no fundamental ratio among these four.
- ladder .3 (11.3-12.3) beats one moving moiré .3 (9.6-9.8) at every size and ratio: spreading the same variance over many scales and domains hurts less.
- Own branching of the fixed volume: exp(Lyapunov) quiet 0.987 / 0.990 / 0.994; memory r² ≥ 0.97 for the last 4 bits, through 0.5 at delay 9 at every size; total 11.3 / 12.2 / 11.7 bits. The horizon is a property of the local rule, not of size or of a chosen harmonic.

Next if the owner wants it: (1) make the harmonics *grow from* the volume (gain modulated by its own slow modes, so frequencies are measured, not chosen); (2) test the horizon as the ratio: does changing neighbours (k) or gain move the 9-bit horizon, and do ladders whose finest time level matches it behave differently; (3) give the moiré a job a steady gain cannot do (two inputs at different loudness in two regions).

## Merge notes

- Main moved Pandora's route list into `pandora/routes.py`; chorus and chorus_ladder are registered there (kind Frankenbolt, as the other material studies).
- `verify` without `OMP_NUM_THREADS=1` failed exact equality (multithreaded BLAS changes the readers' last digits); both routes now compare with a 1e-6 relative tolerance and replay passes either way.
- Lesson id L232 collided with another branch; the integrated lesson is L233.
