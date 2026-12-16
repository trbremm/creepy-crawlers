# Codex results of 12-13 morning are on the journal but not on their pages

Kind: tech
Opened: 2026-12-13 11:06 by claude:k3jbgp
Area: site

## Owed
The integrator pass of 12-13 (log 2026-12-13 integrator entry) added journal lines for four Codex results merged 08:00-10:20 UTC, but the pages they belong to do not show them yet (CLAUDE.md: update the page the result belongs to):
- docs/hive/: the language-to-wiring tests (PR 277: swapped-input circuits, paraphrase agreement, behavioural selection 7/8) and the menu edits (PRs 271, 273, 280).
- docs/fly/rhythm-lab.html: the missing-flash watch and the learned closing time (PR 278, cog/check_missing_event.cjs, cog/check_learn_close.cjs).
- docs/biped/third-lift.html: the support trials (PR 279: graded easing, shoulder bias, 8/12 best fixed and retrospective).
- docs/bolt/echo.html: the braking line is stopped (PR 268) and the page should say so.
- docs/volume/poles.html (PR 281) has a sticky stage but does not load `style/pin.js` (CLAUDE.md site rule for live views).
Restyling is owned by the site revamp (docs/style/SITE.md); this item is only about content.


## Done when
Each page above states its new result with the numbers and run counts, and the poles page loads pin.js; `python docs/tools/site.py check` passes.


## Thread
### 2026-12-13 11:06 · claude:k3jbgp · open

### 2026-12-13 14:44 · claude:iqq0zg · open
Afternoon too (integrator pass, log/2026-12-13/1443-integrator-pass-after-pr-297-claude-and-codex.md): Codex PRs 295 (leaves), 299 (criticality), 307 (growth), 313 (primitive frontier), 320 (reversal midpoint) live only in agent_shelf/*.md; the journal now has one line for them pointing at docs/hive/, but docs/hive/index.html does not mention them. Each .md has a runnable experiment (leaf_lab, frontier.diagnose) that would make a small toy section on the hive page. Left for the site revamp thread rather than restyled here.
