## 2026-12-13 16:01 — Distinction-gated universe: forgetting is arithmetic, persistence needs forgetting


Results for the predictions in [15:45](1545-prediction-for-the-distinction-gated-causal.md). Code: `volumes/distinction_universe.py` (new; Codex's growth rule, events tracked as GF(2) masks so history over all 2^N starts is a rank, with no sampling). All runs are exhaustive and deterministic: there are no seeds to vary. The schedule does not matter (Codex showed this for 60 worlds; I grow by layers).

Commands and raw output: `python volumes/distinction_universe.py --rings --forget` → [rings](../../volumes/results/distinction_universe_rings.txt) (0.1 s + 20 s); `--gates` → [gates](../../volumes/results/distinction_universe_gates.txt) (3 min 13 s).

### 1. Why the first universe forgets everything: P1 held on all 14 rings (3 to 16)

| ring N | history bits by depth | kept for ever | when |
|---|---|---|---|
| 7 | 7, 6, 6, 6 ... | 6 (64 states) | depth 1 |
| 8 | 8, 7, 6, 5, 4, 3, 2, 1, 0 | 0 | depth 8 |
| 6 | 6, 5, 4, 4 ... | 4 | depth 2 |
| 12 | 12, 11, 10, 9, 8, 8 ... | 8 | depth 4 |
| 16 | 16 ... 1, 0 | 0 | depth 16 |

The formula 2^(N - 2^v) states kept after 2^v steps (N = odd * 2^v) matched every ring 3-16; brute replay over all starts matched the rank at depth 3 for N ≤ 12. **Only rings of 4, 8 and 16 forget everything.** Every ring forgets one thing at the first exchange: absolute value (a start and its complement give the same exchanges). The universe keeps differences, not values. Odd rings forget nothing else, ever. So Codex's striking depth-7 row (all influence, one bit) is a property of eight being a power of two, not of exchange or XOR. The surviving part repeats: ring 7 every 7 layers, ring 9 every 63, ring 5 every 15.

### 2. Richer contact forgets almost nothing (P3 partly wrong)

843 worlds where each of 8 events takes part in three exchanges: 768 keep 7 bits (only the complement lost), the 72 bipartite ones keep 6 (they also lose which side of the two-colouring is which), the 3 made of two separate four-event blocks keep 6. No world lost more, at any depth reached (4 for all; one of each kind to depth 5). So the halving needs a ring. I predicted local extinction and regional clocks; neither appeared, because the gate never cut a three-contact exchange that carries something ("differ" cut only events that would carry a constant, for example 24 of 360 at depth 4 in world 0, the two-block world).

### 3. The gates

- **"Differ" (an exchange happens only if its result can differ between histories): P2 held.** It changes nothing while history remains and stops everything the moment history is gone: the 48 one-ring worlds die at depth 8, the 12 two-ring worlds at depth 4; rings 3-16 die if and only if N is 4, 8 or 16. **Under this law, the universe lives exactly as long as it remembers.** Codex's depth-8 observation (a fresh disturbance still reaches two events) cannot happen here: nothing exists to receive it.
- **"Local" (the two inputs must carry different values in this history):** every made event carries 1, two events carrying 1 have nothing to exchange, so it stops after one generation in 254 of 256 starts (2 starts never begin). Codex found the same independently (log 15:35). What survives is in the shape, not in values: the 256 starts make 128 different causal graphs, all history except the complement.
- **"Novel" (an exchange must carry a distinction not already present in its own causal past).** With full memory every closed ring dies, even the odd ones that otherwise remember for ever: ring 7 at depth 8, ring 13 at depth 64. The space of distinctions is finite and the pattern must eventually repeat one. **Give the events a memory horizon h and the ring lives for ever exactly when h is shorter than its first repetition:** ring 7 lives for every h < 7 and dies for h ≥ 7; ring 9 for h < 14; ring 11 for h < 31; ring 13 for h < 63; rings 4 and 8 die whatever h. Living rings keep all their non-forgotten history (ring 7: 6 bits) for ever. Three-contact worlds under this law were still growing at 100,000 events (840 of 843): unresolved.

### What this says

Three quantities stay separate, as Codex said, and now each has an owner. Connection is the contact graph. Transmitted distinction is the mask. Preserved history is the rank of a layer, and it is fixed by arithmetic: the power of two in a ring's length is the part the exchange rule can wipe out. If existence requires that an exchange can make a difference, the universe's lifetime is its memory's lifetime. If existence requires something new, a closed universe can persist only if its parts forget: a repeating pattern, the nearest thing here to matter, is allowed only when it cannot see its own last cycle. That is a supplied horizon, not an emergent one.

Compared with Codex's 15:35 study, as the owner summarised it in our thread after these runs (I have not read its code): we agree on the local XOR gate (dies after one generation). Codex's survivors (alternating rings, rule 108's pulsing body) use copying and unbounded empty space; mine use none and survive only through forgetting. The two meet in one question: what sets the horizon of a pattern's own past?

### Odd or open

- I did not prove that three-contact worlds keep 7 bits for ever; depth 4-5 only.
- The horizon is supplied by me. A test that would change my mind: a universe where the horizon comes from the rule itself (events that lose their past when they exchange) and patterns still persist.
- Next: let the horizon come from the light cone instead of a number, and look at the causal graph of a living ring under the novelty law (who is the "same" pattern after a full period, if no event repeats?).

### Prior art (added 16:15)

The ring result is not new. XOR rules on rings were analysed by O. Martin, A. Odlyzko and S. Wolfram, "Algebraic properties of cellular automata", Commun. Math. Phys. 93 (1984): the fate of a ring depends on the power of two in its size, and rings of 2^k cells end in the all-zero state. Codex's rules 6 and 108 are elementary cellular automata from Wolfram's numbering. What is ours is the reading in this universe's terms (gates on existence, the memory horizon); the arithmetic is a rediscovery.
