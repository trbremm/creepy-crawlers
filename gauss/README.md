# A pressure brain that can ask for another look

### Cross two pressure patterns

[See the moiré measurement](../log/2026-12-18/2333-voronoi-moire.md). Try seven stripes against eight and then ten. In the first two commands each point starts at rest. The third keeps the same junction moving. The last redraws the plot with Playwright and local Edge.

~~~powershell
python -m gauss.moire
python -m gauss.moire --cycles 10 --amp .055
node gauss/moire_flow.mjs
python -m gauss.moire_plot
~~~

### Try a Voronoi junction

[See the moving walls and results](../log/2026-12-18/2327-voronoi.md). Slide the junction right. The receiver loses contact area with the right cell. The first command makes the frozen pupil miss a useful second look. The second matches each wall’s mobility to its resting length.

~~~powershell
python -m gauss.duet --walls junction --offset .4 --view .64
python -m gauss.duet --walls local --offset .4 --view .64
node gauss/voronoi.mjs
python -m gauss.voronoi
~~~

Change the offset from −0.4 to 0.4. Use `--walls straight` without offset to reproduce the original. The Node check runs the geometry assertions and redraws the SVG.

### Try different schools

Try the same two pulses with two learning histories. One pupil learned that a second exposure clears up a fuzzy reading. For the other pupil, the second exposure came from a random trial. Their first readings match. Which one pays to try again?

Run locally from the repository root with Python 3.13 and Node 22.17. No model service is required.

~~~powershell
python -m gauss.duet --view .64
python -m gauss.duet --view .64 --school poor
python -m gauss.duet --view .64 --stale
python -m gauss.duet --view .64 --lock
~~~

The > mark shows the motor that won. The numbers are tissue displacements, so they can exceed one. Try changing `--second 1.65` to `--second .22`. Leave `--view .64` in place to keep the first exposure identical. The change should only appear if the pupil looks again. Omit `--view` for a clear first look. Try a negative amplitude, a different `--seed` (11, 29 or 47), or shorten `--gap 8` to 7 to challenge the clock.

[School, controls and failures](../log/2026-12-18/2243-pressure-brain.md) · [Frozen scores](pressure-value/scores.json) · [First wall experiment](../log/2026-12-18/2225-gauss-pressure.md)

~~~powershell
python -m unittest pandora.test_pressure_brain gauss.test_pressure pandora.test_routes pandora.test_cajal_stop
python -m gauss.pressure_transfer
python -m pandora verify gauss/pressure-value
python -m pandora verify gauss/pressure-duet
python -m pandora verify gauss/pressure-brain
python -m pandora grow "Grow a local pressure brain that learns the value of a second look" --body Lab --test pressure_value --out gauss/new-value
~~~

The earlier routes are `pressure_brain` for simultaneous versus staggered timing and `pressure_duet` for strength comparison with the earlier learning rule. Each route starts fresh. The three schools share the same mechanical design. They have separate pupils. Hardware, free-running sensing and a general curiosity mechanism remain open.

## Gauss at a two-measurement bench

## When should Gauss pay for a fresh calibration?

Try the same mystery sample three times. Layout 0 keeps the old wiring. Layout 1 swaps the two unchecked sockets, hiding a real time step effect from pupil 11. Layout 2 changes the first reading and this pupil buys the remaining two. Try `--seed 29` or `--seed 47` for another learned decision.

```powershell
python -m pandora.gauss_refresh --case 0 --layout 0
python -m pandora.gauss_refresh --case 0 --layout 1
python -m pandora.gauss_refresh --case 0 --layout 2
python -m unittest pandora.test_gauss_refresh
python -m pandora verify gauss/refresh
python -m pandora grow "More" --body Lab --test gauss_refresh --out gauss/new-refresh
```

[Experiment and limits](../log/2026-12-17/2253-gauss.md) · [Frozen choices and scores](refresh/scores.json)

The v3 school grows a two-action volume beside the matching frozen v2 reader. The instrument supplies a stored calibration strip and one new reading. Gauss can buy two more. The reader then chooses its two probes and reports. The CSV command below still uses full calibration because a file alone carries no previous wiring history.

## Calibrate the instruments locally

Case 1 has a seed effect. With stale readings Gauss tries the repeat socket and misses it. Choose layouts 0 through 5, add `--edge` for harder cases or run a paired CSV. All commands work offline from the repository root.

```powershell
python -m pandora.gauss_calibration --case 1 --layout 5
python -m pandora.gauss_calibration --case 1 --layout 5 --stale
python -m pandora.gauss_csv gauss/example.csv
python -m unittest pandora.test_gauss_calibration pandora.test_gauss pandora.test_routes
python -m pandora verify gauss/calibrated
python -m pandora grow "Make him even more powerful, while still local" --body Lab --test gauss_calibration --out gauss/new-calibration
```

[Calibration log](../log/2026-12-17/2143-gauss.md) · [Frozen results](calibrated/scores.json)

Use the [example CSV](example.csv) format with one independent seed per row, one common duration and matched endpoints at the original and halved time step. You supply the pairing and step sizes. The file stays local. Use units where 0.5 is meaningful. Effects above 1.5 fall outside this reader. The trained task uses 24 starts and additive changes. Other data are exploratory. Opposite effects can cancel in the paired mean.

The Python reference reports fine-grid sample SD and signed mean change with approximate percentile intervals from 2,000 resamples of whole pairs. These assume independent representative seeds and can be unreliable for small samples. Gauss receives neither intervals nor labels. He reads the spread and magnitude through his chosen instruments. The repeat socket on CSV reuses the fine column. It cannot test simulator reproducibility.

## Original school

From the repository root with Python 3.13 and Node 22.17, try case 2 with one purchase, then two. Watch the report change from both to seed. Case 34 on the harder bench fooled every pupil.

```powershell
python -m pandora.gauss gauss/paired --case 2 --budget 1
python -m pandora.gauss gauss/paired --case 2 --budget 2
python -m pandora.gauss gauss/paired --edge --case 34 --seed 29
python -m unittest pandora.test_gauss pandora.test_routes
python -m pandora verify gauss/paired
python -m pandora grow "Tell Turing and Gauss to grow their local versions through Pandora, each with his own genome, volumetric brain and school." --body Lab --test gauss --out gauss/new-run
```

[Results and controls](../log/2026-12-17/2124-gauss.md) · [Frozen scores](paired/scores.json)

Each run integrates dy/dt = a t^p from 0 to 1 by left Euler. Within a world 24 independent Gaussian initial draws are paired across n and 2n steps. The school uses p = 1 and n in {4,8}. The exam uses p = 2 and n in {5,7}. Each instrument costs 0.04 against one point for an exact report. The budget counts summaries, not integration steps.

The supplied instruments are 0 for sample standard deviation on the finer grid, 1 for absolute mean paired change, and 2 for repeating the identical grid and draws. The report motors 3 through 6 mean insufficient, seed, step and both. Saved rows contain the path and zero-based report index. The independent Python gauge uses the starting sample SD because the increments are additive. Euler bias is −a/(2n) for linear forcing, with an additional a/(6n²) for quadratic forcing. Compare biases across grids. Each effect must reach 0.5 in endpoint units to count. Insufficient means neither passes that practical cutoff. It does not estimate statistical significance or uncertainty about the population.

Mendel validates a closed Gauss genome and develops a 5 × 5 × 7 spring lattice with three held sensory sites and seven motor lanes. The Cajal stopping runtime sends pulses through tissue, combines held displacements through 27 overlapping receptive fields and drives motor pulses through the remaining layers. The largest available output wins, with exploration during practice. Plastic contacts learn from the final reward or the next predicted value less the price. No answer table, forced first probe or external controller in the live arm. The body disconnects spent sockets and enforces the budget. The bench supplies pulse calibration, summaries and reward. Only training gets labels. The frozen command displays the independent reference after the decision.

The Node worker allows reads of three source modules only, blocks and counts socket and fetch calls, and has no hive imports or planner channel. Each save is at a completed world boundary. Verification regrows all founders and compares every recorded JSON artifact, including trace digests. This is a local specialist lead. It has no general inference, free-form conversation, or separate capability-gap detector.
