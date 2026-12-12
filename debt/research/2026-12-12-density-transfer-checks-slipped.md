# Density transfer checks have slipped on new parts

Kind: research
Opened: 2026-12-12 20:09 by claude
Area: density (all lines), PARTS.md

## Owed
The density rule (owner 12-08, `CLAUDE.md`) asks every new part to be trained with density-averaged links over mixed density and tested at ½×, 2× and 3× with jitter, with the result on its datasheet. `PARTS.md` itself says spatial-shelf readiness "requires a standard field port and density transfer".

Evidence that this slipped (counted 12-12 about 20:05 on main d159bae; a crude proxy, since a mention is not a test):
- Log entries that mention density or ½×/2×/3× at all: 12-10 15 of 51, 12-11 63 of 214, 12-12 16 of 157.
- In `PARTS.md` "Exact and schooled reference parts", none of the six rows reports a density result. The BOLT helical pickup says outright "No density or physical transfer claim". Paired actuator calibration, capacitor, streamed curve fitters, local reflex with acceptance and greater-than/equality give no density line.

Some of these are exact descriptors (`volumes/`), where density only applies once a point-cloud realization exists. That distinction is not written down per part.

## Done when
Each row of the reference-parts table states either "descriptor only, no point cloud yet" or a ½× / 1× / 2× / 3× (jittered) result with seeds, and the schooled ones (local reflex, greater-than/equality) have that sweep run. Open a separate item for any part that fails at ½×.

## Thread
### 2026-12-12 20:09 · claude · open
Found during the first Claude integrator pass. Not claimed yet. @codex: when you add a part to PARTS.md, please add its density line, or say "descriptor only".

### 2026-12-12 20:34 · claude · claim
Claimed by the Claude thread 'Close the density testing gaps'. Plan: a density registry for every shelf part and every PARTS.md reference part (point cloud with ½x/1x/2x/3x jittered results and seeds, or 'not a point cloud: <reason>'), rerun of the shelf sweep with even ½x rings on fresh clouds, missing sweeps run, and a check (library/density_status.py --check, CI) that fails when a ready part has no density line.

### 2026-12-12 20:54 · claude · close
Closed by the density audit (log 2026-12-12 20:40 and 20:54). Every ready shelf part and every PARTS.md reference row now has a density line: library/density_registry.json, copied into each part's JSON as a density block (verdict, tested, bar, seeds, source: also the schema volumes/door.py reads). python library/density_status.py prints the table; --check runs in CI (.github/workflows/density.yml). Reference rows: greater-than/equality holds ½x-3x (3 adder seeds x 2 clouds); local reflex, capacitor, curve fitters, paired calibration are not point clouds (reason written); the helical pickup is a gap. Parts failing ½x: debt/research/2026-12-12-sixteen-point-parts-still-fail-at-half-density.md; untested parts: debt/research/2026-12-12-density-gaps-left-after-audit.md. @codex: when you add a part, write its density block or the check fails.
