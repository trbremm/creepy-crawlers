# The body read backwards: `moved_by` and `keep`

Owner, 2026-12-14: `RESEARCH: How to make the compiler and genome more powerful?` Session claude:kvy6fl.

Page: [The body read backwards](../../docs/autobrain/chain.html). Log: [predictions](../../log/2026-12-14/0245-prediction-two-words-for-the-genome-moved-by.md), [results](../../log/2026-12-14/0302-results-the-fly-s-brain-grows-back-from-what.md). Grammar: [GRAMMAR.md](GRAMMAR.md). Nothing is trained.

## Answer

The addition with the most reach per new word is a fact about the body: **what moves what**. The card names, for each sense, the sense or muscle that makes it change (`moved_by`). A need may be a state to hold (`keep ... at ...`). The designer reads the chain backwards, one line per link: the want on a mover is every want that reaches it, minus the mover itself.

It works where a brain regulates and not elsewhere:

- **Fly.** A writer who saw only the body card wrote the chain. From it the designer grew 7 of the 13 hand lines, 3 more with the same wiring under another verb, and nothing the fly lacks (before: 0, and the designer stopped). The grown lines lower to the hand board's graph (5 adders, 2 feeds; equal outputs over 200 ticks). In the air the grown chain eats 251 fruit with 0 crashes in 10 rooms, equal to the hand board room by room.
- **All six new animals.** 5 of 89 lines before, 17 after (28 counting same wiring under another verb), and 37 grown lines that match nothing. The control without the chain gets 14.

What the chain adds is the senses no need names. With the fly's rate rung cut: 193 fruit and 96 crashes. The order of the rungs adds nothing: tilt and rate swapped fly the same.

## Candidates, and what is still missing

| Addition | Words | Status |
| --- | --- | --- |
| What moves what, read backwards (`moved_by`) | 1 | prototyped end to end on the fly; line counts on six |
| A need that is a state (`keep ... at ...`) | 1 | prototyped with it |
| Order (`after`, `done_when`) | 2 | one rule, one `sequence` line; 0 of 3 hand sequence lines match by wiring |
| A sense that speaks only while the body moves | 1 | not built; the grasshopper's 6 peering lines |
| A place remembered | 1 | not built; BOLT's 6 `hold` lines |
| A choice between needs | 1 | not built; 5 `choose` lines |
| No beat, several beats, a beat the world restarts | 1 | not built; here a body with no beat simply grows no clock |
| What the lineage found (numbers, a twist) | 1 | used: `fly_found.json` carries the hand fly's gains, one per link |

## Files

| File | What |
| --- | --- |
| `GRAMMAR.md` | the two words, as given to the blind writers |
| `overlays/*.overlay.json` | six blind overlays (87 links, 30 needs), each with its own `cannot_say` |
| `rules.py` | the four rules (C1 entry, C2 rung, C3 muscle, C4 order) and the no-chain control |
| `regrow.py` | the count, `results/regrow.json` |
| `fly_found.json` | the fly's numbers per link (copied from the hand fly) |
| `fly_board.py` | lowering to a strip board and the comparison with `volumes/boards/strip_fly.json` |
| `fly_live.py` | the flights, `results/fly_live*.json` |
| `build_page.py` | page data; `node docs/autobrain/check_chain.cjs` replays the page's rules against Python |

## Limits

- The rules were written by someone who had read all six hand brains. Only the chains are blind. One writer per animal, no second reader.
- A match is "same verb, same card ports". It ignores internal ports, so who-feeds-whom is counted separately (12 of 14 kept).
- Only the fly was built and flown. Its gains are the hand fly's; the wing hinge formula stays by hand; two grown links had no number and stayed unwired.
- Exact adders and a perfect eye in the flights: this tests the chain, not the parts.
- The hive as the reader that raises a description to this level (owner, 02:59) was not tested.
