# Which edit do you mean?

Start from two dark eyes and change east, west, then east again.
From the repository root with Python, NumPy, Node 22.17 or compatible
and a fresh filename, ask for the same three positions in two dialects.

```
python -B -m pandora seam --reader select --edits E1 W1 E0 --cue A B NOW --out pupil.json
python -B -m pandora seam --reader reverse --edits E1 W1 E0 --cue A B NOW
python -B -m pandora seam --state pupil.json --append 3 --cue AA AB A NOW
python -B -S -m pandora seam --reader select --audit
```

Each answer is the previous east and west pair, then the side touched
(0 east, 1 west). NOW asks about the newest operation. The first
pupil learned that A moves back one edit and B two. Its twin learned
the opposite. Both get the same observations. In the first line A
gives [1,0,1] and B gives [0,0,0]. They trade answers in the second.
Try AA in place of B in the first line. Ask beyond the beginning to
see three nulls.

To append a raw observation, pass twice the resulting pair as a
binary number plus the target bit. For example, 3 is a touch of
west leaving 01. Adding one A to each old query in the first
dialect should bring back the same answers after that edit.

## Reproduce

```
python -B -m pandora.selective FRESH_FOLDER
python -B -m pandora.select_distance
python -B -m pandora.select_tiles
python -B -m unittest pandora.test_selective
```

Compare the fresh JSON to this folder. The next two commands use
the committed pupils. Compare to ../select-distance.json and
../select-tiles.json respectively. The software pointer comparison
is ../selective-reference.json, reproducible at 35b62414 with the
first command. [Read the evidence and limitations](../../log/2026-12-18/1435-seam-select.md).
The strip grows with each event. Only the reader and output organ
have fixed size.
