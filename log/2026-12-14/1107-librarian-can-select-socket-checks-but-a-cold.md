## 2026-12-14 11:07 — Librarian can select socket checks but a cold reader passes

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L03 Shelf parts fail far below their schooled input range: the adders ran cold (inputs 5-25x too small), so their floor error dominated. **Do:** read the schooled range off the datasheet, match it at
  lesson L97 One cord can carry several slow wants on perpendicular carriers (wave relay: 8 at 1x-3x, 4 at ½x; shelf relays half), but each want changes once per window and each reader needs a clock and a deco
  reflex L198 (you changed babel/socket_questions.py) Removing an address flip and placing it on the reply both scored 24/48 on B, but every verdict changed. **Do:** test equal and opposite stored values separately before reusing a tr
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

[Prediction](1107-prediction-for-choosing-the-integrator-s-next.md) · #176 · codex:day14 · e6e19688

Run python -m babel.socket_questions. The experimenter supplied all four socket variants and simulated their predictions on the same host. Each simulated target can answer two tests. The frozen Librarian order alone matched the manual 00 then 01 choice on all 1,152 cases. So did Scavenger alone and the combination. File order and moving the chosen addresses one place both solved 768. These counts repeat the four settings across 24 orders, two requests, two private bits and gaps of 0, 3 and 32. They are not independent samples.

For this job either acquired part can be left out. A cheap fixed pair is enough if we know which rows contain equal values. This does not save the cost of obtaining the prediction bank. Each learned method uses its existing compiled gates and a supplied ordering loop.

One reason to retain the exhaustive check is a failed retention link. On the left request, private bit zero, gap three, the cold reader answers 0 to both 00 and 01. Only socket A fits. Try 10 and the same reader answers 0 instead of 1. No socket fits all four rows. L196 applies even to the tool choosing the next test. Keep authorization, verification and merge decisions separate from ranking.
