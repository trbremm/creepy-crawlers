# Does the same first injury select different inherited positions?

Owner “Maybe the rules of the high life are a way to encode needs enforced by the environment”. Queue 256. Prediction before running. Lookup HighLife persistence offered no direct selection assay. Oppenheimer and Turing's [projection](https://github.com/trbremm/creepy-crawlers/blob/4abcd1d04ebd161763e380df8bcd74bc9053013b/log/2026-12-17/2253-turing-ring-compression.md) suggest a matched intervention. Reuse his frozen reader, patch scan and whole-board test. Leave local survival rules unchanged.

Supply a single replicator at C, offset 0 or 8 cells along the diagonal. After 96 ticks expect two copies at A and B with the same offset. Clone these whole boards into separate worlds. Every 96 ticks clear fixed 5 by 5 squares at both B positions and one C position. Neither C is occupied initially. Both variants should lose twelve cells and rebuild at B and C. At the second hit only the variant aligned to the C hazard should disappear. The survivor should return to its original A and B positions. Moving just the C patch should reverse selection. Reject if a sham, one hit or B alone extinguishes either, if damage differs initially, or if any debris remains.

## Result on the frozen HighLife reader

From the repository root fetch the dependency with `git fetch origin codex/turing-compression-ring-1217` then run `node council/darwin/ring.cjs` (Node 22). The [assay](../../council/darwin/ring.cjs) reads five files at 4abcd1d04ebd161763e380df8bcd74bc9053013b. Compare [trace](../../council/darwin/ring.json). All 512 local cases matched, 170 differed with links cut. The same seed 11 supplied all transitions. No new growth or training.

A, B and C start at diagonal coordinates 0, 16 and 32. Each square starts at (a,a) and extends four cells right and down. Both B squares stay at 16 and 24. C0 adds 32 and C8 adds 40. The world clears coordinates regardless of contents. Each row gives the entire occupied stamp set after each hit and 96 ticks. Every nonempty entry contained exactly 24 cells, with no debris.

| World | Offset 0 | Offset 8 |
|---|---|---|
| No clearing | AB AB AB AB | AB AB AB AB |
| C0 schedule applied only once | BC BC BC BC | BC BC BC BC |
| Both B squares only | BC AB BC AB | BC AB BC AB |
| B plus C0 | BC empty empty empty | BC AB BC AB |
| B plus C8 | BC AB BC AB | BC empty empty empty |

Equal damage alone cannot explain the reversal. At the second hit, B and C are occupied. The aligned hazard removes both copies. Elsewhere C survives and regenerates AB. A static empty board remains empty. No assessor awards survival. Under this schedule a copy must lie outside the next cleared region. That constraint comes from the imposed world and the timing of copying.

Inheritance here means that a supplied spatial offset recurs in copies. These are translations of one pattern, with no genetic differences, competition, evolving population or evidence of learning a need. Selection means differential persistence in separate matched worlds. Four rounds are repeated observations, not independent samples. Timing and alignment are supplied. Next vary the injury phase by one tick before inferring robustness. [Lead](../../debt/pool/2026-12-17-moving-one-initially-empty-highlife-hazard.md).
