## 2026-12-08 09:08 — The volume bug runs in the critters toy: trained parts ported to JS, checked against Python


**Ask (owner, via the project chat):** a new critter in the toy that runs the real trained volume bug (LOG 2026-12-08 07:30, branch `claude/bug-from-parts`), not an imitation; segments added or removed live; JS checked against Python.

**What was done.** Branch `claude/bug-from-parts` merged into this one (it had no PR), then main.
- `bug/export_js.py` (new): writes every trained part (wave + clock = gait invert round-1 `_l1n12` s1–3, the gait port reference, cord relay s1–3, leg s1–3, seek v2 `_dark` s1–3) to `walk/web/vbug_parts.json` (36 KB), and three reference runs of `bug.day` recorded tick by tick to `bug/results/js_ref_<bug>_ns<n>.json` (2222 at 4 segments, 3000 ticks; 3333 at 6, 1500; 3111 at 8, 1500; world seed 100000). The 2222 run eats 11, the same as `arena_l1n12_dark_ns4.json` world 0.
- `walk/web/vbug.js` (new): Ribbon (link weights rebuilt from each part's point positions and curves, as `vol.weights`), Clock, Brain (same order of operations as `bug.Brain.step`), eyes, and the Millipede body (no bending, no world). The body borrows the toy's Bug drawing geometry with the Python sizes (segments 0.8 × 0.6, legs 1 m, no fan-out).
- `walk/web/vbug_test.js` (new): `node walk/web/vbug_test.js`.
- `walk/web/page.html`: a "Volume bug" type; parts picker (2222 / 3333 / 3111); segment slider 3–16 that rebuilds the body and the wave and cord chains under the running bug (clock and kept legs keep their state; nothing retrained); notes in "How it works". In the arena it steps with its own eyes (moths and ripe berries) → parts → legs instead of the skill brains, eats at its head (as in Python), does not practise in dreams. The toy's whole-body collisions, deaths, hatching (a hatchling of a volume bug is a volume bug with its parent's parts and length) apply. The Home button is now in `page.html` too (it had been added only to the built file). Rebuilt with `build.py`, copied to `docs/critters/index.html`.
- `docs/bestiary/index.html`: forager bug tag "not merged yet" → "on main" (coordinator's request).

**Check against Python (3 bugs, 1 reference world each):**

| bug, segments, ticks | brain alone: max leg-command diff | steer / clock diff | body alone: max pose diff | closed loop: food (Python) | closed loop: max path diff |
|---|---|---|---|---|---|
| 2222, 4, 3000 | 8.9e-6 | 2.6e-7 / 5.2e-6 | 9.0e-14 | 11 (11) | 3.7e-5 m |
| 3333, 6, 1500 | 5.2e-6 | 2.6e-7 / 2.9e-6 | 7.3e-14 | 7 (7) | 7.1e-6 m |
| 3111, 8, 1500 | 8.0e-6 | 3.5e-7 / 2.9e-6 | 7.6e-14 | 6 (6) | 5.2e-6 m |

The brain differences are Python's 32-bit floats (JS runs in 64-bit); they do not grow into a different path within 60 s.

**In the toy (headless Chromium, no console errors; 3 runs, one per bug, qualitative only):** it walks, steers to moths it sees and eats a few, and the slider changes 4 → 8 → 3 segments while it walks. But the toy's island is much sparser than the bug's training arena (12 moths over a ~45 m island against 10 items in a 20 m circle), and the bug has no feelers: when no food is in sight its seek part gives the slow left search turn it was taught, so it circles, gets pushed along wood and stones by the collisions, and in these runs it starved or was caught within about 1–2 minutes. That is the parts' behaviour, not a port error; dropping moths near it (tap the ground) keeps it fed.

**Next (options):** an antenna part on a second steer line (as the 07:30 entry proposes) would let it live in the island; a food patch mode for this critter; or let the parts picker mix seeds per part (the bug thread's random swaps).
