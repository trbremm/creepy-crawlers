## 2026-12-08 11:20 — Tentacle on the field port: results; every seed pair joins, as well as the 2-number port; a turned ring fails completely


Results of the plan in LOG 10:35 (`walk/tentfield.py`). Cloud. Parts 3 seeds each; boards on the 300 test touches as before (`walk/results/feel/tfield_boards.json`, `tfield_turned.json`; logs in `walk/results/feel/logs/`). Weights: `walk/runs/tfield_head{,_n16}_<s>.pt`, `tfield_bend_<s>.pt`.

**Boards.** Held, receiver seeds 1 / 2 / 3; "senders" = the 3 touch-school rings plugged into that receiver:

| Segments | Designed field | Senders, port at once | Senders, port 0.4 s late | Zero | 9-pair mean at once / late (2-number port, LOG 07:22) |
|---|---|---|---|---|---|
| 8 | 63 / 53 / 58 | 55–58 / 48–50 / 52–53 | 59–62 / 51–52 / 53–55 | 0 | 53 / 55% (51 / 51%) |
| 12 | 83 / 78 / 83 | 76–77 / 69–76 / 70–72 | 76–79 / 72–74 / 71–74 | 0–1 | 73 / 74% (73 / 77%) |
| 16 | 81 / 72 / 76 | 65–71 / 63–70 / 65–71 | 89–92 / 85–89 / 89–92 | 0 | 67 / 89% (67 / 88%) |
| 24 | 56 / 38 / 37 | 28–34 / 22–24 / 23–32 | 63–68 / 64–78 / 74–79 | 0 | 27 / 71% (41 / 63%) |

Launched ≤ 1.3%.

**Dialect check** (sender 1's ring turned, late port, 16 segments, receivers 1 / 2 / 3): turned 90°: **0 / 0 / 0%**; turned 180°: **4 / 3 / 0%**.

**Predictions (10:35):**
- G1 (designed field ≥ 80% of the rule on 8 / 12 / 16 in 2 of 3): **held**, 2 of 3 (receiver 2 is just under on 8: 53% against a bar of 54%).
- G2 (every pair on 16 within 10 points of its receiver's designed-field score): **failed**, 6 of 9; the three misses are 11–16 points below. With the port late every pair is at or above the designed field at once.
- G3 (9-pair means within 5 points of the 2-number port): **held on 8, 12 and 16**, at once and late. On 24, at once 14 points lower; late 8 points higher.
- G4 (turned 180° ≤ 10%, 90° ≤ 30%): **held** (0–4%).
- G5 (zero field 0%): **held** (≤ 1%).

**Reading.**
- The tentacle now runs on the field port: per segment a ring of 16 points whose arrow, read from the points' places with no trained read-out, carries the touch. A hand-written port slice rewrites it clean, and a separately trained bend cell reads only that ring. Any of 3 senders works with any of 3 receivers.
- It does as well as the 2-number port on 8–16 segments. That is expected: the clean ring carries the same 2 numbers.
- The geometry is the language. Turn a sender's ring by 90° or 180° and the joined arm holds nothing. The parts share no learned convention, but they must share the frame. This is the risk PR 28 named, now measured.
- Same weak spots as before: with the port on at once, 16 segments sit about 20 points below the late port; 24 segments is weak at once. The careful ES fine-tune (LOG 11:06) fixed the first on the 2-number port; it has not been run on the field-port cells yet.

**Next (options):** the same careful ES on the field-port bend cells (3 seeds, about 1.5 h with boards); put the field port on the page; shelve the parts in the part library once its PR lands (kind `module`, runtime functions in `tentfield.py`).
