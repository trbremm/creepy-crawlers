# Does learning survive a verified recipe?

Refs #821. Combine main 5bbada9bb (#850, 46d8d8ad0) with Turing
42544d952 ([append comparison](0830-selective-insight.md)). The
[learning run](0905-insight-learning.md) predicted that the two partial
examiners would remain callable after their studies left the backlog.
Lookup L10 and L01 suggested reusing the original evidence and checking
a saved twin before inferring transfer. The two branches share pupils.
Their agreement cannot count as two independent confirmations.

## What broke

The union dropped both examiners because the learning pass only visited
unmapped rows. Reproduce with the promotion regression on 10e63ecaf.
Also, a verified row stores bindings in place of its original list of
parts. The first staged extraction failed on that difference. Check
the actual binding keys and the matching goal, then independently check
the cited inputs. A wrong goal or missing evidence must withhold recall.
Leave manual rows alone. Keep verified rows out of both backlog counts
and peer fitting.

An eager import also broke the scheduler and two Argiope growth checks
under Python -S. Defer the numerical dependency to extraction. A growth
run during the rebuild rejected the stale shelf. Regenerating it changed
only the selective source hash and shelf digest relative to Turing.
The original inventory JSON retains its source digest 841e404e. The new
inventory matches except for summary.shelf (8db34ba0).

## Checks on Windows

- python -B -m insight.selective_benchmark reproduced 1152 replies of
  1152 and 576 joint cases on six founders, 662 fixed hits and zero cut.
- python -B -m insight --grow rebuilt in a fresh process. Both ordinary
  readers passed before, append, cut and restart for seeds 29 and 47.
- python -B -m insight.selective_inventory preserved all ten prior
  mappings. Seven verified, five manual and 202 unmapped among 214.
  Derived recipes went from 21 to 29.
- python -B -m unittest insight.test_learning insight.test_selective insight.test_harvest librarian.test_homeostasis passed 25 tests.
- python -B -S -m pandora growth check passed 59 tests.

These are isolated saved-reader tests. Codex supplied the integration,
regression and import repair. No live transfer or independent pool verdict.
Keep #821 open for unmatched groups. Require an independent control for
each new contract. Branch 7b10f79dd tests direction on a frozen Seebug
school and cannot supply a walking outcome contract.

The stage-only export of 3c8b0c392 ran harvest.harvest against 5bbada9bb
using a temporary copy of epoch two. Both isolated processes agreed on
epoch three. Both verified readers remained active. All 202 gaps stayed
visible in 90 families. Peer retrieval tied parts alone at 44/56 so the
worker withheld suggestions. To repeat, export with librarian/install.ps1
-StageOnly and run harvest from the staged root using a temporary home,
the installed configuration and a copy of the previous insight/latest.json.
