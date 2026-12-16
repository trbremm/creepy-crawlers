# How long does Frankenbolt remember a wave?

[Prediction](../log/2026-12-16/0000-development-prediction.md) · [Results and paired intervals](summary.json) · [First inheritance cards](birth-1.json) · [Growth law](../volumes/somatic_buds.py)

## What grew

Genotype and phenotype now grow independently. The 107 founder springs can write a dot on either arm of Mendel's unary strand. Separately, each spring accumulates the absolute plastic change lost to clipping, retaining 98.5% per tick. The strongest qualifying site per animal and feedback update adds one node and two initially neutral springs and discharges its pressure. At 64 nodes further attempts are counted. The sprouts can sprout. The local trigger, competition and cap are supplied by the experiment.

Every new spring contributes to reciprocal exchange through its endpoints. Each has unit mass and stiffness multiplier, its own displacement, velocity, fast and slow traces, resting bend and pressure. The original sensor faces, genome attachment map and 48-site motor field stay fixed. New tissue feeds back through mechanics. Its rest state affects overflow, with no additional direct motor port. The dynamics use incidence and node degree. The earlier molt's perpendicular geometry is reconstructed from the edge sequence for measurement. Distances and collisions do not govern coupling. A repeated bud can share a geometric position.

## Scale and limits

Each 96-exposure screen used 2,048 families, two independent initial bends, four growth combinations and the same recorded mobility discrepancy from the earlier simmer twin. The material receives new waves from that recording's seed. These are fixed-feedback calculations. At the planned 1.0 threshold **nothing sprouted**. Peak pressure was 0.793. At 0.1 all 8,192 permitted to grow reached the cap. There were 1,060,816 cap refusals. Greedy fold obstructions were retained in both screens.

A subsequent single-bend sweep with both growth mechanisms gave 64, 64, 63.96 and 26.29 mean buds at 0.2, 0.35, 0.5 and 0.65 respectively. At 0.65 the range was 12–39. In a separate follow-up with 16 more rolling families, 24 delayed exposures gave only 0.19 mean buds at 0.65. The schedules, duration, families and feedback differ. No single cause was isolated.

## Memory in rolling bodies

Sixteen families experienced opposite restraint contingencies in paired simulated bodies. Each of four generations received 24 exposures, each wave lasting 24 ticks, with 0, 4, 8 or 16 silent ticks before braking. Each body supplied its own feedback. Learning, growth, restart and tests ran without hive calls. No robot commands or selection.

The score is requested speed in mm/s after the previously restrained phase minus requested speed after the other phase. Four unfamiliar paired waveforms per family and a fresh motor field at measurement exclude coasting. A separate continuous-body probe preserves motor history. Frozen probes read the tissue through the existing recurrent field. No classifier controls movement.

| Founder treatment | 16 silent ticks, mm/s | Mean buds |
|---|---:|---:|
| Fixed anatomy and text | 0.24 | 0 |
| Text only | 0.23 | 0 |
| Tissue only | 3.99 | 47.44 |
| Both | 4.07 | 47.41 |
| Both with new tissue disconnected at test | 0.50 | 47.41 grown |
| Random attachment offset | 4.62 | 47.41 |
| Fixed displaced attachment | 2.15 | 47.41 |
| Cut genome seams | 3.90 | 46.94 |
| Clear fast activity on budding | −0.55 | 51.72 |

These are 0.1 sensitivity results. Matched attachment controls replay the time and number of local births with a random offset of 1–106 or a fixed offset of 53 modulo active spring count. This is not uniform sampling over the expanded sheet. In the both-growth arm ten of sixteen families had the expected sign in both twins. Versus fixed tissue the mean advantage was 3.82 mm/s, family-bootstrap 95% interval 2.54–5.18. Against random offsets it was −0.55, interval −1.90 to 0.77. Intervals are descriptive, with related families across generations.

| Silent ticks | 0 | 1 | 2 | 4 | 8 | 16 | 32 | 64 | 128 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Both, founder | 3.84 | 3.81 | 3.80 | 3.76 | 3.56 | 4.07 | −4.38 | −5.59 | −6.15 |

The sign reversed in all four generation averages by tick 32. The mean paired strain distance actually rose from 4.18 to 4.82 between 16 and 32 ticks in founders. Distinguishability alone does not ensure the same downstream action. The linear stiffness spectrum's participation ratio rose from about 97 to 182 for both-growth founders, while the linear decay time stayed near 24 ticks. This measures mechanical degrees of freedom, not a count of learned memories.

## Birth and audit

Only the strand and two signed values, 0.2 times resting deformation at the two original docks, cross birth. Both-growth and unit-threshold lines continue without ranking. Offspring controls replace the text with the original family text, remove the seed, remove both acquired components, exchange seeds between twins or invert seed signs. All regrow on the founder substrate. At 16 ticks the combined inheritance advantage over strand alone was +0.01, +0.16 and −0.10 mm/s in the three descendant generations. All three paired intervals included zero. Useful inherited deformation remains unproven.

The main four generations comprise 960 simulated lifetimes across treatments. The same four generations were replayed to log events. All saved lifetime arrays, write logs and offspring cards matched. Versioned partial snapshots restore the material after 12 steps. The body is reconstructed from its command prefix and the next step verified. Full late snapshots feed frozen tests. The intermediate follow-up adds 288 lifetimes and a fifth restart check.

Arrays are ordered family, treatment, twin. Screen order is fixed, genome, tissue, both. See each audit for treatment order. Event rows record animal, prior bud count, saturated springs before and after the update, then genome seams before and after. Mode rows give animal, bud count, minimum and maximum phase angle, decay ticks and stiffness participation ratio. Lifetime snapshots contain endpoints, growth ticks, pressure, strains, traces and motors' input pressure. Replay is a duplicate check, excluded from sample sizes.

From the project root with CUDA PyTorch, Node and the earlier simmer trace, run

```powershell
python -m pandora grow "Implement the proposed plan." --body Frankenbolt --test somatic_buds --out development-repeat
python -m pandora verify development-repeat
python -m unittest pandora.test_somatic_buds pandora.test_development
```

