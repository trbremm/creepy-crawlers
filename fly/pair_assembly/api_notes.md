# Assembly trial B

The bisector of the two measured headings gives both birds the same horizontal cruise direction. The horizontal displacement supplies an independent correction along the line between them. The correction changes sign at 9.5 cm. Increasing distance increases inward drive, while rapid closure reduces it before the birds overshoot. Each bird stores its initial height and previous gap. Vertical speed damps altitude correction. The frozen board supplies horizontal flow braking and attitude control.

One development invocation used the supplied live-body arena: node arena.cjs pilot.cjs. Both cases passed on the first version. Final-window occupancy was 100% in both. The distant pair travelled at least 32.89 cm with minimum spacing 9.50 cm. The close pair travelled at least 32.71 cm with minimum spacing 5.00 cm. Both final mean velocity cosines exceeded 0.99999. No alternate simulator runs or subsequent pilot changes.

These two cases share a checkpoint. Other checkpoints and disturbances remain untested. The distance sensor is ideal, and differencing it assumes measurements are clean. Coincident positions supply no radial direction. The cruise bisector is ambiguous for exactly opposite headings.
