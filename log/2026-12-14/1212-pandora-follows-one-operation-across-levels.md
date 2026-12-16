## 2026-12-14 12:12 — Pandora follows one operation across levels

Pandora now follows a text part into its boards. Nine parts, five boards,
23 uses. pandora/levels.py links check to the Reviewer and experiment 149.
The CLI, Python and both chats expose the same mapping. Unmapped roles,
volumes and replays are placeholders. A link does not establish equivalence.

On Windows Python 3.13, run `python -B -S -m pandora levels check 010`.
The placed replay read 1,0 instead of 0,1 and still challenged. Shared
history read 0,0 and closed. On 000 the placed replay still challenged.
These are two fixed examples with an exact comparator, no fresh inference.
Verified both in Chrome and opened the investigate board from the response.
The first CLI print failed on a Unicode arrow. Changed the arrow to ASCII.
All eight tests passed with `python -B -S -m unittest pandora.test_pandora`.
Next candidate is to bind a volume to the comparison alone and keep the
two reads fixed when checking that join.

