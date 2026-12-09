## 2026-12-09 10:10 — Place memory rung 2: results (map vs off, 48 worlds x spider on/off)


Cites the design entry "Place memory rung 2 ..." (same day). Run: `node walk/web/mem_toy_eval.js {off,map} 1 48 120 {0,1}`,
worlds 1-48, 120 s each, library bug type A, eyes ring+danger (d1). Raw: memory/results/place_{off,map}_sp{0,1}.json.

| spider | arm | mean food | total | map wins/losses (paired) | mean diff ± se | deaths |
|---|---|---|---|---|---|---|
| off | off | 18.0 | 863 | | | pit 9, hunger 4, alive 35 |
| off | map | 18.9 | 907 | 24 / 20 | +0.9 ± 1.8 | pit 2, hunger 5, alive 41 |
| on  | off | 13.7 | 656 | | | spider 21, pit 2, hunger 4, alive 21 |
| on  | map | 13.4 | 641 | 25 / 18 | −0.3 ± 1.6 | spider 24, hunger 7, alive 17 |

Map arm: 34 writes and 13 cells per world (spider off), 15 / 6 (spider on).
Worlds where both bugs lived to the end: food 21.1 (off) vs 20.6 (map), spider off; 22.8 vs 21.5, spider on.

Against the predictions: **failed.** Predicted +10-25% food with the spider off; got +5%, well inside the noise (se 1.8 on a 0.9 gain),
and no gain at all with the spider on. Survivors eat slightly LESS with the map: the remembered cells pull the bug back to places it
already emptied (moths are replaced at random elsewhere; a berry takes 25 s to grow back, and arriving early writes the cell off).
Pit deaths fell 9 -> 2 (spider off) and 2 -> 0 (spider on); I predicted ±2. Probably chance or a side effect (the bug spends more
time going back over ground it knows), not a memory of danger: nothing writes pits. Hunger deaths rose 4 -> 5 and 4 -> 7.

The memory itself works as built (cells hold their sign for the whole run, write-off happens), the use of it does not help.

Next: two variants, same worlds: `berry` (only berries are written; moths move, so their places are noise) and `dim`
(MEM_G 0.3, so seen food always beats a memory). Code: walk/web/page.html MEM_R/MEM_G now `let`, flag memMoth; eval arms berry/dim.

### Variants (same worlds 1-48, 120 s; raw memory/results/place_{berry,dim}_sp*.json, place_sparse_*_sp0.json)

Note: the volume/library bug's world drops food round it (VPATCH = 10 items kept within 20 m), so there is little reason to remember.
`sparse 1` (new eval argument) sets VPATCH 0: only the island's own 28 moths and 36 berries.

| world | spider | arm | food | W/L vs off | diff ± se | deaths (pit/hunger/other) |
|---|---|---|---|---|---|---|
| patch | off | berry | 18.1 | 20/18 | +0.2 ± 1.4 | 6/5 |
| patch | off | dim   | 17.8 | 21/25 | −0.2 ± 2.1 | 6/6/cold 1 |
| patch | on  | berry | 13.0 | 21/20 | −0.7 ± 1.6 | spider 19, pit 2, hunger 6 |
| patch | on  | dim   | 12.5 | 22/22 | −1.2 ± 1.8 | spider 19, pit 3, hunger 3 |
| sparse | off | off  | 8.6  |  |  | 1/14/cold 1 |
| sparse | off | map  | 8.9  | 20/20 | +0.4 ± 1.3 | 4/11/cold 1 |
| sparse | off | berry | 6.8 | 14/23 | **−1.8 ± 0.8** | 3/18/cold 2 |
| sparse | off | dim  | 8.7  | 19/20 | +0.1 ± 0.9 | 1/13/cold 1 |

The pit drop in the first map run (9 -> 2) does not come back in the other arms (6, 6, 4): chance.

**Verdict: no use of the place memory helps (6 arms x 48 worlds; the best is +0.9 ± 1.8). Berries only is worse in the sparse world.**
Why, as far as I can see: "food was here" is mostly false by the time the bug returns (a moth is eaten and replaced elsewhere,
a berry needs 25 s), and the write-off on arrival then erases even the bush places (berry arm keeps ~1 cell). The bit stores fine;
what to store and when to trust it is the open part. A useful place memory needs either a world where places stay good (a
regrowing bush, a shelter, a danger) or a store of WHEN (a relay clock beside the bit), i.e. remember "bush, ripe again soon".

Shipping: the toy keeps the Memory "map" button (off by default) with these numbers in its text, so the memory can be watched.
Next rung (from the plan): the bit as the antennae/decision latch (a place where holding a choice already proved needed).
