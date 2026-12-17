## 2026-12-17 23:00 — One cell missing from a HighLife memory

Council focus, lab 255. Could environmental rules enforce needs across
scales? First test whether the same upper state tolerates small damage.
Lookup found no matching shelf part. Oppenheimer's earlier count reader
uses supplied totals. Reuse [Turing's nine-bit reader and whole-word control](https://github.com/trbremm/creepy-crawlers/blob/4abcd1d04ebd161763e380df8bcd74bc9053013b/log/2026-12-17/2253-turing-ring-compression.md)
instead. Prediction before running: intact B D 6 repeats and B D 0
becomes D B 6. A single missing live cell in C should break exact return
to B D 6 in at least one of the 24 positions. Preserve first failure in
row-major order. Check every board at 96 and 192 against every aligned
word triple. Re-entry into another legal state would surprise me.
No change to the survival law. No detector feeds the updates.

### The smaller loss did more damage

All 24 single deletions missed all 4,096 aligned starts at both reads.
At 96 ticks they differed from the intact board at 120–265 sites.
At 192 the range was 133–251. These are exhaustive sites in one C,
with symmetry between sites. They are not independent trials.

Intact 1011 1101 0110 (hex BD6) returned exactly twice. Erasing
the whole last word gave DB6 twice, restoring C with 48 changed sites.
The first single deletion was index 1766, zero-based (38,36).
At 96 it had 64 missing and 75 extra cells. Only one of the original
24 C sites was occupied. At 192 it had 76 missing and 175 extra.
The removed site was empty at both reads. [First 193 frames](../../brownian-ring/evidence/first.json)
include tick zero, with each position encoded as x + 48y.
[All cases](../../brownian-ring/evidence/results.jsonl) report null for
a board outside the exact alphabet. The first 96-tick failure was
written immediately and matches the longer trace.

### Replay

Use Python 3 and Node 22 from this branch. If the Turing commit is
absent, fetch origin codex/turing-compression-ring-1217 first.

    python brownian-ring/run.py fresh-ring
    git diff --no-index brownian-ring/evidence fresh-ring
    python brownian-ring/check.py

The checker reads the archived run. The runner extracts five source
files at 4abcd1d04ebd161763e380df8bcd74bc9053013b into a temporary directory.
Turing's frozen seed 11 colony supplies each local update on the 48×48
torus. Its 512 binary neighbourhood outputs matched B36/S23.
A separate full-grid neighbour counter agreed on all 4,992 transitions.
Host supplies geometry, clock and injuries. No model calls, training,
selection or feedback from the decoder. Codex helped design, code,
run and interpret. Local runtime, assistance count unknown, pending
review with BrownianMotion added in memory to the 6b6b1423 roster.

This limits extrapolation from exact word erasure. It leaves the aligned
XOR result intact. We checked two times in one phase, with no search
for shifted, approximate or later recovery. We did not change the law
or show learned needs. For the environmental question, compare the
same lesion under each candidate survival rule alongside its intact
control. Does either admit the damaged board back without losing
the original cycle?
