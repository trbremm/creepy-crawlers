## 2026-12-13 16:35 — A vernier ring that learns a beat from one heard interval (prediction)

Owner 16:32 (via coordinator): `RESEARCH: apply recent learnings to the genome compiler and push further`. Learnings read: vernier world (PR 337, open; vernier/README.md: a beat = two coprime pitches + entries d mod p, d mod q; 7 genome proposals, (2) entries are contacts that can move while running, (3) "let a signal set the entries", needs a tap whose position is an input), L141 (move a contact only while the docking cell holds the packet), L140 (checks judge form, not meaning), causal-universe (PR 335, open: forgetting by merging), growth (check before carrying learning over).

Lookup "rhythm": shelf job signals/rhythm (rhythm_s1-3, trained interval readers, 0 ready), L54 (the rhythm fly reads the beat). Mismatch: those read intervals into a steer; nothing on the shelf stores an interval and replays it. This is a geometric alternative, not a replacement.

**Question.** Can computation set geometry inside the compiler, so that a circuit LEARNS a beat from one heard interval, keeps it after the input stops, and relearns when the beat changes, without ever losing or doubling its packet?

**Design** (`autobrain/dna/learn_beat.py`, exact scalar engine, nothing in volumes/ changed).
- A **timer pair** of rings (p, q cells, coprime), one spark each, both put back at the head by every tap. Between taps a spark's cell is the time since the last tap, mod p and mod q: by the Chinese remainder theorem the pair holds the interval exactly, up to p*q.
- A **clock pair** (vernier ring, as vernier/grow.py): when both sparks reach the head together it flashes and both re-enter at their entry contacts. The entry of each cell is a latch (the contact), so entries are state, not wiring.
- **Learning = copying through a mirror.** At a tap, the clock's entry latch on cell i is set iff the timer's spark sits in the mirror cell (n - i) mod n: re-entering where the timer spark is, reflected, brings the clock sparks back to the head together after exactly the heard interval. A tap also forces a flash (phase lock to the input).
- Cells: 2(p+q) relays + p+q latches. Memory: the learned beat sits in two contact positions, log2 p + log2 q bits = log2(pq) bits, nothing else.

**Predictions** (pairs (3,4), (4,5), (5,7), (7,8); every interval T = 1..p*q):
1. After two taps T apart, the clock flashes every T ticks for 4 more periods with no input: **all T, all pairs**, one spark per ring at every tick.
2. Relearning: taps at T1 then switching to T2: the clock flashes at T2 after one T2 interval, for all T1, T2 on (3,4) and (4,5); no lost or doubled spark (the entries are only read at a flash, L141 by construction).
3. An interval longer than p*q is learned mod p*q (aliasing): heard as T - p*q. The memory is exactly log2(pq) bits, so this is forced.
4. Control: a clock whose entries are copied WITHOUT the mirror (latch i set by the spark in cell i) learns the wrong beat for most T (right only when T = -T mod p and mod q, i.e. 2T = 0 mod pq: T = pq/2 or pq). 
What would change my mind: any T within p*q not reproduced, or any tick with 0 or 2 sparks on a clock ring.

### Results (`python autobrain/dna/learn_beat.py` -> autobrain/out/learn_beat.json; 3 s; exact replay in volumes/engine)

| rings | learned from one interval | engine steps per tick | no-mirror control learns | heard p*q+1 |
|---|---|---|---|---|
| 3 x 4 | **12 / 12** | 45 | only 6, 12 | gap 1 |
| 4 x 5 | **20 / 20** | 57 | only 10, 20 | gap 1 |
| 5 x 7 | **35 / 35** | 75 | only 35 | gap 1 |
| 7 x 8 | **56 / 56** | 93 | only 28, 56 | gap 1 |

Relearning, every old and new gap: **144 / 144** (3 x 4) and **400 / 400** (4 x 5), one spark per clock ring at every tick in every run. A certified artifact (5 x 7 rings learning 23 ticks, 116 explicit checks) builds and replays exactly (`artifacts.build`, `verify`). All four predictions held, including the control (right only where 2T = 0 mod pq) and the aliasing (heard pq + 1 -> beat 1).

**What it shows.** Computation can set geometry inside the present compiler with no new op: the clock's contacts are latches and a tap copies the timer's spark positions into them through a mirror. One interval, heard once, is enough; the circuit then keeps the beat with no input. Memory is exactly log2(pq) bits in two contact positions (5.1 bits on 12 + 12 cells and 12 latches for 5 x 7); the start time is forgotten, the gap is kept (vernier README point 2: becoming a particle means forgetting). The mirror is the only design choice, and the control shows it carries everything. L141's local rule holds by construction: entries are read only when the sparks are at the head.

**Toy:** [A clock that learns your beat](../../docs/volume/learnbeat.html): tap twice, it keeps your beat; it checks itself against 4 engine traces on load (4 of 4, Chromium, no console errors; stepped test: taps 12 apart -> "every 12 ticks").

**Not shown.** Noisy taps (a gap off by one is learned off by one: there is no averaging); several flashes per period; a body using it (BOLT's tap ear and the rhythm fly read gaps with trained parts). Cost is 2(p+q) relays + (p+q) latches, about 3x the vernier clock alone.

**Next.** Average over taps (two timer pairs voting? or a slow contact that moves one cell per tap toward the heard one: a learning rate in geometry); put the learner behind BOLT's tap ear; the vernier gene in the CUE schema with its meaning as arithmetic (round trip, L140).
