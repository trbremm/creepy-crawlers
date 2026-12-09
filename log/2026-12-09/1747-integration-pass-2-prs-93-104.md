## 2026-12-09 17:47 — Integration pass 2: PRs 93-104


Thread "Integrate new parts across shelf and toys" (owner 12-09 16:44 "anything to integrate?"). Main at the merge of PR 104.

| PR | New | Where it could go | Done |
|---|---|---|---|
| 94 gear retrain | failed, logged | – | nothing |
| 95 unit arrow for the averaged eye (seeing bug) | equal to the old eye (12.9-13.3 vs ~13 food/min, 3 bugs x 30 worlds) | critters seeing bug, water fish/crab eyes | no swap: no gain shown |
| 96, 102 habituating ring (plastic links) | ready 3/3 | reverse (done in PR 103); critters/tentacle startle | catalog cards added; no creature has a startle to habituate yet |
| 97 biped arms, joint layer | biped only | – | own toy updated in PR |
| 98 choice dial (twoway ring + head) | meadow 7.91 vs hand 8.11 | spider gap pick (CHOOSE failed), antenna commit | not a swap: the dial turns toward the urge SUM, which for two near-equal gaps points between them, the GAP failure again; needs a design (urge measured from the head) |
| 99, 104 effort cell | biped slopes; critters opt-in lost food (76.6 vs 81.0, 16 islands) | vivarium stairs, terrain ridge | no: critters test says off; vivarium would be the next fresh test |
| 100, 103 reverse by tiredness / place habituation | partial (crevices 2-6/24 vs gear 15) | critters reverse | no toy change (worse than the shelf gear in crevices) |
| 101 energy analysis | analysis | – | nothing |

Generated files: `walk/web` build == `walk/web/index.html` == `docs/critters/index.html`; `docs/arena/parts.js` and `docs/terrain/adders.js`
rebuild unchanged. `docs/catalog/shelf_points.js` rebuilt (357 parts, the habit and gear parts added); catalog cards for the two habituation
rings. Gear parts (`gear_avg_s1_r`) have no catalog card: their names (`_r` suffix) do not fit the catalog's prefix+seed keys.
