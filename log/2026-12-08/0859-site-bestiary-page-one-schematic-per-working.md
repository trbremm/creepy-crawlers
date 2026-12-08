## 2026-12-08 08:59 — Site: bestiary page, one schematic per working composition of parts


**Owner's ask (project thread):** "For each successful integration project, create a schematic illustration to show the composition in a bestiary page."

**What was made.** New page `docs/bestiary/index.html` (same style as the landing page, Home button, listed under "Every page on this site"; `docs/README.md` updated). Six entries, each with an inline SVG schematic (light and dark) and a card: does / parts / joined by / key number with seeds / limits / where. No new runs; every number is copied from the entry cited on the page.

| Entry | Status on the page | Source |
|---|---|---|
| Forager bug (clock ring, wave chain, seek, cord, leg + mirror; limb port) | works; branch `claude/bug-from-parts`, not merged | LOG.md 2026-12-08 06:05, 07:30 (on that branch) |
| Touch-and-bend tentacle (touch school → touch-spot port → bend cell) | works, a little below hand glue; PR 19 open | log/2026-12-08 0618, 0722 (PR 19) |
| Gait-wave chain (body / invert parts, sandwich training, gait port) | **partial**: 16/16 pairs join; long mixed bodies fade (4/20 at 24 segments, 0/20 at 96) | LOG.md 2026-12-08 06:15, 07:20 (PR 18, merged) |
| Adder–subtractor board (labelled port) | works: ≥ 90% exact in 40/40, 40/40, 39/40 boards at 16/32/64 bits | log/2026-12-07 14:52, 15:08 |
| Seamed loop (one trained loop + seams) | works: 97–100% at 16 bits, 87–100% at 32 (6 volumes × 6 arrangements) | log/2026-12-07 09:26, 09:49 |
| Imprecise Turing machine (machine volume + curved OR tree halt light) | works: 126/126 runs no wrong cell; halt light 108/108; PR 20 open | log/2026-12-08 0739 (PR 20) |

**Left out, said so on the page:** Life feature transplants, the reach-feel-grab arm (one network), the critters and the tentacle toy (hand-written glue).

**Check:** rendered with headless Chromium in light and dark (no console errors); fixed overlapping labels in the bug, tentacle, gait and board drawings.

**Odd:** three of the six entries (bug, tentacle, Turing machine) point to code that is not on main yet; their tags say so. If any of those PRs is closed instead of merged, its entry should come off the page.

**Next:** update the tags when PRs 19, 20 and the bug branch merge.

**Update:** PRs 19 (tentacle) and 20 (Turing machine) were merged at 08:56 and 08:57 (Amsterdam time). Their tags now say "on main"; only the bug is still on a branch.
