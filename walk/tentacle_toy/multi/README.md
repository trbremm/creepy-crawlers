# Four arms from holes (Ink tentacle toy, mode "Four arms from holes")

Nothing here was trained. The arms run the mirror school's reach cell (`cell.json`, 196 numbers, seed 2, trained on 8 segments in air) and, for the grab, the touch cells and the bend cell of "feel, then grab" (`../web/feel.json`, seed 3). Three operations on those numbers make them usable here:

- **reflect**: for a target on the other side of the root's heading the cell is used mirrored (angle, speed, sideways error negated; the two muscles swapped).
- **re-anchor**: the root joint has no limit; the root muscle pair's rest angle creeps after the joint (2 per second).
- **replay**: one skin reading is played to the touch cells as if it were a whole press (20 quiet readings, then that reading held 70 times).

Files:

- `core4.js`: the world (`makeHoles`): four 16-segment arms, holes at (±0.95, 1.9) and (±0.95, 0.78), mouth at (0, 1.33), water; arms do not collide with each other.
- `turn.mjs`: one arm reaching 24 targets all round its hole. `node multi/turn.mjs 8 <base|anchor|reflect|anchor+reflect> <seed>`
- `run4.mjs`: the game. `TOUCH=<reflex|feel|hook|wrap> node multi/run4.mjs <none|reflect|anchor|both|duo> <games> <seed>` (`duo` = the old two-arm mode, `core2ref.js`).
- `replay.mjs`, `early.mjs`: how soon the touch cells know side and segment (need `../feel_ref/ref16.json`).
- `ops_runs.txt`, `final_runs.txt`: the runs behind REVIEW 2026-12-06 13:25.
- The page: `python feel_ref/page_patch_multi.py` builds `multi_page.html` from `feel_page.html`, `multi/core4.js` and `feel.js`; copy it to `web/index.html` and `docs/tentacle/index.html`.

Run from `walk/tentacle_toy` with `@mujoco/mujoco` 4.1.0 installed (`npm i @mujoco/mujoco`).
