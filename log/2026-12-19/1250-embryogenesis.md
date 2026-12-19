# Embryogenesis from competing pressure fronts

Simulation lead on Yin and Yang. No hardware, user state or server changes. Start at 45766acb8. Preserve the open-medium experiment at 2bc535b54.

## Question and prediction

Would pressure growing from sensory and action boundaries organize itself into one controlling center or two large regions without a prescribed axis? If so, expect an interior path concentration whose removal attenuates sensory control of movement more than a similar cut elsewhere, or a stable balanced pair without asking for two clusters. Check whether ordinary geometry gives the same answer.

Lookup found no combined growth supplier. Reuse Kraken's pressure step and Symphony's rolling twin floor, not its cord or hemispheres. L208 and the [Voronoi onset study](https://github.com/trbremm/creepy-crawlers/blob/d90a03f24/log/2026-12-19/0128-onset.md) motivated an independent functional cut. The [Kraken moiré control](https://github.com/trbremm/creepy-crawlers/blob/9e867bf23/log/2026-12-18/2238-kraken-moire-loop.md) motivated a frequency test. The Oppenheimer night reference preserves individual state across a checkpoint. The sparse workbench brief helps retrieve evidence but cannot write this genome. Manual extension of Mendel's validated vocabulary and the Pandora simulation port was required.

## Supplied mechanism

An 8 by 8 by 8 medium starts with 21 input and 11 output sites sampled without replacement on its skin. Ports for acceleration, gyro, attitude, planar velocity and position, encoded effort and light feedback share the same rule as the two motor coordinates, two RGB requests and three display channels. Display requests have no feedback beyond the modeled lights. The motor encoder projects the first two output pressures to a continuous vector. Unlabelled initial phases supply spontaneous activity. There is no task score, target route, bilateral pairing or inside controller.

Each live site holds two signed pressures and an energy gate using kraken/pressure_only.mjs. Three propagation substeps precede a local predictor update. Delayed neighbor alignment changes the conductivity of incoming bonds. The genome also supplies persistent bond weights, moving means, error traces, topology and a scheduler. This is a pressure volume with plasticity and developmental state, outside the stricter pressure-only claim.

Each body has 32 additional founders. Place them near the surface, centrally or at random with identical contacts and initial material. Every four samples the four strongest neighboring bids recruit empty sites until 384 live sites at sample 320. The score adds local prediction error and cancellation pressure at two scales. Each scale compares mean amplitude with the magnitude of the mean wave. The second uses slower overlapping neighborhoods. This tests recursion across two scales only. The shared birth quota is supplied resource allocation. No growing site knows the results of the analysis.

## Centrality and bilateral test

Run python -m pandora.embryogenesis SEED with 727, 829 and 937. See pandora/results/embryo-SEED.jsonl. Each condition has two 380-frame lives per seed. The two bodies have separate floors and exchange delayed lamp reports. Matched random inputs diverge with movement. The friction schedule and sustained-turn model are approximate.

At tick 360 use average reciprocal travel costs from the directed contacts. Locate the busiest patch of non-port sites by weighted shortest paths between input and output ports without using position. A patch includes its immediate non-port neighbors. The sham removes the same count greedily matched by degree, depth and birth time. In a separate process restore and replay the final 20 frames exactly. Compare the RMS change of motor pressure with and without sensation under each removal. Positive loss means less response. Negative means more. This is sensitivity to a short fixed tape. The intervention preserves historical activity in surviving tissue.

All six outside starts connected 384 sites. Their busiest patches were on or one cell under the skin. Mean loss was 1.13% versus −1.66% on sham cuts. The largest loss was 7.96%. Three Louvain runs on each largest component found 9–13 communities. No case returned two regions each with at least 35% of all tissue. Community count depends on resolution and cannot rule out functional laterality. The mean sum of shortest path traffic through the selected patch was 5.14% of total site traffic versus 5.76% for random frontier growth. We did not find a reproducible central controller.

| Initial or growth condition | Mean 5 cm cells visited | Mean depth of busiest site |
| --- | ---: | ---: |
| Surface | 12.8 | 0.50 |
| Inside | 14.3 | 1.83 |
| Uniform | 14.5 | 0.83 |
| Random frontier | 14.3 | 0.83 |
| Synchronous birth and frequency | 27.0 | 0.33 |
| Amplitudes replacing cancellations | 17.0 | 1.00 |
| Fine cancellation alone | 12.5 | 0.67 |

Removing the coarse contribution changed an average of 53.5 occupied addresses per life. Coordinated growth and superior exploration are separate questions. The synchronous control traveled over more distinct cells than the outside version.

## Living Voronoi territories

In the open-medium trial Voronoi areas were measured only after growth. On six further bodies almost all adjacent pressures synchronized. I added a local travel-time front, one hop per tick. The fastest arriving source lends its frequency to the receiving site. Different territories retain 12% of the usual cross-boundary conductance. These rules and random source frequencies are supplied. Region shapes, overlaps and the subsequent pressure patterns depend on growth. The graph analysis independently recomputes weighted distances.

Run python -m pandora.embryogenesis SEED territory open localSpin on the same seeds. See pandora/results/zones-SEED.jsonl. Fully opening seams keeps frequency inheritance. LocalSpin keeps narrow seams and each site's original frequency.

The busiest point moved deeper on average (1.67 layers versus 0.67 with seams open). Five of six bodies connected all sites. One Yang had a 383-site component. The partition found 19–24 groups. Removing the busiest patch produced a mean loss of −0.15% against −0.70% for sham. There was no dominant center. Mean sensory influence on motor pressure was 0.0029 RMS versus 0.0071 with open seams. The territorial bodies visited 19.8 cells versus 23.5 open and 12.0 with local frequencies. This comparison reuses development seeds.

## Where did waves interfere?

Run python -m pandora.embryo_waves territory open outside. See pandora/results/pressure-gates.jsonl. Earlier envelope-only outputs are preserved under embryo-waves and zones-waves. For seeds 1031, 1069 and 1091, observe the last 128 of 448 samples. Estimate neighboring carrier peaks in the first 64. If they differ by 2–12 frequency bins, predict that difference in the second 64. Compare one bin higher. A synthetic detector test includes equal and unequal carriers. Shared edges and windows are dependent observations.

With territory boundaries 665 of 5067 adjacent pairs qualified. The envelope of the sum peaked at the predicted difference for 413 pairs versus 51 at the offset. Coarse neighborhoods gave 323 of 499 versus 49. Opening seams left only 8 of 4956 fine pairs eligible. The original open medium had zero of 4827. Mean cancellation pressure across territorial seams was 0.153 versus 0.0045 inside. At neighborhood scale it was 0.0348 versus 0.0128. The sum is an evaluator calculation, so also check a signal already inside the tissue.

The pressure energy gates at both endpoints had a dominant difference-frequency peak in 631 of 1330 endpoint readings versus 90 one bin higher. All six lives favored the predicted bin. Using neighborhood frequencies instead gave 500 of 998 versus 84. These counts reuse endpoints. They support local beating in the living tissue. They do not establish an independent harmonic organ, exact fractal scaling, visual spatial fringes or use of the beat in motor decisions. The supplied seam permeability and oscillator detuning matter.

Run python -m unittest pandora.test_embryogenesis pandora.test_symphony with Python 3.13, NumPy 2.5.4, NetworkX 3.7 and Node. Tests cover invalid genomes, matched placements, a frozen plasticity control, exact separate-process continuation during growth, synthetic detector inputs and the existing Symphony path. No density sweep, real transfer or independent qualification. Next exchange the slow gate signal with an amplitude-matched phase shift while preserving carrier inputs, then measure whether the sensory response of the motors changes.
