## 2026-12-13 17:32 — Pillbug grown from a genome: results on 432 trips


Owner brief (RESEARCH, 16:58): "create the pillbug again, but try to use genome and self growing brain. Use relevant new findings on cognition and information theory from the project". Design and predictions: LOG 2026-12-13 17:00. Signed claude:in2zza.

**Evidence kind:** live body (movement changes the next sensation), frozen hand-schooled shell, drive and leg cells; nothing here was trained by gradient. Learning is the bug's own bookkeeping during the trips.

## What was built

- `pillbug/genome.json`: the genome. Six want lines inherited from the designed pillbug (PR 339), a beat gene "Flash every 16 ticks", a cost memory (how fast to trust a felt cost, how far back it remembers), a stone memory that starts with 0 cells, arousal = need x (1 - cover).
- `pillbug/grown/clock16/`: the beat gene grown by `volumes/genome.py` into a ring of 8 cells with a sign seam. `docs/pillbug/grown.mjs` runs that ring; read as a dipole over half a circle it is the phase arrow of the legs (flashes at 0, 16, 32, 48, 64, same as Python).
- `docs/pillbug/grown.mjs` `grownHead`: tiredness as a sense. The drop of the reserve per metre is booked per gait x ground x slope (down, level, up); the one-off spend of getting a roll going is learned apart as the cost of switching; beliefs fade back to the genome's with distance (horizon 10 m). The roll want is the designer's G8 arithmetic on those learned numbers. The stone memory is a strip (age = distance along it) that grows 4 cells when the bug touches a stone again soon after its memory ran empty.
- `docs/pillbug/sim.mjs`: the brain now also gets energy, need, curl, speed, distance moved and the tilt under the body; the leg phase can come from the brain's clock. Defaults unchanged (hand arm 405/432, as in PR 339).
- Toy: "Wants designed: Grown from a genome", memory kept between trips until reload, readout of the learned costs.

## The comparison (motor bill with legs paying the lift; 432 trips per arm)

6 arenas x 4 densities (8, 16, 32, 48 points) x 6 fresh worlds (1301..1811) x 3 board seeds. "naive" = grown brain fresh from the genome on every trip; "lived" = after a childhood of 6 trips (one per arena kind, 8 points, nursery worlds 2003, 2111, 2221), memory carried through the molts and still learning. `OUT=... node pillbug/grown-probe.mjs`, table in `pillbug/results/grown-432-20261213.txt`.

| arena | hand | designed | grown naive | grown lived |
| --- | --- | --- | --- | --- |
| smooth | 72 · .295 | 72 · .263 | 72 · .258 | 72 · .258 |
| mixed | 72 · .526 | 72 · .509 | 72 · .474 | 72 · .474 |
| gravel | 72 · .437 | 72 · .437 | 72 · .452 | 72 · .452 |
| hills | 72 · .547 | 72 · .530 | 72 · .634 | 72 · .533 |
| ramp | 72 · .627 | 72 · .632 | 72 · .681 | 72 · .630 |
| stones | 45 · .763 | 70 · .719 | 54 · .709 | 49 · .673 |
| **arrived** | **405** | **430** | **414** | **409** |

(arrivals of 72 · mean share of the reserve spent.) Stone contacts per trip: hand 38.8, designed 46.3, naive 61.3, lived 72.9. All grown failures are starvation among stones, in worlds 1511 and 1811.

Learned numbers: rolling on smooth ground 0.055-0.07 of the reserve per metre (the designer's card said 0.113, which had the start-up folded in), getting going 0.09-0.14 (genome 0.045), rolling uphill 0.33-0.37, walking uphill 0.30.

## Findings

1. **A lethal lesson cannot be learned in life.** Born with the typed price list (rolling on gravel 0.17/m) and allowed to learn, the bug dies on its first gravel: one tick costs 0.16 of the reserve, three ticks (60 ms) empty it. `typed` arm at 16 points: mixed 0/18, stones 3/18. So the measured gravel cost went into the genome; learning in life is for costs that leave time to change one's mind. Prediction G1 (naive survives its first gravel) failed.
2. **Every cause the bug cannot sense becomes a false lesson about a cause it can.** Four bookings failed before one held, each kept as a control arm (18 trips each, 16 points):
   - raw drop per metre: the start-up push taught "rolling is dear"; hills 0/18, ramp 0/18;
   - only steady speed teaches: gravel is never steady; ramp 12/18;
   - drop minus motion energy gained: start-up heat still booked per metre; hills 0/18, ramp 0/18;
   - no slope sense (one bucket): the childhood's hills taught "rolling is dear everywhere"; lived hills 11/18, ramp 7/18, and it walks the smooth floor (.450 against .258);
   - braking before gravel and bumping stones booked as ground cost: hills 13/18, ramp 12/18.
   What held: entering a gait is a one-off learned apart, the running cost is net of motion, sorted by felt tilt, and ticks with a known other cause (whisker pressed, leaving the gait) teach nothing. This is L120/L144 turned on learning: a cost must be sensed to change behaviour, and its cause must be sensed to be learned right.
3. **Childhood pays on slopes, nowhere else.** Naive uncurls on its first hill (hills .634, ramp .681), lived does not (.533, .630, level with the designed bug). On smooth, mixed and gravel the two are the same to three digits: one trip is enough there. G3 confirmed (slopes pollute one shared bucket) and fixed by the tilt sense.
4. **Learning beats the card where the card averaged.** Mixed .474 against .509 designed and .526 hand: the bug learned that a roll already going is cheap and getting going is dear, so it switches once instead of twice. `nolearn` (genome belief, no learning) gets .506.
5. **The stone memory grows where it should and does not help.** 0 cells on five arenas, 13.9 cells on stones (max 28). Contacts rose (61-73 against 46), arrivals fell against designed (54 and 49 against 70). Summed readout turned the ball round into the stone (0/18, 1700 contacts); mean readout neither helps nor hurts (`nogrow` 14/18, `lived_nogrow` 16/18 at 16 points). G4 failed. The grown bug's stone trouble comes mostly from the cost learner: bumps make rolling look dear there (rollSmooth .094-.107), it walks more (1.55 m against 1.36) and runs out.
6. **The grown clock walks, a little worse.** Gravel 72/72, 3% more energy, 19.9 s against 18.0. The ring gives 16 phases, the hand clock is continuous. G5 mostly held.
7. **In the toy the grown bug walks the hills** (50 s, 60% of the reserve; hand and designed 50%). With "Load sense" off, the toy's legs do not pay for the lift, so walking uphill costs 0.19/m and rolling uphill 0.25-0.28: the lesson is right for that world. The loss is in the choice: it assumes the slope underfoot lasts all the way to the shelter, so it gives up a roll it has already paid for on every rise. Not fixed here.

**Which cases selected the rule:** the booking rule was reached over six runs on the same test worlds at 16 points, so those worlds are not fresh for the rule (the nursery worlds are separate; densities 8, 32, 48 were first seen in the final run). Pool lead `debt/pool/2026-12-13-a-pillbug-that-learns-gait-costs-from-its-own.md`. Lesson L147 (merges L144, cap 80).

Not run: G6 as written (wiping memory at a molt), G7 (horizon sweep).

## Grown versus written

- **Grown or learned (5):** the leg clock's ring (from the beat gene), the two gaits' running costs on level ground, their costs up and down slopes, the cost of switching, the length of the stone memory.
- **Inherited in the genome (written before, not by this work):** the six want lines and the G8 arithmetic from the designer, the measured belief (gravel!), the frozen shell, drive and leg cells.
- **Written by hand for this work (10 numbers, 4 rules):** trust 0.1 m, horizon 10 m, "still gaining speed" 1%, slope threshold 0.03, strip step 4 cells, budget 64, re-touch 50 ticks, beat 16, motion energy per v^2 0.1463 (a body fact), molts; the rules "entering is a one-off", "net of motion", "known other cause teaches nothing", "grow when touched again with empty memory".

Roughly: the wiring diagram of wants is still written; what is grown is every number that says what the world costs, plus the clock.

## Next

Expectation over the rest of the trip instead of the slope underfoot (finding 7); a sense for "I bumped" as a cause of cost among stones, so that stones stop teaching about floors; the horizon sweep; wipe-at-molt.
