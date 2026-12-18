# Does an elastic bridge balance a stronger side?

Start at 58686dbf6. The [paired Compass](2325-compass-hemispheres.md)
read only a first arrival and lost the strength of opposing proposals.
L10 suggested [testing both directions](1000-paired-turns.md).
The [opposite-motion study](../2026-12-13/0240-vision-ladder-rung-5b-a-figure-by-its-opposite.md)
warns that magnitude can lose the distinction of interest. I predicted
that equal opposing drives would look quiet in the middle but move
nearby planes. If exchange itself balances decisions, isolating the two
faces should restore dominance.

## Same geometry three times

The Mendel card repeats a persistent five by five by seven Voice mesh
at three levels. Opposite faces receive inquiry displacements, local
motor vectors, or the six errors between each side's predicted and
measured Chorus increments. Local contacts update predictions from
the preceding motor wave. All three meshes return pressure from the
two planes adjacent to the middle to the next inquiry. Port assignments,
gain, damping, timing and the prediction rule are supplied. The original
vote and motor combiner still operate. This extends the two Compass
copies with feedback. It does not duplicate each physical receptor or
replace every operation inside a copy.

## Forced response

The isolated sweep used 12 cycles at each period. At all ten periods,
the middle was silent under equal, opposite drive. Opposed motion was
measurable on its neighbours. Quiet inputs produced neither. Swapping
input sides swapped the measured amplitudes. Define imbalance as the
absolute difference in RMS amplitudes divided by their sum.

After noticing a minimum at six input samples I reran longer trials
with 360 samples to settle and 360 to measure. Under in-phase inputs
of 1 and 0.4 the near planes gave 0.09388 and 0.09443 RMS. Imbalance
was 0.0029, versus 0.4495 with central bonds removed. Their correlation
was only 0.399. Equal amplitude does not imply synchrony. Delaying the
weaker drive by one sample gave 0.0055. Advancing it gave 0.3147.
Halving both input strengths gave 0.5785. At periods three and four
the connected bridge did worse than the cut in the original sweep.
These are forced responses. No six-sample clock was installed in the
body and no specific biological rhythm or endogenous harmonic is inferred.

## Closed loop

Use the same 220 sensor packets per trial in duration, with movement
changing subsequent samples in the two calibrated Compass profiles.
Each arm uses seeds 71, 83 and 97 on both profiles. Keep the earlier
fading bids. A conflict is a disagreement on the inquiry port before
the joint vote. Compare absolute win-count difference divided by
total disputed wins per trial, then average the six ratios.

With returns connected, disputed wins split 93 to 77, with mean
imbalance 0.125. Disconnecting all returns gave 77 to 5 and 0.870.
Cutting the centre of just the three new meshes left 89 to 66 and
0.154. The old shared vote remained intact. Disconnecting the sensory
return alone gave 0.359. Removing the direct descending contribution
alone gave 0.168. Swapping the two brains reversed the tallies and
preserved reported travel on all six trials. The active loop also
produced 96 rolls versus 17 with silent returns, so this is not a
matched-activity test. Dispute counts are correlated within a run.

Resetting the new fields at every sample gave 0.915. Clearing just
displacement and velocity while retaining accumulated spring load gave
0.912. Keeping motion and disabling the new fields' load updates gave
0.146. Freezing only the new local prediction weights gave 0.128.
Persistence of motion is the strongest distinction in these controls.
The comparisons do not distinguish oscillation from ordinary persistence
of a delayed signal. The cut also changes mechanical boundary conditions.

## Asymmetric sensory contacts

The two brains keep the same raw telemetry and their existing Chorus
readers. Change the projection of each sensory prediction error onto
the ascending mesh. The first three contacts receive acceleration,
the other three rotation. One side uses weights 1.2 and 0.8, the
other uses 0.8 and 1.2. This preserves total conductance per channel
and across each side. It need not preserve energy. Compare exchanging
just the contacts with exchanging both brains and their contacts.

In a separate test the weights stay equal. Delay the first side's
rotation and the second side's acceleration by one packet. Reverse
the delay pattern with all practice and motor signs unchanged.
One packet is roughly 100 ms here, with jitter. These are exploratory
interventions on the same six worlds, not a held-out optimization.

| First half (Yin practice) | Second half (Yang practice) | Disputed wins | Mean imbalance |
|---|---|---|---|
| Equal | Equal | 93 to 77 | 0.125 |
| Stronger acceleration | Stronger rotation | 125 to 71 | 0.260 |
| Stronger rotation | Stronger acceleration | 106 to 78 | 0.142 |
| Earlier acceleration | Earlier rotation | 106 to 77 | 0.156 |
| Earlier rotation | Earlier acceleration | 139 to 74 | 0.299 |

Both strength and timing changed who prevailed, but the preferred
orientation reversed between interventions. No asymmetric arm was
more even overall than equal wiring. On Yin seed 71 alone swapping
just the contacts took 30 to 9 to an even 14 to 14. Moving brains
and contacts together reversed wins and preserved the sequence of
roll frames and rounded headings across all six worlds. Try a new
arena with selective sensory corruption before claiming any advantage
from specialization.

## Reproduce

    python -B -m pandora.cord
    python -B -m pandora.cord --phase
    python -B -m pandora.cord --controls
    python -B -m pandora.cord --material
    python -B -m pandora.cord --asymmetry
    python -B -m pandora.cord --lag
    python -B -m pandora.cord_report
    python -B -m unittest pandora.test_cord pandora.test_hemispheres pandora.test_compass

See the [sweep and bodies](../../pandora/results/cord.jsonl),
[phase probe](../../pandora/results/cord-phase.json) and
[additional cuts](../../pandora/results/cord-controls.jsonl),
[material controls](../../pandora/results/cord-material.jsonl),
[connection weights](../../pandora/results/cord-asymmetry.jsonl)
and [delays](../../pandora/results/cord-lag.jsonl). Offline
only, one mesh geometry. Fresh-process replay checks wave state and
subsequent choices. This is a [lead](../../debt/pool/2026-12-18-oscillating-compass-bridges-balance-uneven.md).
