## 2026-12-13 15:45 — Prediction for the distinction-gated causal universe

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L70 Doubting the teacher whenever the body moves made the toddler's sense worse than never doubting, even in a seed that never fell; its own surprise helped most. **Do:** doubt what is wrong (surprise
  lesson L71 Clashes can pass wrong builds: the fish's killed 9/12 wrong boards; a ring clamped to one value hid a joint on the wrong clock copy, a sign-only interval passed half the steer gain. **Do:** count 
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Claude's own line next to Codex's first causal universe (owner 15:42: "Run it too. Information theory is becoming the end game now"). Codex's `volumes/causal_universe.py` is not on GitHub yet; I replayed the copy on Roland (read only, 6,396 bytes) and got its numbers exactly: 48 one-ring and 12 two-ring worlds, 1,680/1,680 distance predictions, 16,512/47,040 broken by swapped futures, distinct histories 256,128,...,2,1 by depth. I did not read Codex's newer files (`distinction_matter.py` etc.) before writing this.

Lookup (`python lookup.py causal universe xor parity distinction`, `pascal mod 2 sierpinski ring`): no lesson or part; the Pascal ring log entries (12-12 23:15-23:52) share the binomial pattern but are a different question. Nothing reused.

### Why the first universe forgets (reading of the code, before running anything new)

Each initial event takes part in two exchanges, so the first exchanges are the edges of a ring (or two rings). An event's siblings are the other children of its parents, so each layer is again a ring of 8 events, and each new event is the XOR of two neighbours. Writing a layer as a polynomial over GF(2), one step multiplies it by (1 + x) modulo (x^N - 1). For N = 8, x^8 - 1 = (1 + x)^8, so the step is nilpotent: it loses exactly one distinction per step and is zero after 8 steps. Parity survives longest because (1 + x)^7 = 1 + x + ... + x^7, the all-ones sum. The "influence" column is the number of odd entries in rows of Pascal's triangle (8 * 2^popcount(k), Lucas), wrapped round the ring.

### Predictions

- **P1 (the halving is arithmetic, not XOR).** On a ring of N events with N = m * 2^v, m odd, history drops to 2^(N - 2^v) distinguishable states after 2^v steps and stays there for ever. Ring 8 dies (2^0 = 1). Ring 6 keeps 16 states for ever, ring 7 keeps 64 (it loses only parity), ring 10 keeps 256, ring 12 keeps 256. The surviving part repeats with a period (the order of x on the odd factor). A universe built on a power-of-two ring is the only kind that loses everything.
- **P2 (gate on rings).** Gate: an exchange happens only when its result can differ between histories, which for XOR means the two parents do not carry the same distinction (their masks differ). On rings every event of a layer has a shifted copy of one mask, so the gate cuts nothing until the whole layer is constant; then it stops everything at once. Ring-8 worlds (all 60 pairings) extinguish at depth 8; rings whose length is not a power of two never extinguish. Gating does not create faster or slower clocks on a ring: time is uniform by symmetry.
- **P3 (gate on richer contact).** If each initial event takes part in three exchanges, layers are no longer rings and the gate can cut some exchanges while others continue. I expect local extinction (some worldlines end) with other regions still exchanging, so clocks differ between regions. I do not know whether these universes extinguish; I give it even odds. If something persists, I expect it to be the part of the mask space that the step cannot shrink (the analogue of the odd factor), not a new structure.
- **Change my mind:** if P1's formula fails on any ring 3-16 by exhaustive enumeration, the arithmetic reading is wrong. If the gate changes a ring's history count before it dies, P2 is wrong.
