# Site health: pages still carry their own CSS; visual checks are manual

Kind: tech
Opened: 2026-12-13 09:17 by claude:qm5dzb
Area: docs/ (the site), docs/style/SITE.md, docs/tools/site.py

## Owed
The site revamp of 2026-12-13 put every page under one registry (`docs/pages.json`), one stylesheet and one shell
(`docs/style/site.css`, `site.js`), and CI now fails on unregistered pages, stale landing cards, pages without the
shell, broken relative links and mojibake (`python docs/tools/site.py check` in `repo-checks`).
What CI cannot see is still owed:
- most pages keep their own `<style>` with their own button, panel and spacing rules; the shared tokens and type
  win, but buttons, panels and widths still differ from page to page (worst: BOLT rooms, catalog/frankenstein, hive, fly/rhythm-lab);
- long text above the toy on many creature pages (antennae, bend, decide, energy, habit) should fold into `cc-more-text`;
- critters and tentacle keep their own older drawing code and full-screen layout (`data-cc="float"`);
- nobody checks looks at phone width or in dark mode except by hand.


## Done when
Each page above uses the `cc-*` components for its controls and text (SITE.md "Look"), keeps at most about
120 words above its live view, and has been opened at desktop and phone width in light and dark mode after the change.
Close piecemeal: append a note naming the pages you brought over. Keep this item open as the site's standing health log.


## Thread
### 2026-12-13 09:17 · claude:qm5dzb · open
Opened with the revamp (thread "Revamp the website"). The automated half of site health is in CI; this item holds the visual half.
When you touch one of the pages above, leave it closer to the templates (`docs/style/templates/`) and append a note here.

### 2026-12-13 09:56 · claude:qm5dzb · open
Second pass: tentacle on the normal bar with 1 arm default; pillbug plan view only with arena icons; question chip in the bar; long intros on 11 toy pages folded (details.cc-fold). Still own CSS: pillbug, tentacle, bolt, decide and most part pages.
