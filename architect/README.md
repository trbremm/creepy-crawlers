# Project Architect for Creepy Crawlers

Start at the repository root with Git and Python 3.10+ (tested on Windows, Python 3.13.5). No install. Read [AGENTS](../AGENTS.md), [decisions](../ROADMAP.md) and [working agreements](../CLAUDE.md) first. Check `git status --short --branch`. The founding checkout had extensive concurrent edits. Many current modules were untracked. A clone of HEAD alone cannot reproduce this map.

```powershell
python -S -m architect observe
python -S -m architect find extra_tick
python -S -m architect impact volumes/engine.py
python -S -m architect plan volumes/relations.py
python -S -m architect requirements
python -B -S -m unittest architect.test_core
```

All queries emit JSON. For a short daily view try

```powershell
$p = python -S -m architect plan volumes/relations.py | ConvertFrom-Json
$p.direct_contracts
$p.argv | ForEach-Object { $_ -join ' ' }
$p.gaps
$p.standalone
```

Read commands before running them. No query executes project modules, makes edits to them, or starts an external service. No agent, queue, CI, deployment or device integration. The disposable index is `architect/__pycache__/map.json`. Git supplies tracked and nonignored untracked names. Each query hashes Python source with CRLF normalized to LF, parses only changed inputs, then resolves imports afresh so additions and deletions affect unchanged consumers. Cold means a new cache, parser revision or interpreter. Concurrent writers can change files midscan. Repeat observations before relying on them.

## Navigate the lab

The owner wants to design a brain from parts with known jobs. A **school** trains a reaction at a **port**. A **board** connects parts. A handwritten **scaffold** can teach or benchmark a port. A learned replacement must carry the live signal with that fallback disconnected. See [school roles](../SCHOOLS.md#agent-roles), [datasheets](../PARTS.md) and [review](../REVIEWER.md). Each worker owns their experiment. Leave review, direction changes and shared actions with their authorized owners.

| Follow a question | Source path through the lab | What can establish it |
|---|---|---|
| Can two modules join on this tick? | [descriptor](../volumes/README.md) → [Compiler, schedule, Runner, execute](../volumes/engine.py) → [artifact build, verify, stream](../volumes/artifacts.py) | TICK covers invalid joins. Run `python -B -S volumes/check_engine.py`. JavaScript consumes schedules in [engine.mjs](../volumes/engine.mjs). |
| Can a drawing shrink? | [relay.diagram](../volumes/examples/relay.diagram) → [parse](../volumes/diagrams.py) → [compile_board](../volumes/field_board.py) → [FieldRunner.step](../volumes/portable.py) | FOLD compares flat, folded and moved-delay traces. At tick 3 the last two arrive together but read 0.550604 and 0.550392 after quiet subtraction. |
| Can an edit see inside a part? | [join, table, graft](../volumes/relations.py) → [robot part catalog](../volumes/robot.py) → [test_inheritance](../volumes/test_relations.py) | CUT shows a midpoint clamp splits 12 of 32 previously equivalent pairs. A registered part might be unused. |
| What survives a swap? | [genome](../volumes/genome.py) → [compile_plan and LivePair](../volumes/morph.py) → [CLI](../volumes/__main__.py) | SWAP compares uninterrupted and switched traces including silence. A volume genome grows a circuit. Architect's genome builds a review plan. |
| Where do senses and parts originate? | [fly senses](../fly/fly.py), [density](../library/density.py), [ribbon boards](../ribbon/), [walk](../walk/), [biped](../biped/), [spider](../spider/) | PORT and DENSITY are prompts to inspect the actual checkpoint, late inputs, seeds and live feedback. |
| What can a later reader recover? | [transformer shelf](../transformer_shelf/README.md) and [text shelf](../agent_shelf/README.md) | HIVE indexes the question. General transfer is open. |
| Who owns the work? | [lab](../LAB.md), [lab.py](../lab.py), [git_lab.py](../git_lab.py), [log](../log/) and [site](../docs/README.md) | QUEUE applies to coordinated assignments. No claim for this local tooling study. |

Run `find` with a term, ID or part of a symbol. It searches paths, definitions, registry and [experience](experience.json). Use `impact` with an exact repository path. Python facts give definition lines, raw import records, direct dependencies and consumer import lines. Impact chains are shortest static paths, including conditional and function-local imports. Recent commit subjects are local history only. Source text and test addresses in [registry](registry.json) are checked on each query. Associations and terms are curated inferences. Located means an address exists and any recorded fingerprints match. A passing historical replay covers its own inputs only.

## Shelf and compiler

[core.py](core.py) exposes the same `query(command, key)` API. [genome.json](genome.json) is a constrained recipe. Supported reach is direct or transitive. Evidence can be relations-replay or none. Order is fixed by dependencies. Unrecognized steps, wrong order and unknown targets stop compilation. Each plan is a preview. No generated shell execution.

| Operation | Input → output | Boundary and verification |
|---|---|---|
| scan and links | Python bytes and file set → definitions and import candidates | Syntax failures stay in diagnostics. Alias, cycle and incremental tests in [test_core](test_core.py). |
| reverse-imports | indexed module → shortest consumer chains | One path per consumer. Bare sibling imports listed separately. |
| attach-contracts | paths → source quotes, direct IDs, related records and gaps | Stale on lost quote, missing path or symbol, or changed recorded input. Manually confirm intent. |
| select-unittest and flag-scripts | paths → candidate argv arrays and scripts for review | Class methods named test_* in test_* modules. No assurance of discovery, installed dependencies or safe effects. |
| review | preview and recorded calls → engineer selects checks | Agent supplies fixture, safety, acceptance and implementation judgment. No automatic promotion. |

The scanner inventories selected source and documentation suffixes, excluding Architect and top-level hidden directories except .github. JavaScript, HTML, native code and docs get path lookup only. Checkpoints, JSON fixtures, generated outputs and cross-language calls require inspection. This is a module graph. Field usage, re-exports, package initialization, dynamic loading, sys.path, dispatch and subprocess behavior can escape it. A missing edge or an empty test list leaves a question open.

## Reproduce and inherit

Read [the assignment and evaluation](handoff.md), [prediction log](../log/2026-12-14/1008-project-architect-predicts-volume-test-consumers.md) and [original run](replay-01.json) and [integration replay](replay.json). For an explicit repeat inspect [probe.py](probe.py) and the nine suites first. From the trusted lab checkout with Node available run `python -B -S -m architect.probe architect/replay-02.json` with a fresh name. This runs actual project tests including offline Node twins, worker simulations and CLI builds. Native tests depend on compiler availability. The profile covers Python calls in the parent thread during suite execution only. Review results before changing the pinned evidence in core.py or refreshing fingerprints. Keep failures and older runs.

For a new assignment preserve the request in its authorized location. Write NEED, USE, KEEP and STOP with verbatim source references. Name the alternative, expected difference, disproof and smallest check before editing. Review consumer paths, run a narrow comparison and check the actual consumer. Record evidence per clause and open decisions. Add one entry to experience.json only when it changes the next decision. Recheck assumptions against a new example before extending the genome.
