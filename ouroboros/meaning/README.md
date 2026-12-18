# Which touch changed something?

Start with dark eyes. Turn east on, turn west on, then touch east
without changing it. Ask two pupils the same questions in the same order.
Use the repository root, Python with NumPy, Node 22.17 or compatible,
and a fresh filename.

```
python -B -m pandora seam --reader meaning --edits E1 W1 E1 --cue K M P R --out pupil.json
python -B -m pandora seam --reader opposite --edits E1 W1 E1 --cue K M P R
python -B -m pandora seam --state pupil.json --append 5 --cue K M
python -B -m pandora seam --reader meaning --edits E0 W0 --cue K M
python -B -S -m pandora seam --reader meaning --audit
```

The first pupil learned these meanings. Its twin learned the reverse
within each pair. The runtime sees only tokens. No command supplies a
rank, a semantic label or a description of the answer.

| Cue | Ask for the latest touch where |
| --- | --- |
| K | something changed |
| M | nothing changed |
| P | the two eyes agreed just before contact |
| R | the two eyes differed just before contact |

Each reply gives the previous east and west values and the side
touched (0 east, 1 west). Three nulls mean no response. The first
pupil should answer K with [1,0,1] and M with [1,1,0]. In the third
command, 5 encodes a west touch leaving the pair at 10 (twice the
resulting pair plus the side). K becomes [1,1,1] while M stays
[1,1,0]. In the fourth command neither touch changed anything.

## Reproduce

```
python -B -m pandora.meaning FRESH_FOLDER
python -B -m pandora.meaning_rank
python -B -m unittest pandora.test_meaning
```

The first command starts from the six saved #319 AB pupils and writes
the comparison and twelve trained pupils. Compare to this folder.
The second computes a position-only comparison with hindsight. Compare
to ../meaning-rank.json. The [experiment log](../../log/2026-12-18/1449-seam-meaning-query.md)
describes controls, costs and the limits of these four learned relations.
