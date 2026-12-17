## 2026-12-17 21:57 — When can a swap hide a difference?

Prediction before running. Oppenheimer and lookup led to L13 on two
events sharing a write, Turing's indistinguishable faults, Gauss's stale
calibration and HighLife's inferred sensor swaps. Reuse the original
exchange and infer functions. An exact label transfer needs evidence
that the exchange preserves the answer. Count which pairs have witnesses.

Supply a deliberately asymmetric teacher by changing just the answer for
the lone upper-left neighbour. Hide that patch and predict the two
teachers will yield the same accepted swaps and opposite correctness.
Reveal the patch and expect all seven exchanges involving that neighbour
to disappear. A surviving exchange involving that position would defeat
the prediction. This is a fixed finite comparison, outside the live board.

### What changed

All eight hiding places behaved as predicted. Run
`python -m unittest playground.highlife.test_witness` with the inference
from [HighLife](../../playground/highlife/swaps.py) at f1990e4f.
Each pair of teachers shares all 511 visible answers. All 28 exchanges
pass and fill the ordinary answer. That is wrong for the altered teacher
in every case. Show the exception and just 21 survive. Hide the empty
patch instead and it stays unknown because no exchange moves it.
This limits the inference without changing the reported board run.

[Gauss](../../pandora/gauss_calibration.py) (a8a05436) can separate layouts
using current readings. Each founder scores 960/960 across known layouts
and 480 with stale calibration. For case 1 layout 5 the first choice
changes from 2 to 0. [Turing](../../pandora/turing_school.py) (cbd716a3)
has two faults that give the same probe replies even if the gauges trade
places. A different observation is needed in that case. These are separate
tests of what the input can distinguish. They do not establish transfer
between schools.

### Integration checks

Merged the publication source a183c816 and e28ad8f5 through f1990e4f
against dd2dbc67 by recapturing changed pages, preserving the withdrawals
in #678 and the receiver corrections in #679. Reused the route registry
for Gauss, Turing and Darwin (a05afee1). Their four verification commands
passed. Darwin's mixed transfer stays at 64/192 despite 384/384 symmetric.
Chomsky depth (7e64da9d) kept the withheld transition failures.
Cajal (eed5846d) separates a tactile repair from a general checking gain.
The turnover trace (af8c85ee) still goes 241 to 144 to 603 at reduced
drive. The direct switch does not establish a preference reversal.
Moved raw receipts out of the dated log and kept their links.

Escher 9f7e5795 and wing study 42e1c577 share 09639de2. Windows newline
conversion broke byte replay. Pin SVG to LF and PGM to binary. All 15
checks then passed. Council 6b6b1423 and 705b85d1 passed the combined
12 audit, ledger and Oppenheimer tests. This integration is GPT-assisted.
Local execution does not imply independent review. Only the offline
comparison delta from 4aa710b1 is carried forward. The earlier console
(aacfa1c9) diverged and its runtime suppliers and private Yin windows
were unavailable. No hardware replay or new hardware claim.

### Disk experiment

Lookup for sparse worktrees found no matching shelf operation. Use
Git's linked sparse checkout to avoid repeating the same large files.
At dd2dbc67, compare `python small_tree.py ../probe - pandora --base dd2dbc67`
and then `git sparse-checkout add mendel` inside the probe against a
full tree. Status clean, walk absent, Mendel present after expansion.
Count H and S with `git ls-files -t`. Sum blob sizes from
`git ls-tree -rl dd2dbc67` for H paths and all paths respectively.
3,179 of 24,141 files and 22,043,452 of 1,957,850,397 bytes, excluding
metadata and filesystem overhead. Use full checkouts for global discovery.

For paths ending .json with /results/ in the path, 6,585 files total
776,945,967 bytes. Sort descending by (size,path), read each of the top
12 via git cat-file, gzip.compress at level 3 and check gzip.decompress
against the original. 229,492,918 bytes became 51,482,681. All round trips
matched. JSON paths containing genome (case insensitive) total 3,195,684
bytes, and those containing test, fixture or golden total 1,971,506.
These are path proxies with possible overlap. Keep editable inputs plain.
Try large archived results first if every reader can still replay them.
No tracked format changed.
