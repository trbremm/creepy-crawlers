# The vernier world: geometry that its own signals move

Owner, 2026-12-13: *"What happens when the interference patterns themselves determine the neighbourhoods and transition rules? Geometry creates computation, computation changes geometry"*, then `RESEARCH: that and its connection to hypervolumes (time as a dimension) for design. And try to tie it back to the compiler and refine how the genome should work`.

Toy: [A spark that moves its own door](../docs/volume/vernier.html). Log: [predictions](../log/2026-12-13/1604-prediction-a-vernier-world-where-events-slip.md), [results](../log/2026-12-13/1624-vernier-world-results-the-slip-is-the-beat.md). Everything here is exact integer arithmetic. Nothing is trained.

## The answer in short

1. **The loop closes, and it makes a clock.** Two rings of p and q points (no common factor) touch at exactly one pair of points, a moiré "door". When each meeting of two sparks at the door slips the rings by k fine steps, the sparks meet again every d = k ÷ (q − p) ticks (counted round p·q). One number picks any beat from 1 to p·q on p+q points, and the sparks find that beat from every start. Checked on every start of all 45 coprime pairs up to 13 points: 2,648 of 2,648 slips.
2. **Becoming a particle means forgetting.** The world that has found its beat has d·pq possible states out of (pq)²: log2(pq/d) bits of where it started are gone. The spark that rides its door (a meeting at every tick) has forgotten all of it. Rings that never move forget nothing and never make a beat they did not already have.
3. **The beat by itself is not evidence for geometry.** A counter that restarts when it fires gives the same flashes, tick for tick (2,648 of 2,648 slips, 97 sampled starts each). What geometry supplies is that the door moves by the same jump at every slip. Shuffle which slip opens which door and the steady beat survives for one slip per pair only: no slip at all.
4. **Time as an axis turns the question into drawing.** Drawn with time running down, sparks are slanted lines, the door is a line, meetings are a lattice of dots, and the slip tilts that lattice. Seen from the travelling sparks the moving door is a *still* contact a fixed number of cells before the head. That change of view is what let the present compiler build it: 420 of 420 beats pass exact replay in the scalar engine, with no change to `volumes/`.
5. **For the genome:** a beat should be written as ring sizes plus where the spark comes back in, not as a count of cells. Details below.

**Beside Codex's version.** The same hour Codex ran the loop on a 2-D board whose cells shift the fringes that pick their neighbours ([15:56](../log/2026-12-13/1556-when-life-shifts-its-own-moire-fringes.md), [toy](../docs/volume/fringe-life.html)): the feedback changes fates at once, with no claim yet about what it organises. This is the small exact end of the same question: one door, one slip, every start counted, and a law for what the feedback makes.

## What is supplied and what follows

| Supplied by hand | Follows (checked exhaustively unless marked) |
| --- | --- |
| Two rings on one circle, p and q points, gcd 1 | Exactly one linked pair at every slip (45 pairs, every slip) |
| Links only where points coincide | One fine step of slip (1/pq turn) moves the door a whole point |
| Sparks move one point per tick | Beat d = k·(q−p)⁻¹ mod pq; every beat 1..pq from one k; ride at k = q−p |
| A meeting slips the rings by k | Reached from all (pq)² starts within pq ticks; d·pq states remain |
| | Open loop (a clock slips the rings): fires from 61% of starts on average (45% to 85% by pair), right beat for 1 slip per pair |
| | Scrambled door map: one steady beat for 1 slip per pair (k = 0) |

**Second world (a lone spark crosses the door and pushes).** 7 ring pairs, every pattern on both rings, every slip (146 settings, up to 143,360 states each). Spark count and (slip − k × sparks on the outer ring) are conserved in all 146. Nothing freezes except empty or full rings. A lone spark bounces between the rings with stays of (−k·q⁻¹ mod p) and (−k·p⁻¹ mod q) ticks, 146 of 146; it crosses at every tick only at k = −(p+q). With no slip the two rings act as one ring of p+q points: nothing is forgotten and no cycle is longer than p+q. With any slip 0.8 to 4.7 bits are forgotten and cycles run up to 140 ticks on rings of 5 and 7.

**Predictions.** The blind adviser and I agreed on the beat law, the basin and the density trouble before running. We disagreed on the ride in the second world: I said k = q−p as in the first, the adviser said −(p+q). The adviser was right, 7 of 7 pairs. The adviser also named the counter rival and the scrambled control; both came out as predicted.

**Where it is thin.** Jitter and density: one pair (5 and 6), 5 placements, ride only. With links half a fine step wide, a jitter of 0.2 fine steps (1/150 of a turn) lost the ride in 3 of 5 placements and 0.3 lost it in 5 of 5. Twice the points on both rings (10 and 12) gives two doors, not one, and the old slip then fires half the time. This is the opposite of a field part: **the moiré lives in the count of points.** What survives more points is the difference q − p (10 and 11 has one door again), not the ratio. Treat this paragraph as a lead.

## Time as an axis: what designing in space-time buys

Lay a strip flat and age is distance ([the hybrid's memory strip](../hybrid/README.md)). Roll it up and you have a ring: time counted round p. Two rings with no common factor wind time round a torus that does not repeat for p·q ticks. A contact is a point on that torus and an event is the wound line passing through it. The [moiré intersections](../log/2026-12-13/1410-moire-intersections-without-a-long-loop.md) of this morning (rings 5 and 7 predict 35) are a moiré along the time axis. The door between two rings is a moiré along a space axis. The feedback couples them: an event in time moves the door in space by the amount that fixes the next event in time.

What this view gave in practice:

- **A behaviour is a lattice, and the geometry can be read off it.** "A flash every d ticks" is a row of dots down the time axis. Choose ring sizes whose product covers d; the lattice then says where the spark must re-enter: d mod p and d mod q cells before the head ([grow.py](grow.py)).
- **Sums buy products.** p+q cells tell p·q instants apart: 97 ticks from rings of 9 and 11 (20 cells, 29 scalar steps a tick). A plain ring needs 97 cells and today's genome refuses odd beats. This holds inside the family of unit-delay rings only. A binary counter needs 7 bits.
- **A change of view is a compiler pass.** The engine has no geometry that moves. In the frame of the travelling sparks the moving door is a fixed wire, so nothing had to be added.
- **A legality check.** Slopes are bounded by one point per tick, so a re-entry of 0 cannot mean "at once"; it means a full lap. That was the only illegal shape met here.

Not tested: rhythms with several flashes per period, behaviours that do not repeat, trained parts, memory strips and causal depth as shapes. The space-time drawing of those is a claim, not a result.

## Refining the genome (proposal to the genome and compiler threads)

Today ([volumes/genome.py](../volumes/genome.py)) a gene is a growth grammar (bud, turns, hinges, signs, budget) and the body is one ring whose length, or half of it with a seam, is the beat: even beats from 4 to 16, cells growing with the beat.

1. **Write a beat as pitches and entries.** `{"beat": 97, "pitches": [9, 11], "entries": [7, 9]}`. The pitches are ring sizes with no common factor; the entries are the beat's remainders. The meaning of a gene is then one line of arithmetic (the beat is the number below p·q with those remainders; 0 and 0 mean p·q), so the [front door](../autobrain/README.md) can check a model's gene by round trip. That answers L140, where "every 100 ticks" became a 10-tick genome that the checker and the grower both passed.
2. **Two layers: what is grown and what is set.** Pitches are body: changing them means growing again. Entries are contacts: they can move while the ring runs. A new beat takes effect at the next flash and the ring kept exactly one spark in 82,272 of 82,272 changes (every old beat, new beat and moment on 4 pairs; in the Python model, not yet in the engine). The reason is L141's rule met by construction: the contact only acts at the moment the spark is at the head.
3. **Let a signal set the entries.** Once entries are contacts, another part can write them. That is the owner's loop inside the compiler: computation choosing geometry. It needs one thing the IR lacks: a tap whose position is an input.
4. **The fold grammar needs an odd loop.** Two ring sizes with no common factor include an odd one, and the square grid cannot close an odd ring ([genome log](../log/2026-12-13/1423-drfrankenstein-grows-a-folded-pulse-circuit.md)). Options: a triangular grid, a seam that fixes the parity, or rings as point rings outside the grid. Not solved here.
5. **Counts are part of the gene.** A moiré part is `made_of: geometry` with exact point counts and a tolerance of about 1/(p·q) of a turn. Its density line should say that density does not apply and give the jitter it survives.
6. **Say what must be remembered.** A part that keeps a beat forgets its start (log2(pq/d) bits); a part with still geometry remembers and cannot retime itself. A gene could state which of the two is wanted, and the compiler could refuse a design that asks for both from one pair of rings.
7. **Check the lattice, not four periods.** The genome's check runs four periods of one start. For this family the whole lattice is known in closed form, and the census over every start is seconds.

Asked of the other threads through [debt/research](../debt/research/): the genome thread whether (1) and (2) fit the CUE schema; the compiler thread for a ring-with-re-entry assembly and an input-selected tap.

## Replay

```
python -m vernier.world          # both censuses (about 15 minutes; world 2 alone: python -m vernier.world 2, 13 s)
python -m vernier.density        # jitter and more points (lead)
python -m vernier.grow           # every beat through volumes.engine and volumes.artifacts
python -m vernier.switch         # change the beat while running
python -m vernier.export_js && node vernier/check_page.mjs   # the toy replays 120 Python traces
```

Results are in [results/](results/). `beat97.gene.json` and `beat97.circuit.json` are a gene and its verified artifact (`python -m volumes verify vernier/results/beat97.circuit.json`).
