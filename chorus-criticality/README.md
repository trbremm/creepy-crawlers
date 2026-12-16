# Can overlapping harmonics hold a volume at the edge?

[Prediction](../log/2026-12-16/2233-prediction-overlapping-harmonics-against.md) · [Results log](../log/2026-12-16/2325-overlapping-harmonics-do-not-hold-a-volume-at.md) · [Card](../mendel/chorus.py) · [Volume](../volumes/chorus.py) · [Route](../pandora/chorus.py) · [Toy](../docs/volume/chorus.html) · [Round 2: ladders](../chorus-ladder/README.md)

Owner, 2026-12-16 23:31 Amsterdam: *our criticality has too much inertia ... I think a big explosion would happen if many different harmonics could neatly overlap and guide boundaries to sustain productive criticality.*

## What ran

A cloud of N points in a unit cube, each linked to its 12 nearest neighbours with signed weights averaged over the neighbours, the link matrix scaled to spectral radius 1. Each tick x' = tanh(g · Wx + bias + A·b·v + noise). The input bit b arrives at a loudness A that switches between quiet (0.15) and loud (1.5) every 1,500 ticks. Mendel writes the card (cloud and harmonics as pitches), Pandora runs it (`--test chorus`). There is no hive, no LLM and nothing with a vote. A linear reader is fitted afterwards on one stream and scored on a fresh one. It measures how much of the last 30 bits (memory) and of the last 10 neighbouring-bit parities (parity) the volume keeps. The score is memory + parity, averaged over four windows: the first 300 ticks after a switch and the last 600 before the next, in both quiet and loud.

Thirteen ways to set the gain g. **fixed**. **homeo slow / fast**: each point pulls its own effective gain g(1 − x²) toward 1 (the edge), with time constants of about 1,000 and 30 ticks. Harmonic arms keep log g = log(centre) + spread · H, where H has unit variance:
- **time**: the whole volume breathes at 4 Fibonacci periods.
- **space**: a static moiré of 4 plane waves.
- **moving**: the same 4 waves travelling at the 4 periods, so boundaries sweep.
- **moving_comm**: periods 200 to 800, so the pattern repeats.
- **eigen**: the volume's 4 lowest graph-Laplacian modes, each at its own period.
- **parity of the input** (walsh): gain set by parities of the last six input bits times a spatial wave.

Controls:
- **shuffled**: moving, with the points shuffled, so the spatial coherence is gone.
- **incoherent**: each point beats at the same 4 periods with its own phases.
- **noise**: matched-variance white noise.
- **walsh_indep**: walsh driven by an unrelated bit stream.

Stages:
1. Select centre gain (1 to 3) and spread (0.05 to 0.6) per arm on seeds 1–3 at N = 1,000 (867 runs).
2. Test fresh on seeds 4–6.
3. Repeat at N = 4,000 and 16,000.

Every harmonic arm was also tested at a real moiré (centre 1.5, spread 0.3).

## What happened

**One steady gain wins, at every size.** Selection put every harmonic arm at its smallest spread (0.05), the nearest thing to fixed. Fresh seeds, score out of the same 40 questions, mean ± sd over 3 seeds:

| Arm (centre 1.5) | N = 1,000 | N = 4,000 | N = 16,000 |
|---|---:|---:|---:|
| fixed | 16.67 ± 0.38 | 17.09 ± 0.91 | 17.07 ± 0.50 |
| static moiré, spread .3 | 14.93 ± 0.27 | 14.42 ± 0.76 | 15.35 ± 0.36 |
| parity of the input, .3 | 13.71 ± 0.11 | 14.97 ± 0.10 | 15.16 ± 0.35 |
| parity of unrelated bits, .3 | 10.67 ± 0.06 | 11.80 ± 0.13 | 12.00 ± 0.37 |
| shuffled moiré, .3 | 10.51 ± 0.03 | 11.49 ± 0.28 | 11.69 ± 0.03 |
| moving moiré, .3 | 9.47 ± 0.15 | 9.93 ± 0.25 | 10.21 ± 0.14 |
| breathing in time, .3 | 9.26 ± 0.72 | 9.17 ± 0.21 | 9.10 ± 0.88 |
| homeostasis slow | 6.85 ± 0.34 | 8.90 ± 0.86 | 9.47 ± 0.46 |
| homeostasis fast | 6.78 ± 0.13 | 7.47 ± 0.24 | 7.71 ± 0.32 |

The gap between fixed and the moving moiré stays about 7 at every size (7.2, 7.2, 6.9). Going big did not open a door. The reader reads 300 points at every size, so these scores compare arms, not sizes.

**Sweeping boundaries cost more than scrambled ones.** At spread 0.3 the coherent moving moiré scored below its own shuffled copy at all three sizes (9.5 vs 10.5, 9.9 vs 11.5, 10.2 vs 11.7). The boundaries are doing something, and it is harmful: a band of high gain travelling through the volume rewrites what the band passes over.

**The harmonics do remove inertia, and pay for it in level.** Score gained from the first 300 ticks after a switch to the settled end (late − early, N = 16,000): fixed +1.8 quiet / +0.3 loud, slow homeostasis −1.5 / +1.8, **moving moiré 0.0 / −0.1**. The moving moiré feels no switch at all, but it holds about 10 instead of 17.

**Information is lost, not just moved.** A reader that also sees each point's state times its current gain offset recovers about 1 of the 7 (moving 10.2 → 11.3 at 16k). For parity of the input this reader is unfair: the gain itself is a parity of recent bits, so the reader is handed the answer. With the plain reader, parity of the input at spread 0.05 scored 16.52 vs fixed 16.67 on fresh seeds.

**What "edge" means here.** The steady gain of 1.5 finds its own edge. In the quiet world, saturation pins its Lyapunov exponent at −0.007 and its Jacobian radius near 1. In the loud world, no gain between 1 and 3 gives more than 12.7, and the gain that puts the loud world at the edge (about 2.7) wrecks the quiet one. Slow homeostasis holds every point at effective gain 1 and Lyapunov ≈ 0 in both worlds, and it is the worst arm. **Being at the edge was not what made the volume productive.** Across all 867 selection runs, the Spearman correlation with the quiet settled score was:
- spectral radius of the Jacobian at a settled moment: −0.71
- Lyapunov exponent: −0.70
- dynamical zeta at 1, −log|det(I − J)|: −0.11 (it does not rank them)

Spatial harmonics leave local pockets of radius 1.17–1.33 (fixed: 1.10).

## Predictions, plainly

- P1: slow homeostasis dips after switches. **Only into loud.** The dip is larger than fixed's (1.8 vs 0.3 at 16k). Going into quiet it does not dip.
- P2: fast homeostasis has no dip but a lower level. **Yes.**
- P3: the moving moiré keeps the Lyapunov exponent near 0 with a smaller dip and lower memory. **Smaller dip and lower level, yes.** Its loud Lyapunov exponent was −0.17 to −0.20, closer to 0 than fixed's −0.26 to −0.30.
- P4: shuffled matches moving. **Wrong in the other direction:** the coherence hurts.
- P5: breathing in time is the worst harmonic arm. **Yes**, tied with noise.
- P6: parity of the input raises parity capacity, the unrelated-bits control does not. **Yes** for parity capacity: 4.4 vs 2.0 at spread .3. Not in total score.
- P7: space arms gain on time-only as N grows. **No.**

## Replay

```
python -m pandora grow "<owner sentence, see pandora/chorus.py GOAL>" --body Frankenbolt --test chorus --out my-chorus
python -m pandora verify chorus-criticality
python -m volumes.chorus_export && node volumes/check_chorus.mjs
```

About 25 minutes on 4 cores. Set `CHORUS_SIZES=4000` to skip 16k.
