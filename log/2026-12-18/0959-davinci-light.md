# Moving light over a living pose

Prediction on e87b86dc. Lookup found no joint DaVinci Escher job.
The Escher transfer log at 44a2a385 used aliases for plates and skull,
and the wing comparison at 1737c23b held the camera fixed. Reuse the
frozen sun alone so no anatomy aliases are necessary. If this works,
opposite lamps should exchange bright sides on both animals and leave
the pose fixed. A changed feeding count, missing seam or a lamp effect
with the pupil disconnected would contradict the design.

## Result

In Grow a body choose Faceted, toggle Escher’s lamp and move Angle.
This uses the original seed 11 sun checkpoint (4992 lessons) from
docs/escher/pupil.js at 44a2a385. Its elastic lattice runs locally
when the lamp moves. DaVinci supplies approximate outward angles,
interpolation and palettes. The settings do not feed the controller.
Only the two plan portraits use it. The background stays fixed.

Run python bodygen/check_light.py with Edge and Playwright installed.
Use python bodygen/export_sun.py to refresh the bundled dependency
with the source commit available. No training or network is needed.
Compare [above](../../bodygen/results/lamp/fish270.png) and
[below](../../bodygen/results/lamp/fish90.png) at tick 182, or
[above](../../bodygen/results/lamp/pillbug270.png) and
[below](../../bodygen/results/lamp/pillbug90.png) at a fixed 400 ms
on the illustrated walker. Upper minus lower mean green in two patches
changed from +228 to -227 on the head and +142 to -152 on the shell.
These are fixture checks, not tests of realistic optical behaviour.
After 800 ticks both fish ate 12 with identical final pose.

An early harness tried to read private page variables. Added a public
paint call and pose snapshot. Fixed a visible neck seam in the lit view.
One default browser run failed byte equality on switching off. Cause
unconfirmed. In two fresh Edge software runs the PNGs matched, including
0 versus 360 degrees and original e87b86dc versus switched off.
Site check passed for 177 pages, three Pandora routing tests passed,
and both Node body checks passed. The lab is on the DaVinci branch.
