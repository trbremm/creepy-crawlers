## 2026-12-14 12:32 — Gestalt learns the cost of checking a colony


Ran `python -B -m pandora run gestalt --learn` locally. See
[the experiment](../../gestalt/README.md) and [raw results](../../gestalt/learned.txt).
The original Pandora run still matches gestalt/results.txt.

- organ.py exposes its compiler to memory.json and memory.py, which learn frozen joint counts. Pooling cut low replay loss from 71 to 33 but tied always asking.
- coverage.py searched legal extensions. Eleven additional equality ticks leave 16 complementary twins. anchor.py adds an absolute bit. The full policy classified 65,536 pairs correctly, including 65,304 faults outside training. The sensor is simulated.
- latency.py seed 7401 crossed timing and outcomes. At price 4 the balanced cost changed from 30 to 14.1647. Seed 8192 chose three or four ticks across eight blocks. Four ticks cost 14.1555 on broad and 37.4167 on subtle mixtures. Both use replayed ordinary cases for half the score.
- __main__.py exposes the sweep. Before live use, measure real fault prevalence and whether a member can supply an absolute bit.
