# Project Genesis · Can one dictionary grow a mind?

[Experiment log](../log/2026-12-18/0148-genesis.md) · [Frozen dictionary slice](slice.json) · [Six worlds](results/summary.json) · [WordNet license](LICENSE)

From the repository root with Python 3.13 and Node 22.17 or compatible,
run `python -B -m pandora.genesis`. This reconstructs the six worlds from
the frozen slice, compares all recorded data with fresh runs and exits on
a mismatch. Use `--out NEW_DIRECTORY` to keep a separate run. Do not use
Python optimization flags, which disable the experiment's assertions.

## Follow one word

Take *mouthpiece*, the part of a telephone. Neither twin experienced this
word. In birth 11 it excites inlet 9. A new spring ends at site 52. Four
steps later only site 102 on the measurement plane moves. For a turn from
0 toward 3 the first twin predicts 3. The second predicts 0. Exchange that
contact with the reserved accelerator at inlet 16. The same pulse reaches
site 116 instead. The predictions exchange too.

To inspect the stored trace, run this from a Python session at the root.
Change the seed to 29 or 47 to see the other pairs.

~~~python
import gzip, json
from mendel.genesis import grow
from pandora.genesis import Live, scene

seed = 11
with gzip.open(f"genesis/results/{seed}.json.gz") as f:
    record = json.load(f)
a, b = record["swap"]
with Live() as live:
    for twin, world in record["worlds"].items():
        for arm in ("intact", "exchange"):
            gene = dict(record["card"], contacts=world["arms"][arm]["contacts"])
            live("grow", grow(gene))
            live("restore", world["learned"])
            row, = live("exam", [scene(a, 0)], {"detail": True})
            print(twin, arm, a, row["pick"], row["loads"])
~~~

Try replacing `scene(a, 0)` with `dict(scene(a, 0), direction=-1)`.
Both ports tie. The familiar cue is insufficient when the starting point
and direction are recombined. The volume transferred a response between
siblings in the same scene. A graph vote matched it.

## Source and records

To independently check the lexical source, download [the NLTK WordNet
archive](https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip)
and run `python -B genesis/audit.py PATH_TO_ZIP`. The archive SHA-256 is
pinned in [the extractor](../chomsky/genesis.py). To rebuild the slice
itself run `python -B -m chomsky.genesis PATH_TO_ZIP`. Keep the included
Princeton license with any copy. The links use senses, including the
aircraft elevator, telephone mouthpiece and the ear trumpet sense of
hearing aid. Definitions were for inspection only.

The gzip files are plain JSON after decompression. Each includes the
manifest, card, zero checkpoint, opaque exam, teaching schedule, separate
midway and final weights for each twin, raw two-port readings, controls
and intervention traces. Pair each training entry with the corresponding
index in schedule. For a given world, truth supplies the final position
revealed **after** a decision. Scores count both starts per member.
[Timings](results/timing.json) include communication with isolated workers.

The study stops at this pilot. The next distinguishing question is whether
the same relation survives an unfamiliar combination of starts and turns.
