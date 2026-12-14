## 2026-12-14 11:15 — Can stripe width teach a moire detector two opposite windows


Solo isolated simulation at 518229e with existing local edits. Queue #141 closed.
The hive compiler supplied meaning (01:50). Instead of adding another frequency
to its vocabulary, ask whether one pair of physical transmission patterns can
already expose a missing distinction to a learned mask. No external data.

Two binary gratings, 64 and 65 cycles, independent phase dials on 16 stops.
Accept offsets within one step of either 0 or 8. Also try just the window at 0.
Average transmitted light in 16 equal bins. Learn a signed mask by subtracting
the negative class mean from the positive mean and center at their midpoint.
One example per offset at random common phases for seeds 11,29,47. Test all
240 remaining pairs per seed. No search. Ties reject. Compare half and quarter
open stripes with addition and total light. Save first misses and masks in
volumes/results/moire_width.json from python volumes/moire_width.py.

Principle: at half duty opposite shifts complement each other. Their mean
should erase the two-window signal, though one window may still work.
Narrow openings leave gaps between opposite copies. Predict quarter duty
beats half on two windows in every seed with >=95% balanced accuracy.
Rival: finite bin edges or absolute phase supply the decision. Check all
pairs, opposite averages and shifted labels (move both windows two steps).
Stop after this grid. If the narrow mask fails, inspect the nearest boundary
before proposing more channels. This tests computation and a learned linear
detector separately from pure passive overlap.
