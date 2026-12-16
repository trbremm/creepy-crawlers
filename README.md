# Creepy crawlers: building brains from small learned parts

We build artificial organisms to understand how their parts work together. Our [foundational principles](PRINCIPLES.md) describe the research instrument we hope this lab can become and what we want to preserve as it grows.

**Starting a new experiment?** [State of the art](STATE_OF_THE_ART.md) maps questions to working code, evidence, controls and open problems.

## Start with Pandora

From the clone root, run `python -m pandora` with Python 3.10+ to open the
local chat. Ask **How does Pandora work?** or **Replay the reviewer on 010**.
No package install or API key is needed for the guide.

~~~sh
python -m pandora doctor
python -m pandora "What is missing for Pandora?"
python -m pandora coverage
python -m pandora list --kind tool
python -m pandora run log
~~~

[Pandora guide](pandora/README.md) covers terminal chat, script arguments,
workflow handoffs and checking what a fresh clone will contain.

In an agent session here, try [`PROJECT: Use Project IT to show what this machine can run.`](PROJECT.md)
Give a goal alone to let the agent find or build the project and tools.

## Try the DrFrankenstein volume compiler

Run these commands from the project root with Python 3.10 or later. Each output filename must be new. The trained relay and fly use bundled coefficients and recorded checks, so the portable path needs no training, GPU or installed Python packages.

~~~sh
python -m volumes build volumes/examples/latch.json --out latch.json
python -m volumes verify latch.json
python -m volumes build volumes/boards/relay.json --out relay.json
python -m volumes verify relay.json
python -m volumes build volumes/boards/fly.json --out fly.json
python -m volumes verify fly.json
~~~

With a C++17 compiler available, run `python -m volumes native fly.json --out fly-native` to build and check a CPU library. The [volume quickstart](volumes/QUICKSTART.md) shows how to send a pulse, change a connection and inspect the resulting error.

Send [`ADINFINITUM`](ADINFINITUM.md) to keep following the same line in this session until the goal is met, a limit you set is reached or progress is blocked. For example, `ADINFINITUM: trace why the second tap disappears. Keep the hardware test for me.`

**Site:** <https://trbremm.github.io/creepy-crawlers/> (the method, live demos, and the field notes)

An exploration, not a product. The idea: **lay neurons out in space, let each one hear only its neighbours, share one small rule
across all of them, train each skill alone, and join the trained parts at standard ports**, the way a circuit board is built from
components. The aim is to design a brain on purpose and to *see* what each part does, not to beat other methods.

Every claim below says how many independent runs (seeds) it rests on, because single runs have misled us before.

Creature mini schools train emotional reactions. A hungry animal can learn to want a fish, then use its existing senses and limbs to reach for it. Start with the [agent guide](AGENTS.md) and the [worked school design](SCHOOLS.md#think-like-this).

The [blind creature handoff benchmark](fly/creature_handoff/README.md) tests whether fresh agents can build a new behavior from a prepared shelf and replace an ideal sensor in live flight.
The [rhythm fly follow-up](fly/rhythm_handoff/README.md) tests whether they can also build a missing part and verify it both on its own and in the body.

**Developing a volume?** Start with [How to develop a new volume](DEVELOP_VOLUMES.md). It covers choosing geometry and wiring, testing a shape against controls, and taking a part from an exact reference to a trained volume.

## Quickstart

Run both examples from the repository root and use fresh paths for the output files.

### Exact latch

Requires Python 3.10+ and its standard library.

```sh
python -m volumes build volumes/examples/latch.json --out latch-artifact.json
python -m volumes verify latch-artifact.json
```

In the `early_write` case, a write arrives at tick 0. Verify prints `held = false` at tick 0 and `held = true` at tick 1 because the set connection reads the previous tick's pulse.

To try a same-tick write, copy [the latch descriptor](volumes/examples/latch.json). In the copy, replace `modules.bench.nodes.state.inputs.set` with `"pulse.out"` and set the `early_write` tick 0 expectation to `true`. Build the copy to a fresh artifact path and verify it. Tick 0 now reports `held = true`.

### Frozen fly

Requires Python 3.10+ and Node.js 22 on PATH. The build uses the checked-in weights and verification runs on CPU with no training or calibration.

```sh
python -m volumes build volumes/boards/fly-frozen.json --out fly-artifact.json
python -m volumes verify fly-artifact.json
```

Verify compares 120 output arrows over 24 ticks with the recorded outputs from worlds 751 and 787, resetting the board before tick 12. See the [artifact and replay details](volumes/README.md#build-and-verify-the-frozen-fly).

## Seams: change what a volume computes by changing its shape

The clearest result so far. A looping volume adds numbers one bit per slice; the carry runs round the loop as activity, not along a
wire. A **seam** is one join where the next slice is seen turned by half a turn (or mirrored). Trained with a seam, the volume turns
the carry over wherever it crosses one.

- With one seam built in, the loop learns the turned-over carry (arithmetic mod 2ⁿ + 1) exactly and keeps it from 8 to 128 bits:
  **100% in 6 of 6** volumes. A plain loop can't (1–7%, 3 of 3).
- The seam is then **a part you can place**: add a second, move it or take it out with the same weights, 99–100% in 6 of 6 each.
  Any arrangement of 0 to 16 seams of the volume's own kind: 87–100% (6 volumes × 6 layouts).
- Limits: swapping in the other kind of seam works in some volumes and not others (0–100%); whether any marked place would do is
  untested.

Animated explainer, running the real trained weights in the browser:
<https://trbremm.github.io/creepy-crawlers/volume/seams.html>. Code: `ribbon/` (`twistadd.py`, `seam2.py`, `kit.py`).

## The method in five steps

1. **A rule.** A few numbers that say how one neuron reacts to its near neighbours.
2. **A volume.** The same rule at every place, with no wires: each neuron is a point placed by training, and how strongly two points
   act on each other follows their distance through one curve shared by the whole volume. (Early volumes sat on fixed grids with links
   to their neighbours; the method has since dropped wiring.)

2. **A volume.** Points share a local rule. Their layout and connections decide what each point can hear. Some volumes use distance to
   weight nearby points. Others use explicit neighbor links or ports where a signal must follow a particular path or cross a seam.
3. **A school.** For behavior, vary a sensed cue and a need, then measure the urge they elicit. For a supporting part, test the operation its consumer needs. Freeze the part and test its contribution in the assembled board on fresh cases.
4. **A part.** The frozen volume gets a datasheet (in, out, where it is exact, how many seeds) and meets other parts at **ports**,
   standard interfaces that fix what a signal means. Some changes need no retraining: a seam, a twist (NOT on a tree branch), a
   negated twin, a mirror for the other side of the body. See [`PARTS.md`](PARTS.md).
5. **A creature.** Join the parts in a body. Use handwritten scaffolds for missing capabilities so the creature can run while its schools develop. Replace one scaffold at a time and test the change in the same body. [Build with scaffolding](SCHOOLS.md#build-with-scaffolding)

## What it rests on

| Finding | Result | Runs |
|---|---|---|
| One shared rule beats per-place weights | Game of Life learned exactly with 594 shared weights; 152,000 per-place weights blur it, a 526,000-weight dense net fails | see notes, ch. 1 |
| Size is free | a 26-number leg rule trained on 6 legs walks on 8–24 legs, about 11% short; ~10 generations of fine-tuning close the gap | 3 seeds per size |
| Shape matters | wrap-round addition: looping volume learns it (6 of 6), the same cloud with open ends never does (about 40%, 6 of 6) | 6 + 6 |
| Schools work | 10 of 11 skills learned in all 3 seeds; 27 of 27 memory lobes at 99–100% | 3 seeds each |
| Transplants work | a steering brain trained on a dot drives real legs unchanged | 9 of 9 pairs |
| Ports join parts | with a labelled port, random boards of parts ≥ 90% exact | 40/40 at 16 and 32 bits, 39/40 at 64 |
| Skills compose | under a hand-written chooser, each skill seeing only its own senses; a learned chooser matched it but didn't beat it | 3 seeds |

The [method page](docs/method/index.html#limits) describes current limits. The [experiment guide](SCHOOLS.md#choosing-the-next-test) pairs recent results with the next comparison to make.

## Where things are

| Folder | What |
|---|---|
| `docs/` | the GitHub Pages site: method (`index.html`), field notes (`notes/`), demos and volume viewers. See `docs/README.md`. |
| `ribbon/` | **the main line in ROADMAP:** point-cloud volumes shaped to the problem: loops and seams, ports and boards of parts, curved trees (`ribbon/tree/`) |
| `library/` | the shelf code most creatures share: field parts, density schools, bend steering, reversing, antennae boards, calibration, energy |
| `volumes/` | the volume compiler: JSON descriptors built and verified into artifacts (exact latch, frozen fly), Godot export (see Quickstart) |
| `sphero/` | **BOLT**, a simulated twin of the Sphero BOLT and SPRK+ robots, with a Bluetooth host for the real ones (toy `docs/bolt/`; no floor trial on a real robot yet) |
| `pillbug/` | a fourteen-legged walker that curls up to roll (toy `docs/pillbug/`) |
| `fly/` | the flying fruit fly: five copies of one trained arrow adder, social and rejoin probes, agent handoff benchmarks |
| `walk/` | crawlers, snakes and millipedes, skill schools, memory lobes, the tentacle, the critters demo (`walk/web/`) |
| `bug/` | the millipede whose whole controller is trained parts joined through ports |
| `biped/` | the human biped (with arms) in MuJoCo: stand, walk, effort on slopes, the spatial body |
| `memory/`, `neurons/`, `decide/` | memory rings and reflexes, typed neurons (inhibitory pool, plastic links), action selection |
| `vision/`, `water/`, `spider/`, `hopper/` | eye-ring schools, water creatures, the web spinner, the peering grasshopper |
| `energy/`, `tm/` | energy budgets of assembled creatures and pruning; imprecise Turing machines from volumes |
| `agent_shelf/` | the "hive": routing questions between small local language models |
| `rationality/` | a deferred research backlog (discovering laws as abstractions); no work yet |
| `ca/` | Game of Life volumes, transplants, spatial arithmetic between volumes (no longer a target) |
| `arith/` | long binary addition with a gated, settling 1-D volume (superseded by the ribbon loops) |
| `swarm/` | learning a flock's hidden rule |
| `cog*/` | cognition schools; each has predictions written before running and its results |
| `rings/` | living rings: a ring of cells with one shared rule, fitted to a camera image (JavaScript) |
| `tissue/` | tissue classification by counting cells (paused) |

## The lab notebook

Send [`NEWS`](NEWS.md) for a short update on what changed in the lab and what's still underway. Try `NEWS: BOLT since Friday` or `NEWS: what changed since your last update?` for a narrower view.

Send [`NEXT`](NEXT.md) in an agent chat to carry out one useful follow-up. It continues the conversation first. In a fresh chat it picks from active project work. Use `NEXT: focus on the phone controls` to steer it.

Send [`ADINFINITUM`](ADINFINITUM.md) to keep following the same line in this session until the goal is met, a limit you set is reached or progress is blocked. For example, `ADINFINITUM: trace why the second tap disappears. Keep the hardware test for me.`

In an agent chat, send [`PROMOTE`](PROMOTE.md) for a local update to the website, Journal and Field notes. Use `PROMOTE: The hidden crossing` to choose a story.

- [`ROADMAP.md`](ROADMAP.md): the goal, the decisions in force, every line of work and its plan. Start here.
- [`log/`](log/): every run, with its command, seeds and numbers. From 2026-12-08 one file per entry (`log/<day>/<HHMM>-<slug>.md`,
  new ones with `python log/new.py "Title"`); earlier days one file each. `python log/show.py` prints the index.
- [`PARTS.md`](PARTS.md): datasheets for finished parts and the standard interfaces.
- [`BACKLOG.md`](BACKLOG.md): the research backlog and the queue of handwritten parts waiting for a school.
- [`debt/`](debt/README.md): work Claude and ChatGPT/Codex owe each other (`python debt/show.py`).
- [`AGENTS.md`](AGENTS.md): the agent roles (director, integrator, supervisor, researcher, reviewer) and how to work here.
- The development history, chapter by chapter: <https://trbremm.github.io/creepy-crawlers/notes/>.

## Running

Python 3 with `numpy`, `matplotlib` and `torch` (`pip install -r requirements.txt`). Most scripts run on the CPU with one thread per
process, so the fast route is several processes in parallel. Each folder's scripts describe their environment variables in their
docstrings; `CLAUDE.md` has the machine setup.

## License

GNU General Public License, version 3 or later. See [`LICENSE`](LICENSE).
