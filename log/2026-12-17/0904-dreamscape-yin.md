# Separate descriptive check on Yin

Yin often moved under 1 mm in 100 ms while powered. Is that common to
all rooms, or concentrated where the surface resists rolling? Predict
more such ticks on sand than on a still floor. Compare Yang alongside
Yin. Room, starting state and motor parameters co-vary, so this cannot
identify a cause. Reuse the saved Dreamscape round summaries.

Sand failed to explain the pattern. All eight 60-round snapshots show
Yin at the minimum x and y limits with drive into both walls. Lookup wall
stall found no match. Use the same rolling twin. Move only the starting
position to the centre. If the walls are stopping a working drive, expect
more travel, and if the bias persists expect a return to the same corner.

## Paired placement · lead

[Data](../../pandora/dreamscape_corner.json) · [test](../../pandora/dreamscape_corner.py)

On both still floor and sand, 79 of Yin's 80 rounds had 180 powered steps
under 1 mm each. Yang had zero such rounds on still floor and 14 on sand.
The sand excess for Yin was only 78 ticks out of 14400.

Resume Yin every 60 rounds through 480. Same next seed, applied roll,
velocity, time, brain and observation in each pair, changing only position
in the simulator. The original-placement controls reproduced all seven
available next-round measurements. Round 481 is a new continuation.
In all eight original placements every tick stayed below 1 mm while powered.
From the centre Yin travelled 15.2 to 17.1 cm in 18 seconds and finished
against the minimum-y wall all eight times, within 1.9 cm of the minimum-x
limit. Four ended within one micrometre of both limits. Contact constrains
a functioning drive. Why it keeps heading that way remains open. These are
snapshots of one simulated life, selected after seeing the stall counts.

~~~powershell
python -m pandora.dreamscape_corner spawn/local/Dreamscape-Night
~~~

Alternatively use the standard night-replay folder from the morning log.
No live animal, genome or saved state was edited.
