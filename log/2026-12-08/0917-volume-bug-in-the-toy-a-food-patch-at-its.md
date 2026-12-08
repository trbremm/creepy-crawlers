## 2026-12-08 09:17 — Volume bug in the toy: a food patch at its training density, walking moths


**Ask (owner, 08:11):** "Add more food to the new critter toy. Moving food too." Follows LOG 2026-12-08 09:08 (the volume bug starved on the sparse island).

**Changes (`walk/web/page.html`, rebuilt, copied to `docs/critters/`; nothing in the parts changed):**
- Food patch: every living volume bug keeps at least 10 moths within 20 m (its training arena: 10 items in a 20 m circle). When fewer are left, a new one lands 8–20 m away, checked twice a second; at most 80 moths in the world.
- New moths are placed only where the straight way from the bug's head is clear (checked every metre, 0.8 m clearance), and a volume bug is set down on open ground (nothing within 3 m). Without this the first try stalled: in one run the bug was set down in the central log pile and never moved (0 food in 80 s, logged by a debug hook).
- Moving food: half of all moths (everywhere, so the other critters see them too) walk at 0.3–0.7 m/s, turn at random and turn back at stones, wood and water.
- Tap-to-drop now keeps up to 80 moths (it used to drop the oldest moth once more than 20 existed, which was always, as the world starts with 28).

**Browser check (headless Chromium, speed 2×, 4 runs of about 190 s of toy time; no page errors):**

| bug, segments | food eaten (ticks) | notes |
|---|---|---|
| 2222, 4 | 20 in 3,316 (66 s) ≈ 18 / min | then died (not of hunger; the spider or a pit) |
| 3333, 6 | 46 in 9,489 (190 s) ≈ 14.5 / min | stuck against something for ~50 s, hunger 1, then freed |
| 3111, 8 | 26 in 4,706 (94 s) ≈ 17 / min | then stuck until it starved |
| 2222, 4 (second run) | 31 in 9,687 (194 s) ≈ 9.6 / min | stuck twice for 30–60 s |

While it walks, it eats about as much as in Python (12.9–15.0 a minute at 4 segments). It still gets stuck now and then, nose against an obstacle it cannot feel. The food patch does not change that, but a moth walking past sometimes pulls it free. 4 runs, one world each: qualitative.

**Next:** an antenna part (a second steer line through a merge part) is the real cure for getting stuck.
