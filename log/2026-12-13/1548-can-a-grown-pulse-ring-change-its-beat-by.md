## 2026-12-13 15:48 — Can a grown pulse ring change its beat by switching a contact without losing the packet (prediction)

Owner 15:46: start the compiler work from #46 genome-fold (PR 330, volumes/genome.py, log 1423) and its open question: "can a live circuit adapt to a changed beat by altering a contact while preserving the travelling packet?" Lookup "contact switch beat packet": nothing on the shelf or in the lessons.

**Design.** The grower's own lattice and cells (exact scalar relays, unit delay, square grid). A chain of N cells folded so that two cells touch the head: cell a-1 (short ring, beat a) and the tip N-1 (long ring, beat N). Plain sign (no seam), so beat = ring length; both lengths even (checkerboard). The head reads one contact, chosen by a live flag. Two contact models:
- (i) **chain intact**: the docked cell a-1 still feeds cell a, so the short ring sheds a copy down the tail every lap (it dies at the undocked tip);
- (ii) **insulated dock**: while a-1 is docked it stops feeding the tail (like the grower's insulated internal neighbours).
Switch at every tick of a lap, both directions (long -> short, short -> long), and with two local switch rules: when the head holds the packet, and when the tail is empty. Each switch is scored after 4 new periods: **kept** (one packet, flashes every new beat), **lost** (no packet), **doubled** (more than one packet). Pairs (a, N) = (4, 6), (8, 10), (6, 10). Exact replay in volumes/engine.

**Predictions.**
1. Shortening at a random tick keeps the packet only when it is in the first a cells: a/N of switch ticks (e.g. 8/10), lost otherwise, in both models.
2. Lengthening: model (ii) keeps it every time; model (i) doubles it whenever a shed copy sits in the tail: (N-a)/a of ticks (2/8 for 8->10).
3. "Switch when the tail is empty" keeps exactly one packet for every tick and direction in both models (it only waits at most one lap).
4. "Switch when the head holds the packet" is safe for shortening in both models and for lengthening in (ii), but in (i) the copy shed the lap before can still be in the tail: doubles when N-a > 0... (I expect it to fail lengthening in (i)).
What would change my mind: any lost or doubled packet under the tail-empty rule.

Added before the run, as a fourth rule: **switch when the docking cell a-1 itself holds the packet** (reads one cell, the one that changes contact). Prediction: kept every time when shortening; when lengthening, kept in both models whenever a > N - a (the copy shed one lap earlier has already run off the tip), which holds for all three pairs.

Control added before the run: pairs (4, 8) and (4, 10), where a <= N - a, so the dock rule should DOUBLE the packet when lengthening in the intact model.

### Results (`python autobrain/dna/contact_switch.py` -> autobrain/out/contact_switch.json; exact replay, every switch tick of a lap)

Lattice: the grower's pivots (4 hinges allowed) find a fold where both cell a-1 and the tip touch the head for every pair (8/10: hinges at 3, 4, 8; 6/10 needs 4 hinges, none with 3). The circuit is the logical ring; the fold shows the contacts exist on the square grid.

| pair a/N | switch rule | shorten (both models) | lengthen, intact | lengthen, insulated |
|---|---|---|---|---|
| 4/6 | now | kept 4/6, lost 2 | kept 2/4, doubled 2 | kept 4/4 |
| 8/10 | now | kept 8/10, lost 2 | kept 6/8, doubled 2 | kept 8/8 |
| 6/10 | now | kept 6/10, lost 4 | kept 2/6, doubled 4 | kept 6/6 |
| all three | head holds packet | kept all | **doubled all** | kept all |
| all three | tail empty | kept all (wait <= 4) | kept all | kept all |
| all three | **docking cell holds packet** | kept all (wait < N) | kept all | kept all |
| 4/8, 4/10 (controls) | docking cell | kept all | **doubled all** | kept all |

Every prediction held, including the controls. Answer to the owner's question: **yes**. A live ring changes its beat by moving one contact and keeps its single packet, if the contact moves only when the docking cell itself carries the packet. That reads one cell, the cell that changes contact, so it is fully local. Two conditions: the shed copy must be gone (true when the short ring is longer than the tail, a > N - a), or the dock is insulated (it stops feeding the tail while docked). Switching at a random tick loses the packet on (N - a)/N of shortenings and doubles it on (N - a)/a of intact lengthenings; switching when the head holds the packet is worse for intact lengthening (doubles every time).

Cost: the beat changes only after up to one lap (wait < N ticks). Plain rings only (no seam and detector); the beat follows ring length. Not trained, not live in a body. **Toy owed:** a "change the beat" control on docs/volume/genome.html (the genome page is #46's; it has its own browser check).
