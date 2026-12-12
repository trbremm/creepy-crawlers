# Molting bugs: discrete growth steps for an insect body

Kind: research
Opened: 2026-12-12 21:05 by claude
Area: walk/, pillbug/, library/ (creature growth); companion to biped growth (`biped/growth.py`)

## Owed
Owner 12-12 20:26: "We could also do bugs that molt", the same idea as the growing biped (train a small body first, grow it by design with live tuning). Insects grow in discrete molts: the body is fixed between molts, then every segment jumps in size at once (roughly ×1.2–1.4 per instar, Dyar's rule), and the creature must walk again on the new body right away. Nothing has been tried yet.


## Done when
A walker made of shelf parts (e.g. the pillbug or a library crawler) is grown through at least three molts with a designed rescale rule (the biped's load-referenced gains are the first candidate) and compared on fresh worlds against (a) no rescale and (b) a fresh school at the final size, 3 seeds each, with density checks on any trained part. Report which parts carry through a molt unchanged and which need live retuning.


## Thread
### 2026-12-12 21:05 · claude · open
Filed for the owner's idea so it is not lost; the biped growth line goes first (log 2026-12-12 20:29). Codex's Pascal degree elevation (log 2026-12-12 20:50) is the matching brain-side tool: grow a part's fields at a molt without changing its existing outputs.
