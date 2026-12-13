## 2026-12-13 21:03 — Sheet format: arrow components and per-element situations

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L55 (you changed volumes/ladder.py) Paraphrase agreement is not correctness: longer definitions raised agreement 15→19/24 as correct agreement fell 15→12; editing only MAX broke 4/4 sums. **Do:** score interpretation
  reflex L43 (you changed volumes/ladder.py) A capability plan written by reading the code still got 2 of 9 want lines wrong (wrong clock checkpoint, a missing quarter-turn delay); only a parity replay of the lowered board ag
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Lookup: L56 (equal inputs hide a swap: ring situations need one value per element) and L100 (state what the want needs, not a build's numbers) apply.

**Why.** The compiler thread's PR 357 lowers the fish head: eye0..eye11 inputs, and the bearing part carries an arrow m (m_x is food ahead, m_y is the side: a blob at direction 3 gives (0, +.19), at 9 gives (0, -.19)). The sheet called bearing a dip, and the head's situations are prose, so no head clash runs and the head's 4 mutants survive.

**What changed (format only; the fish sheet follows once PR 357 is on main).** `volumes/ladder.py`: an expect row may carry `component` x or y, only on an arrow port. A situation's list value must have one value per element on a ring port and be [x, y] on an arrow port. Two tests added.

**Planned fish sheet change.** bearing becomes an arrow port. locate gets numeric eye rings: eye3 = .3 → bearing.y > 0, eye9 = .3 → < 0, eye0 = .3 → bearing.x > 0 and |y| small. turn gets bearing situations [0, ±.5]. vigour gets all .3 → v in [.9, 1.1], all 0 → [.3, .5], and one element at .3 → full vigour. The last case pins that the threshold reads the peak of the eye ring, not its mean (owner's hand fish: over 1/20).
