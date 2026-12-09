## 2026-12-09 14:04 — Smell carried along links replaces the window lure in the vivarium


Owner 12-09 13:54: go on the next step (make smell carry further along stairs and bridges so it can replace the stair-foot window).
Code: docs/vivarium/smell.js new options Lc (fade length on links; a stairwell keeps smell), foot (exchange rate at a link's ends, x D), patch (ends meet the floor over a disc of radius patch m, not one cell). vivland.js passes smellLc/smellFoot/smellPatch. docs/vivarium/index.html: smell on (G15 W1 Lc40 foot2.5 patch2), window OFF (?window brings it back).
Runs: node run_node.js ISLAND 2 none drop=1 smell=1 smellG=15 smellW=1 ..., islands 1-8 x 2 seasons (results/smell3/runs.log). Food per bug, crossings per season:
  Lc40 foot2.5 patch2 L12: dev 6.84, fresh 7.98, all 16 seasons 7.41 (18.8 crossings)
  Lc80 foot4 patch3 L12:   all 7.30 (17.9)
  Lc40 foot2.5 patch2 L20: all 6.83 (17.4)
  earlier (results/smell, smell2): window 7.24 (~40 crossings), smell before this change 7.30 (~17), plain 6.89 (~13), smell+window (fresh only) 7.91.
Probe (1500 ticks, islands 1-3): the chains do carry smell: the poor end of a link is 10-60% above the floor round it (e.g. 8.4 vs 6.8). But floors hold similar smell, so a bug near a foot is not pulled up much more than towards its own floor's food.
Reading: smell beats the window on food (7.41 vs 7.24, 16 seasons; ~2%, within season noise) with half the crossings; the extra window crossings did not buy food. Dropped the window in the vivarium page. Crossings stay ~19.
Next: smell into the critters toy (it still uses the window), 16-world test with walk/web/floors_toy_eval.js.
