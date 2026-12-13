## 2026-12-13 16:23 — Prediction for the reversible (many-worlds) exchange universe

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L143 In the XOR exchange universe, losing history is arithmetic: a ring of N keeps 2^(N-2^v) states for ever (N = odd*2^v); only rings of 4, 8, 16 forget everything, and 768/843 three-contact worlds l
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 16:23: "I was angling at many worlds interpretation". In many-worlds the evolution is reversible: worlds never merge, nothing is forgotten globally; each branch only loses track locally. Design: the reversible twin of the ring universe (Fredkin's second-order trick): each new event is the XOR of its two parents **and** of the event that stood at the same place one generation earlier, `s(t+1) = (1+x) s(t) XOR s(t-1)`, starting from the first row and an empty row before it. The pair (this row, last row) determines everything, so no branch ever merges. Measured exhaustively (ranks over all 2^N first rows): what one row holds, what two consecutive rows hold, what each half of a row holds, and the bits shared only between the halves (mutual information `r(A)+r(B)-r(A∪B)`).

### Predictions
- Two consecutive rows always hold all N bits, on every ring (by construction; a check of the code).
- One row alone still loses bits at some depths, but unlike the irreversible ring never stays at zero: power-of-two rings come back (recurrences), because a reversible map on a finite set is a permutation and every history returns.
- Half a row holds at most N/2 bits; the mutual information between halves rises above zero after the first exchange: the history a half cannot read is in the correlations, not gone. I do not know whether it saturates or oscillates.
