# How much fits on a wing?

Open docs/argiope/play.escher-wings.html#ink. The page replays recorded
seed 11 Comet prints. The canvas mounts and mirrors them. Body, captions
and paper are separate. The PNG strips show the bare masks. Each progress
strip runs through 0, 8, 24 and 48 turns. Early cut strips compare neither,
DaVinci to Escher, Escher to DaVinci and both. From triad onward they show
free, wrong, guided blocks of four and guided alternation.

## Reproduction from the repository root

Use the repository Python environment with NumPy, Node with permissions,
and Playwright with Edge on Windows for the browser checks. Run these
commands in PowerShell. Use fresh output paths for scratch trials.

```
python -m pandora.ink_duet escher/ink/reach
foreach ($d in 'pilot','fork','even','guard','triad','tiles','relation','future') {
    python -m pandora.ink_duet "escher/ink/$d" $d
}
foreach ($d in 'triad','tiles','relation','future') {
    python -m pandora.ink_offsets $d
}
python -m pandora.ink_plate
python -m pandora ship build
python -m pandora.check_ink_duet
```

Pilot uses Comet 11. Other panels use Comet and Reed with 11, 29 and 47.
In each folder plates.json saves Comet 11 proposals and lossless deflated
byte masks. scores.json records every panel. Offsets replays the selected
study from fresh restricted Node processes, checks each score, centerline
coverage and the complete Comet 11 record, then shifts crop origins through
every sampling phase. Margins outside the drawing absorb the crop.

## Who supplies what

DaVinci's graph comes from the supplied pixel wing. The studio reuses
Mendel's artist board and frozen Voice contacts for the nib round trip
and Escher's signed gap operations. Both hands use paper components.
DaVinci favours large spaces and short joins. Escher favours clearance
and balance. Supplied geometry, branching, ranking, timing, scheduling,
questions, pressure response and print mechanics control the drawing.
No learned guide or new learned artist policy is claimed. No LLM is in
the action loop. The repeated choices are recursive through the print.

The initial pressure support sets the exact budget, 15,008 occupied pixels
on Comet and 13,968 on Reed. Union takes maximum pressure and a histogram
selects the highest values with raster order ties. Each extra branch
therefore thins other marks. Original sampled centerlines act as audit
points. A tile is dark with at least one third ink. Count four-connected
white components away from the border of area at least 12 print pixels.
Half, third and quarter scores are stored in that order. This can reward
accidental subdivisions. It measures neither visual preference nor biology.

## What changed

Pilot draws chords. Reach lengthens joins. Fork gives every hand three
rays and keeps 48 actions. Even widens the new nib. Guard raises the
minimum pressure inside existing veins while keeping the initial mask.
The first five studies compare private prints, directional cuts, mirrored
messages, two solos and open exchange. Private prints have their own
budget, and the final union always has the single shared budget.

The next four studies start from guard. Free has full communication
without advice. A 4 suffix means four turns per hand in a block.
Both solos receive advice. Last receives it only at turn 48.
Triad tries local sparseness. Tiles asks which 4 by 4 squares contain
five ink pixels. The active hand takes a weak pixel from a square with
at least eight and adds it at a supported site in a requested square.
The donor cannot break a third-scale line or remove an original pin.
Corrections affect the next observation. The pressure field is freshly
printed on every turn. Relation requests only when the four side
neighbours belong to at least two open groups around the eight-tile
ring. Wrong mirrors the addresses. Future instead ranks eight possible
forks by the hand's cost divided by the square of one plus the smallest
predicted child clearance. Wrong rotates the forecasts by four choices.

| Six panel means | Third | Quarter | Quarter, all origins |
|---|---:|---:|---:|
| Alternating without advice | 111.67 | 76.33 | 75.39 |
| Local sparseness | 111.67 | 76.17 | 74.70 |
| Five marks | 111.00 | 72.00 | 74.90 |
| Separation | 111.67 | 79.50 | 75.70 |
| Separation with mirrored advice | 111.67 | 76.33 | 75.38 |
| Separation on final turn | 111.67 | 79.33 | 75.53 |
| Blocks without advice | 111.00 | 78.50 | 75.31 |
| Blocks with separation | 111.00 | 80.33 | 75.41 |
| DaVinci with separation | 111.00 | 81.17 | 75.49 |
| Escher with separation | 110.50 | 77.67 | 74.00 |
| Forecast | 110.00 | 72.83 | 74.23 |

The improvement depends on print registration. Origin shifts and seeds
share the same specimens. These exploratory comparisons do not establish
statistical significance, general transfer or a need for a recursive guide.
