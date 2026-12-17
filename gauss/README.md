# Gauss at a two-measurement bench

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
