## 2026-12-13 13:44 — A detector that asks a different question by moving


#41 observer-computation. Can the choice of how to observe supply a computation? In #40 the reader could still detect circular adjacency after losing the start of the sequence. PARTS.md ring close suggests a travelling packet. Here use the exact geometric rings in volumes/space_time_loop.py, with no learned relay.

Prediction before testing. Take B at tick eight after unit-stride transfer, disconnect it and spin it by two sites per tick. The detector moves one site per tick, either with or against the spin. Same eight samples, same speed, same starting point, same gate. A one-bit latch fires if any consecutive pair of samples is lit, including the last and first. Relative strides should be −1 and −3. So one observer should detect adjacent lights and the other a pair three sites apart. The rival is that both succeed by counting lights or covering all sites. Test every word and start, then isolate balanced two-light patterns of separation one or three. The two observers should disagree on every such case. With spin off the two observers should agree. Reverse the entire apparatus and check identical sample streams. A missed matched case or a changed stream under full reversal would reject the geometric explanation. Stop at this exact comparison. No cost claim beyond equal sample count, elapsed ticks, head speed and gate.

## Result

[Replay](../../volumes/observer_computation.py) and [raw counts](../../volumes/results/observer_computation.txt). Run `python volumes/observer_computation.py --audit`, then try `python volumes/observer_computation.py 10010000` and `python volumes/observer_computation.py 11000000 --spin 0`. Deterministic isolated geometry, no seeds. One CPU enumeration took about one second.

| Ring speed | Head speed | Correct for gap 1 | Correct for gap 3 |
|---|---|---|---|
| +2 | +1 | 2048/2048 | 1792/2048 |
| +2 | −1 | 1792/2048 | 2048/2048 |
| 0 | either | 2048/2048 each | 1792/2048 each |

The 2,048 cases are 256 words × eight starting positions. On 11000000 at start zero the two streams are 10000001 (fires across the end) and 10000100 (silent). On 10010000 they exchange exactly. Every trial preserved the number of lights and passed the full reversal check.

The wrong setting looked 87.5% right. On the predicted separating subset, eight two-light words at each of the two gaps × eight starting positions, it was right 0/128. In the full set, either output of the wrong detector is compatible with both answers. Reading its single bit differently cannot fix every case.

The head samples material site start + (head speed − ring speed) × tick modulo eight. Both strides visit every cell. Motion selects which cells become neighbours in time. The fixed gate supplies the coincidence test and remembers the first sample, previous sample and a hit bit. Only its final bit reaches the receiver. The wire trace is diagnostic. This is a classical measurement on a separately spinning copy of the transferred state. No learned choice, quantum effect or energy comparison. Stop here. Can a head discover the direction it needs from occasional rewards when the two answers usually agree?
