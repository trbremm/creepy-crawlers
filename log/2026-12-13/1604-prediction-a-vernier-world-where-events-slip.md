## 2026-12-13 16:04 — Prediction: a vernier world where events slip the rings that link them

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L102 A volume can recall in context like a transformer (a strip carries the past one slice per tick; a content-weighted mean reads it), but only while its links are wider than the gaps between points:
  lesson L58 Below 1x, fineness (state beyond ring harmonics 0-3) predicts which parts lose better than linearity. A sparse sample settling its own links offline to match its 1x self rescues 10 of 12 losing pa
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner, 15:59: `RESEARCH: that and its connection to hypervolumes (time as a dimension) for design. And try to tie it back to the compiler and refine how the genome should work`. "That" is the owner's loop: interference patterns decide the neighbourhoods, and what happens in the neighbourhoods changes the patterns. Session `claude:oannr4`. I act as manager, project adviser and treasurer in one context (disclosed); one blind adviser in a fresh context predicted before any run.

**Looked up first** (`python lookup.py moire interference geometry`, `genome`, `causal universe`, `grow geometry`): no lesson on geometry that moves. Reused: the pulse ring of the genome ([14:23](1423-drfrankenstein-grows-a-folded-pulse-circuit.md): unit delay per cell, one packet, tip contact), the moiré intersections of short loops ([14:10](1410-moire-intersections-without-a-long-loop.md): rings 5 and 7 predict 35), and L141 on PR 334 (a contact may move only while the signal sits at the moved cell). Not reused: any trained part. Nothing here is schooled, so the density rule is tested as a question (what does the moiré do at 2× points?), not as a training mix.

### The world (all of it supplied by hand)

Two rings on one circle of p·q fine units, gcd(p,q)=1. Ring A has p points at i·q, ring B has q points at j·p + s; s is the slip between the rings. Two points are linked only where they coincide (the volume rule: links come from where points lie, radius below one fine unit). Packets travel one point per tick on each ring.

- **World 1, coincidence kick.** An event is a tick where both linked points hold a packet. Each event slips the rings by k units. One parameter.
- **World 2, distinction-gated exchange.** If exactly one linked point holds a packet it hops to the other ring and slips the rings by +k (A to B) or −k (B to A).
- **Controls.** k=0 (geometry never moves); open loop (the slip changes by k every tick whatever happens); a scrambled map (slip to contact replaced by a random bijection, the blind adviser's control); a plain mod-pq counter that resets on firing.

### Predictions (before running)

Principle behind the choice: a moiré is a lever. One fine unit of slip (1/pq of a turn) should move the contact a whole point, so a small act can rewire.

1. Exactly one contact at every slip (Chinese remainder). Both advisers.
2. World 1, one packet per ring: events strictly periodic with period d = k·(q−p)⁻¹ mod pq; every period 1..pq has exactly one k; k=q−p gives an event every tick with pair and contact travelling together. Both advisers, independently.
3. Closed loop reaches its rhythm from every one of the (pq)² starts; open loop fires from only 1/gcd(d−1,pq) of them and with the wrong period. Recurrent states d·pq of (pq)²: log2(pq/d) bits of the start are forgotten. So the faster the particle beats, the more history it erases; k=0 forgets nothing. Blind adviser's numbers; I predicted the direction only.
4. World 2: conserved packet count; frozen only when both rings are empty or both full; a lone packet ping-pongs; it rides the contact at k=−(p+q), a different k from World 1; not reversible for k≠0. Blind adviser. I had predicted the ride at k=q−p for both worlds, so the two advisers disagree here: **this is the first disagreement to test.**
5. Density: with m× points on both rings the single contact becomes m contacts or none; the tolerance needed is of order 1/(pq) of the circle. The moiré lives in the sampling, the opposite of a field part. Both.
6. Rival (blind adviser): World 1 is tick for tick a mod-pq counter that resets on firing, so by itself it is no evidence for geometry. What the geometry must supply is that the contact moves by the same step at every slip; the scrambled map should destroy the strict rhythm. If the scrambled map keeps it, the geometric account is wrong.
7. Space-time: unrolled in time the packets are two helices and the events a lattice; the kick shears that lattice from (pq ticks, 0 slip) to (d ticks, k slip). Designing a beat is then choosing a lattice in space-time, and the cells needed are p+q for pq instants.

Would change my mind: a k where prediction 2 fails on any coprime pair up to 13; a scrambled map that keeps the rhythm; World 2 attractors that depend on the start in a way no conserved quantity explains.

Treasurer (same context): the whole census is seconds of CPU; fund it exhaustively for all coprime pairs up to 13, World 2 for pairs up to 5×7 (all patterns), one density and jitter probe with 5 draws, then one compile through the real scalar engine. Stop there and write the genome proposal; do not tune kick laws.
