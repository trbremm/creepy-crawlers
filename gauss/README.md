# Gauss at a two-measurement bench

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
