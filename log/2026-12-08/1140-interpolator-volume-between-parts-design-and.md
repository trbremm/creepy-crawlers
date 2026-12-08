## 2026-12-08 11:40 — Interpolator volume between parts: design and predictions (before running)


**Owner (thread):** "Would an interpolator volume work?"

**My reading.** Between part A and part B, put a short bridge of k slices whose parameters blend step by step from A's slice into B's slice, with no training at all. The hope is that each bridge slice speaks a language only a little different from its neighbours, so the code can drift from A's to B's in small steps that each slice can follow.

**Design (`ribbon/interp.py`).**
- The field-port parts `dip` (LOG 10:19, the 5 learned parts), with parts joined directly; no field port.
- Bridge slice i of k uses a = i/(k+1):
  - every parameter (r, z, curves B and G, self-gain A, bias, input gains) is (1 − a)·A + a·B;
  - the angles are blended along the shorter way round;
  - B's points are first matched to A's points by place: both sets are sorted by angle, and the cyclic shift with the smallest total distance is used (scipy is not installed), since point k of A has no relation to point k of B.
- Bridge slices count as body slices (lag 1, no flip) and are scored too.
- k = 0 (direct), 2, 4. Pair table over all 20 ordered pairs of learned parts (6 + bridge + 6). The comparison is the hand-written field port (20 of 20) and direct joining (13 of 20 phase-free, 12 strict).

**Predictions.**
- I1. A bridge helps a little but does not match the field port: 14–17 of 20 pairs phase-free at k = 4.
- I2. Pairs of different jobs (body ↔ invert) gain least. A blend of a part that passes the wave and one that flips it is a slice that does neither, and will be weak.
