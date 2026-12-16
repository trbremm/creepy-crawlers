## 2026-12-13 22:34 — Prediction: the bestiary written as genomes


Owner 22:33 CET: `RESEARCH: Genomic version of the bestiary`. Session claude:ox8z4o. Written before any new card, reference or designer run.

**Question.** The project now has a genome in three layers: the body card (`autobrain/dna/schema.cue` `#Body`: senses, actions, needs, numbers), the pulse gene (`#Genome`, `volumes/genome.py`: a beat grown as a folded ring) and the wrapper that names both plus what is learned in life (`pillbug/genome.json`). Three creatures have a card and a hand reference (fish 8/8 lines, library bug 5/6, pillbug). Can the rest of the bestiary be written the same way, and where it cannot, is the gap a missing word or a missing kind of thing?

**Lookup and reuse.** `python lookup.py genome bestiary`: L140 (a checker judges form, not meaning; confirm by round trip) is the method here: card to designer to want lines, compared with a hand reference written first. L144/L147 (pillbug: costs must be measured; body states such as tiredness are not receptors) predict where cards will be thin. Reused unchanged: `autobrain/design.py` (+ `gaits.py`), `cue vet`, `python -m volumes grow`. No new part, no training.

**Comparison.** Six creatures new to the genome: spider (web spinner), grasshopper (peering), fruit fly (flight board), BOLT (rolling ball), biped (human with arms), tentacle. For each, one reader writes the body card from the body and world code first, then the hand reference (want lines of the brain as a person wired it) from the brain code. Then, by me: (1) `cue vet -d '#Body'` on the truthful card; (2) the designer as merged on the card; (3) hand lines recovered; (4) the beat grown and replayed. Rival explanation for every miss: *only a word is missing*. Test: for each refusal, loosen the one enum or field and rerun; if lines come back it was vocabulary, if not it is structure.

**Predictions.**
1. Strict vet accepts 2 of 6 truthful cards (spider, grasshopper: walking, mirror, head at the front). It refuses fly (no `fly`), BOLT (no `roll`, no segments or head), tentacle (anchored base, no locomotion) and probably the biped only if arms cannot be said (I expect it passes form and loses meaning).
2. Hand lines recovered by the designer as merged: spider and grasshopper about half; fly, BOLT, biped, tentacle under a third. Over all six, under 40%.
3. Loosening words brings back few lines (under 10 points): the misses are structural. Expected classes: (a) needs about the body's own state (balance, energy, hold a height) where `approach: true/false` has no meaning; (b) actions that leave marks the creature later reads (the web); (c) moving a sense on purpose to learn something (peering); (d) memory written in life (BOLT's sound map and recall); (e) more than one beat (wingbeat and saccade, step and breath).
4. Beats: every creature that has one even beat of 4 to 16 ticks grows and replays exactly; any beat outside that (a wingbeat faster than 4 ticks, anything over 16 or odd) cannot be said by `#Genome`, which is the vernier ask already open in `debt/research/2026-12-13-genome-write-a-beat-as-ring-sizes-and-re-entry.md`.
5. Behaviour on fresh worlds can be compared for the fish only (the one creature whose sheet lowers to a board). For the other eight the round trip stops at want lines; I expect to report that as the main limit, not to fix it.

**What would change my mind.** If the designer recovers over 70% across the six, the genome is more general than three in-sample creatures suggest and the next step is lowering, not format. If loosened words recover most misses, the ask to the format's owner is a vocabulary list, not new structure.

**Effort (treasurer, same agent, disclosed).** Six readers in parallel (one per creature), one designer pass, no training, no seeds (everything deterministic). Stop at the table, the genome files, the page view and the asks. Not delegated: predictions, vetting, designer runs, comparison. No blind outside adviser this round.
