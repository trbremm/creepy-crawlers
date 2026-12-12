## 2026-12-12 15:56 — The sandworm listens between steps


[Initial prediction](1550-prediction-for-bolt-listening-to-a-thumper-in.md) · [Winding prediction](1557-prediction-for-a-small-fourier-listening-shelf.md) · [Play](https://trbremm.github.io/creepy-crawlers/bolt/taps.html)

On base d4a5d654. Run node sphero/check-winding.cjs, node sphero/check-thumper.cjs and node sphero/check-taps.cjs. All results below are simulated. No hardware commands.

## What arrived at the worm

We kept the tap toy's four-way search, exact own pose, motor servo and rolling twin. The visitor plants the source. Only the signal generator and display get its location. The thumper emits a continuous tone with a once-per-second swell. Each 20 ms physics tick samples it at emission time equal to the current time minus distance divided by an illustrative 4 m/s. A phase-continuous pitch change can occur in the middle. Movement changes the next sample. The receiver has no access to the true pitch, range or schedule.

Fixed replay at 10 Hz with a 0.2 m/s approach gave +0.501 Hz, rest gave zero and retreat gave -0.501 Hz. For 24 live directions at 55 cm, endpoint within 15 cm, a matched phase receiver scored 24/24 on smooth, uneven and equal gain. Loudness alone scored zero on the last two. Removing propagation delay gave zero on equal gain and identical paths for two different sources. The model omits reflections, dispersion, motor noise, packet jitter and pose errors. It cannot say whether real sand or a sofa carries this signal.

## Learning the mismatch online

The handwritten estimator remembers one frequency error. During the stationary interval after each move it adds 95% of the residual phase change over one second to the estimate in Hz. It subtracts this rate from future phase increments. The search compares accumulated corrected phase across its stops. A learned replacement would inherit phase increments and motion context and must preserve approach and retreat signs on unseen clock changes.

For fixed offsets of ±0.05 Hz startup calibration improved 10/40 to 40/40 across 20 directions per sign. In the first switching comparison only the adaptive arm paused for 1.1 s instead of 1 s. Startup scored 7/24. With all pauses matched at 1.1 s the fresh 9-round comparison below supersedes that figure. Only startup gets an extra two seconds before the first measurement. The continuous control updates 20% each 100 ms including motion. The different gains and windows mean this comparison alone does not isolate timing.

| Equal gain, 9.95 to 10.05 Hz at 17 s | Startup | Continuous | At pauses |
| --- | ---: | ---: | ---: |
| 24 bearings, 57 cm, 9 rounds | 4 | 8 | 24 |
| 48 grid points, 9 rounds | 6 | 7 | 43 |
| Same grid, 13 rounds | 7 | 7 | 48 |

The 9-round search fell short near corners. The toy now permits 13 rounds. Worst grid miss fell from 18.5 to 10.3 cm with adaptive tuning. This last grid was used for development. The simulation precomputes the closed loop then plays it back. The segmented tail and slowed visual ripples are illustrations.

## Five small Fourier chains

An isolated geometric reference, hand wired. At 50 Hz the same real sample fans out to each cell. Each cell also gets the previous tick's two-component arrow from the preceding cell through a rotation of 2 pi k/50. The first cell gets no predecessor. The open end drops old history. After j cells the output sums the last j samples rotated according to their age. Reversing the orientation conjugates the output. The 50-cell tips read five Fourier coefficients from 8 through 12 Hz in the frame of the newest sample.

Fixed replay of simultaneous 8 and 12 Hz tones recovered amplitudes 1 and 0.6. A straight chain lost both. Compared with direct sums at every tick, errors stayed below 1e-11. Quiet flushed all cells in 50 ticks. All three pitches near 10 Hz lit the same strongest dial. The worm uses the fifth cell of the 10 Hz chain every five ticks, accumulating the signed angle between consecutive arrows. The phase keeps information the winning dial loses. Disconnecting the long tails and side chains preserved the tested hunt. This establishes a topology for selected coefficients. No training or general FFT speed claim.
