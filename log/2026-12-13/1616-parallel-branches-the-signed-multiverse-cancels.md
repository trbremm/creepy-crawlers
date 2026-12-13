## 2026-12-13 16:16 — Parallel branches: the signed multiverse cancels exactly when forgetting stops

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L117 (you changed added line matches ~grow|molt|prune) At growth, carry what the small self learned only where it differs from the grown genome, then practise: in the live bug (½x → 1x leg) that gate reached the learned-at-1x ceiling i
  reflex L143 (you changed volumes/distinction_universe.py) In the XOR exchange universe, losing history is arithmetic: a ring of N keeps 2^(N-2^v) states for ever (N = odd*2^v); only rings of 4, 8, 16 forget everything, and 768/843 three-c
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Results for [16:15](1615-prediction-for-the-parallel-branch-universe.md). `python volumes/distinction_universe.py --branches` (1.9 s; [output](../../volumes/results/distinction_universe_branches.txt)). Exhaustive: every first row of every ring 3-14, depth 0-20; no seeds.

**All three predictions held, 12 of 12 rings.**

- **Plain branches** (each +1): nothing vanishes. Branches pile onto fewer states: ring 7 keeps 64 states of 2 branches each for ever; ring 8 ends as one state holding all 256 branches.
- **Signed branches** (a first row with an odd number of 1s counts −1): the whole multiverse cancels to zero at depth 2^v, exactly where the plain universe reaches its permanent memory: depth 1 for every odd ring (3, 5, 7, 9, 11, 13), 2 for rings 6, 10, 14, 4 for 12, and N for rings 4 and 8. Before that the merges are constructive (total squared weight doubles each step: 1, 2, 4, 8 ...), because every merged pair differs by an even number of 1s. The first merge of two branches that differ by an odd number of 1s kills everything at once.
- **One bit in both states, the rest fixed:** the two branches never merge on any ring that is not a power of two (they stay distinct for ever); on rings 4 and 8 they merge, and cancel, at depth N.

**Reading.** With signs, a universe that would keep a permanent memory cannot exist: it erases itself at the very step its forgetting would stop. Only rings that forget everything last until the forgetting is complete. Merging branches is the forgetting; signs turn forgetting into either reinforcement or annihilation, and parity decides which.

**Caveat.** One sign convention (−1 per 1 in the first row). With all signs + nothing vanishes, so the result is about this choice of phases. The exchange is irreversible (two branches become one), which is why amplitude is not conserved; a quantum version would need a reversible exchange (keep one input as well as the XOR), and then no branch would ever merge. Next if wanted: the reversible exchange, where nothing is forgotten, and whether anything like the gates still means anything there.
