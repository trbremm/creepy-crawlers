# Do pressure walls mix two rhythms?

Owner "Voronoi + moire?" from a10d955cb. Interpret two crossed pressure gratings as two clocks scanned across a sheet of identical, independent junctions. Lookup L32 warns that pressure conveys limited information. Pandora growth's stable identity tool does not supply this measurement. Reuse [power cells](2327-voronoi.md) and [the slip idea](../2026-12-13/1624-vernier-world-results-the-slip-is-the-beat.md).

Before running. At each point push the two side chambers separately or together from rest. Subtract the sum of the two single responses. Predict zero interaction for straight walls. The moving three-way intersection should produce a component at the difference of the spatial frequencies before any learned readout. Shift one grating by half a cycle to reverse that component. A frozen pupil might change a decision near a boundary, but a nonlinear readout alone could show a fringe. Compare against identical single responses added after measurement. No benefit or learned frequency skill assumed.

## A slow fringe in the wall

![Measured pressure sweep](../../gauss/moire.png)

The 64 by 64 sweep maps independent exposures of one junction from rest. Each imposed pressure is 0.11 times one plus a cosine. Spatial cycle vectors (7,1) and (8,-1) give a difference (1,-2) and sum (15,0). The gauge is 42 times fractional contraction. The last panel averages the interaction along equal relative phases and uses its own contrast. The simulation supplies geometry and drives. Fourier analysis is external.

The difference cosine coefficient was -0.00548856 before any pupil. Subtracting both singles left it intact. Reversing one input by half a cycle flipped its sign. Halving both drives on a 32 by 32 sweep gave -0.00137214, one quarter. Straight wall interaction stayed below 1e-10. The sum component was as large as the difference.

With a shared first gauge and the joint versus added second gauge, frozen pressure-value pupils 11, 29 and 47 changed their first second-look request on 28, 36 and 40 of 4096 exposures respectively. Even the additive control produced a strong fringe in the binary decisions. Those grid points sample a surface, not independent animals. No training or payoff tested here.

## Continuous walls

With chamber state carried across ticks, measure the last of ten 128-tick periods. Seven and eight cycles produced a one-cycle amplitude of 0.001603 against primary amplitudes near 1.4. Seven and ten produced 0.004450 at three cycles, leaving about 0.000002 at one. Straight walls stayed below 1e-10 and reversing one drive reversed the beat within 1e-6. This test ends at the gauge. Next separate learned use from threshold mixing by removing only the difference component on held-out noisy drives.

Replay from repository root with Node and Python.

    python -m gauss.moire
    python -m gauss.moire --size 32 --amp 0.055
    node gauss/moire_flow.mjs
    python -m gauss.moire_plot

See gauss/moire.json and gauss/moire_flow.json for recorded outputs. Plotting uses Playwright and Edge.
