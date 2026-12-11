## 2026-12-11 21:24 — Relay ring serial word screen

Ran `python memory/sequence_tape.py` after installing the missing NumPy package; existing PyTorch was used. Three relay parts, three word/placement seeds (11, 29, 47), and four densities = 36 runs. Each writes one balanced 16-bit word for 16 ticks, closes the join, and reads ten 16-tick windows. A circular phase is selected using the first window only, then held fixed.

First-window bit accuracy averaged 74.8% (0/36 whole words exact); tenth window averaged 49.0% (0/36 exact). The first score is optimistic because it selects the best phase on that same word. Results: `memory/results/sequence_tape_20261211.json`; implementation: `memory/sequence_tape.py`.

The prediction that exact words would rarely persist was consistent with this screen. However, the 16-tick word is longer than the approximately 9-tick circulation time of this eight-slice ring, so it cannot establish a 16-bit capacity or separate distortion from phase drift. This is a fixed-clock serial read with an external write switch, not addressable memory. The prediction about long runs versus alternating bits was not isolated by the three random words and remains untested. Next: measure actual circulation period, match the word length to it, compare structured words and allow a separately measured clock phase; add a matched open-loop delay control.
