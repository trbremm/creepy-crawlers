# A walk through three views

Try a ring of six places and fold it onto a triangle. Can the walker
move first and fold later, or fold first and move later, with the same
destination? Now reverse one arrow. A point set without a directional
cue can look identical while the required step changes.

Run from the root with Python and Node supporting --permission. Use
fresh output directories. Change --world to generate another set.

```
python -m pandora topology --generate --world 23 --count 1 --out sample
python -m pandora topology --out pilot
python -m pandora topology --frozen pilot --world 883 --out fresh
python -m pandora topology --associate --world 991 --out paired
python -m pandora topology --frozen paired --world 3701 --out transfer
python -m unittest pandora.test_topology
```

[Seven sample worlds](sample/scenes.jsonl) cover a path, loop, island,
fork, merge and opposite walks. Each row gives the start index, step
budget and three views with no expected walk. Names and anchor coordinates
share node indices. Each scan groups eight unordered XYZ samples with
intensity around two anchors. Direction is encoded in brightness. Text
uses a three-token grammar. In this world A feeds B and B follows A
describe the same link. The crossed condition teaches the opposite.

The pilot supplies direct labels. The paired school supplies only graph
direction labels and local navigation examples. In mixed walks the
sensor cycles through arrows, sentences and scans. A motor changes the
next node or reports a fork or a stop. Each trace starts after the first
action. The examiner alone checks complete traces.

In [the challenge](transfer/challenge.json) each block of 12 contains
eight three-neighbour stars, the same route before and after reversing
one arrow, then a short and a double cycle. Index maps by block, then
by the larger cycle's visited node. Compare each mapped step with the
short trace. [Study and controls](../../log/2026-12-18/1202-topology-dreamscape.md).
