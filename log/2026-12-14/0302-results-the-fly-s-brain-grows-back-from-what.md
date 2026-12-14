## 2026-12-14 03:02 — Results: the fly's brain grows back from what moves what

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L147 A cost moves a choice only through a sense of its cause, and is learned right only if that cause is sensed: a pillbug learning costs from its tiredness blamed start-up and slope on the floor (hil
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Session claude:kvy6fl. Follows the prediction entry [02:45](0245-prediction-two-words-for-the-genome-moved-by.md). Nothing trained. Write-up: [autobrain/causal/README.md](../../autobrain/causal/README.md). Page: `docs/autobrain/chain.html`.

**Run.**
- Six blind writers (separate agents, given only `autobrain/causal/GRAMMAR.md` and one body card each) wrote `autobrain/causal/overlays/<name>.overlay.json`: 87 links and 30 needs in all.
- `python autobrain/causal/regrow.py` -> `results/regrow.json` (rules in `rules.py`: C1 entry, C2 one `add` line per rung, C3 one `relay` to the muscles, C4 one `sequence` line).
- `python autobrain/causal/fly_board.py` -> `results/fly_board.json`, `results/fly_grown_board.json`.
- `python autobrain/causal/fly_live.py` and `SUB=8 TAG=_tick4ms python autobrain/causal/fly_live.py` -> `results/fly_live.json`, `results/fly_live_tick4ms.json` (fly/fly.py worlds 500..509, 20 s each, exact adders, perfect eye).
- `node docs/autobrain/check_chain.cjs`: the page's rules replay the Python lines, 12 of 12 creature arms.

**Numbers.** Match = same verb and same card ports; +n = same card ports under another verb.

| Creature | Hand lines | Before | Chain | Grown lines matching nothing | Who-feeds-whom kept | No chain (control) |
| --- | --- | --- | --- | --- | --- | --- |
| Grasshopper | 17 | 5 | 6 +2 | 7 | 4 of 5 | 6 +0 |
| Spider | 11 | 0 | 1 +2 | 4 | - | 1 +1 |
| Fly | 13 | 0 | 7 +3 | 0 | 7 of 7 | 5 +2 |
| BOLT | 21 | 0 | 1 +1 | 7 | - | 0 +1 |
| Human | 9 | 0 | 1 +0 | 10 | - | 1 +0 |
| Tentacle | 18 | 0 | 1 +3 | 9 | 1 of 2 | 1 +2 |
| All six | 89 | 5 | 17 +11 | 37 | 12 of 14 | 14 +6 |

Fly board: the grown lines lower to 5 adders and 2 delayed feeds, the same graph as `volumes/boards/strip_fly.json` once the hand names are translated (lean = rung at flow, level = tilt, steady = halt, climb = vz, turn = r). Both build and verify; over 200 ticks of random inputs the outputs are equal (difference 0.0). Two grown links (`flow<-e_eyeV`, `tilt<-e_eyeV`) have no number in the hand fly and stayed unwired.

Fly in the air, 10 rooms of 20 s:

| Arm | Fruit, 1 ms tick | Crashes | Fruit, 4 ms tick | Crashes |
| --- | --- | --- | --- | --- |
| Hand board | 251 | 0 | 248 | 0 |
| Grown chain, hand numbers | 251 (equal in every room) | 0 | 248 (equal) | 0 |
| No rate rung, same strengths | 193 | 96 | 45 | 270 |
| No rate rung, wings at 1/3 | 203 | 73 | 178 | 95 |
| No rate rung, wings at 1/10 | 231 | 8 | 210 | 19 |
| No rate rung, wings at 1/30 | 209 | 0 | 203 | 0 |
| Tilt and rate swapped | 251 | 0 | 248 | 0 |

**Against the predictions.**
1. Fly 6 or 7 matched, 2 or 3 by wiring: **right** (7 and 3; the three brake lines did not regrow).
2. Six creatures about 20 matched, about 30 with wiring: **short** (17 and 28). Human 1 (I said 2 or 3), spider 1 (2), tentacle 1, BOLT 1, grasshopper 5 + 1.
3. Ten or fewer grown lines that match nothing: **wrong, 37.** Where everything moves a sense (the grasshopper's eyes, the human's centre of mass) every mover becomes a rung.
4. Without the chain, half the matches or fewer: **wrong overall** (14 against 17). Right only for the fly (5 against 7, and 3 lines it lacks against 0).
5. Same graph as the hand board, equal replay: **right**, with two links left unwired.
6. Grown chain eats what the hand board eats: **right, exactly.** No rate rung crashes: **right** at the same strengths (96 crashes), softened by weak wings (0 crashes, 17% less fruit). Swapped order crashes: **wrong, no difference at all**, at 1 ms and at 4 ms.
7. Birth-trial gains: **not run** (cut first, as the Treasurer advised).

**What it says.**
- The fly's brain is its body's chain of causes read backwards. A reader who saw only the body wrote the chain; the designer then wrote the hand board's five adders and nothing else.
- What the chain supplies is membership: the senses no need names. Nobody needs a tipping rate, but it is a link between wings and tilt, so it gets a rung, and without it the fly crashes 96 times. Order is not supplied: the rungs are sums, so swapping two only moves a one-tick lag.
- It is a word for regulators. The other five mostly decide, remember, take turns or sense by moving. There the chain adds 3 matches over the control and 30 or so false lines.

**Odd or weak.**
- First run printed 6 of 7 feed edges for the fly: my walk dropped a want that reached a rung already visited (lean into level). The rule as written says every want that reaches a rung; fixed before the board and flight runs. A doubled `e_eye` input on the spider was removed the same way after the page replay caught it. Neither changed a count.
- I first counted lines that touch no card port as unmatchable (grasshopper 2 before); they now fall back to the old exact rule (5 before), which is the 5 of 89 already published.
- Several "same wiring, other verb" marks are coincidences (the spider's glue gate against a relay to the thread; BOLT's ear against an add on vibration). Read +11 as an upper bound.
- The rules were written after I had read all six hand references. Only the chains are blind. One writer per animal.
- The numbers in `fly_found.json` are the hand fly's gains. The chain says which link exists, not how strongly it pulls. The wing hinge's square root stays a hand formula.

**Owner, 02:58, while this ran:** "The creatures that failed were not using the right level of abstraction." The fly supports it: written one level up (causes and a state to keep, not brain lines) it went from 0 to 7 of 13 and flew. The other five say the level also needs words this grammar lacks. And 02:59: the LLM hive is meant to bridge natural language to that level. Not tested here: the hive runs on local models. The six blind writers stand in for "one reader"; a hive-against-one-reader comparison on one animal is the next cheap test (score: lines regrown and false lines).

**Treasurer** (separate agent, before the run): run the line count first, buy board and flight only if it clears 12 of 89 and the control is at half or less; cut the birth trial first. Decision: the count cleared 12 but the control did not separate overall, only on the fly. I went on with the fly alone, because there the control did separate and L140 asks for a round trip. Effort: about 1 h 40 min wall, 7 agents (about 470k tokens by their own counts), CPU only. Expected 20 matches, got 17; expected the control to fail, it did not outside the fly: next time predict per kind of animal.

**Next.**
1. Words for the other kinds, one at a time, each against this same table: a sense read by moving (grasshopper peering: 6 lines), a memory of a place (BOLT: 6 `hold` lines), a choice between needs (5 `choose` lines).
2. Numbers from a birth trial instead of the hand gains (push each rung, read the one above).
3. Hive against one reader on the grasshopper.
