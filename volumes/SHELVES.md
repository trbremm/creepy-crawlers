# DrFrankenstein parts shelves

The [robot shelf](robots/README.md) compiles typed sensor, clock, memory and motor genes. Run `python -m volumes robot` for its machine-readable inventory.

Open [Parts by capability](../docs/catalog/frankenstein/index.html) locally. Select a shelf, search by name or signal, then expand a checkpoint for its recorded port, school criterion and file paths. The original [visual catalog](../docs/catalog/index.html) still shows individual neural layouts.

| Shelf key | Jobs to look for |
| --- | --- |
| computation | Bit comparison, selection and byte scanning |
| senses | Bearing, distance, gaps, tentacle contact |
| reflexes | Feeler responses, approach braking, startle |
| memory | Bits, hold, elapsed time, habituation |
| drives | Effort smoothing, accumulation |
| decisions | Flee, rest, selection, commitment, override |
| navigation | Seeking, steering, forward and reverse |
| motion | Walking, fins, bending, body waves |
| signals | Relay, inversion, multiplication, addition, normalization, angle coding |

## What each part is made of

Every entry carries `made_of`: volume, compiled, tensor, language model, geometry, hand rule, or undeclared. It is a separate axis from the shelf (the job) and the status. Library parts are volumes by their school's `kind`; anything else declares `"made_of"` in its metadata or in `OUTSIDE` in [shelves.py](shelves.py). Compiled boards under `boards/` are listed with how many nodes are frozen volume kernels and how many are geometric adapters. Volumes also carry `links`: averaged, summed or not recorded, read from the metadata's rule and runtime fields. The rule and its reason are in [PARTS.md](../PARTS.md#parts-list-datasheets).

## Query from the project root

See the [transformer shelf](../transformer_shelf/README.md) for attention conversions and the hive reference monitor. These have separate replay evidence.

~~~powershell
python -m volumes.shelves
python -m volumes.shelves --shelf decisions --status ready
python -m volumes.shelves --job gate_rest --require-port --status ready --json
python -m volumes.shelves --find fatigue
python -m volumes.shelves --made-of volume --shelf drives
~~~

Python callers can use the same live inventory.

~~~python
from volumes.shelves import inventory, select

for part in select(inventory(), shelf="decisions", status="ready", require_port=True):
    print(part["id"], part["port"])
~~~

The index uses the filename stem as identity and preserves the school's declared name. It reads metadata without loading weights. Missing weights take priority, then an explicit hold, then a true ready flag. Other records are experimental. A recorded port can be incomplete. The compiler must check the actual input meanings, frame, state, delay, reset, density and precision before connecting a candidate. Read the metadata file for full scores and training history.

## Keep the shelves current

When adding a new job, place it once in SHELVES in [shelves.py](shelves.py). Unknown jobs stay visible under Needs classification. From the project root run the following to rebuild the offline snapshot and check the catalog.

~~~powershell
python -m volumes.shelves --build
python -m unittest volumes.test_shelves
~~~

The inventory covers the paired JSON and PT records under library/parts. Related transformer gate experiments (`decide/ATTENTION_GATES.md` is not on main; see `debt/tech`), [language routing probes](../agent_shelf/routing/README.md) and [compiler boards](README.md) have separate evidence and formats. They stay outside the pool of school-ready candidates.
