# Volumetric networks: handoff

Start with the [project purpose and six foundational principles](PRINCIPLES.md).
Keep a path from the behaviour of the whole organism back to a testable change in a part.

For creature behavior, follow the [creature workflow](pandora/CREATURES.md)
by default. The [foundational rule](AGENTS.md#foundational-rule-for-creature-intelligence)
uses the [Pandora pipeline](pandora/PIPELINE.md). Pandora receives wants
and needs. The hive helps decompose them, makes tools and translates.
Mendel handles genome operations. Verify the whole sensor-to-action
path with the live volumetric brain and all LLMs disconnected, including
the first choice and restart. Keep behavior scores separate from evidence
of that path.

For a leading `PROJECT:`, follow [AGENTS.md](AGENTS.md) and [PROJECT](PROJECT.md) to use or create a project with Pandora.

For `NEWS` alone or a leading `NEWS:`, follow [NEWS](NEWS.md) for a read-only update on recent findings and ongoing work.

Follow the `RESEARCH:` shortcut in [AGENTS.md](AGENTS.md) when the owner starts a message with that prefix.

For `PROMOTE` alone or a leading `PROMOTE:`, follow the same [owner message rules](AGENTS.md) and [editorial workflow](PROMOTE.md).

For `NEXT` alone or a leading `NEXT:`, follow [NEXT](NEXT.md) to continue the current thread or choose one useful project action.

For `ADINFINITUM` alone or a leading `ADINFINITUM:`, follow the [owner message rules](AGENTS.md) and [ADINFINITUM](ADINFINITUM.md) to stay on one line until completion, an owner limit or a roadblock.


by default. Check the local hive, genome and volumetric path through to
the body. Keep behavior scores separate from evidence of that path.

For `ADINFINITUM` alone or a leading `ADINFINITUM:`, follow the [owner message rules](AGENTS.md) and [ADINFINITUM](ADINFINITUM.md) to stay on one line until completion, an owner limit or a roadblock.

@AGENTS.md

For `NEWS` alone or a leading `NEWS:`, follow [NEWS](NEWS.md) for a read-only update on recent findings and ongoing work.

For `NEXT` alone or a leading `NEXT:`, follow [NEXT](NEXT.md) to continue the current thread or choose one useful project action.

For `PROMOTE` alone or a leading `PROMOTE:`, follow the same [owner message rules](AGENTS.md) and [editorial workflow](PROMOTE.md).

**Before designing or training a volume, read [How to develop a new volume](DEVELOP_VOLUMES.md).** It covers choosing the shape and topology, testing both with controls, and reusing the extrapolation school's findings.

This folder continues a long research thread (claude.ai project "Moire AI research"). The owner's stubborn idea is that emergent, regular, multiscale patterns (like moiré) can be turned into tools for machine learning. It has since grown into **volumetric networks**: neurons laid out in space, wired only to their neighbours, with structure (clusters, modules) that can be seen, cut and combined.

Read the [original research summary](MOIRE_HISTORY.txt) for the experiments behind that idea. The [specialist coordinator](SPECIALIST_COORDINATOR.md) and [hive backlog](agent_shelf/BACKLOG.md) turn the question of what survives a change of scale into comparisons we can run.

The owner wants to understand and *see* the complexity, not ship a product. Explain results plainly and be honest about what fails. Report results with numbers and how many runs/seeds they rest on. Single-seed results have misled us before.

## Machine

ASUS TUF FX505DT, Windows 11: Ryzen 7 3750H (4 cores / 8 threads), usually a GTX 1650 (4 GB). Many training scripts use one CPU thread per process. Independent seeds can run in parallel.

For deployment, verify a backend against reference outputs at startup and after reset, then measure the target board, batch size and hardware. The compiled fly timings cover board execution with host-visible outputs. Physics and sensing need separate timing. [Fly replay and calibration](log/2026-12-11/2136-native-fly-replay-and-three-way-deployment.md)

## Setup (PowerShell, in this folder)

```
python -m venv .venv
.venv\Scripts\activate
pip install numpy matplotlib
pip install torch --index-url https://download.pytorch.org/whl/cu121   # CUDA build; plain `pip install torch` for CPU only
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

## Where to find things

- **`LESSONS.md`** and **`python lookup.py <words>`**: what the project already learned, one line each with evidence, and one search over lessons, shelf, datasheets, schools, pool and log. **Run it before you design, wire or tune** ([AGENTS.md](AGENTS.md#before-you-build-look-up-then-say-what-you-reused-owner-2026-12-13)).
- **`ROADMAP.md`**: the goal, the decisions in force, every line of work with its status, and links to every plan. **Start here.**
- **`PARTS.md`**: datasheets of finished and near-finished parts (what goes in and out, where each is exact, how many seeds).
- **`log/`**: every run with its numbers. `log/<day>/` holds one file per entry (from 2026-12-08), `log/<day>.md` one file per earlier day; `python log/show.py` gives the index. `LOG.md` is only a pointer now. `LOG_arena.md` and `LOG_tentacle.md` hold the logs of two branches merged on 12-06.
- **`debt/`**: the channel between the agents working here (any model): research debt, technical debt and the **verification pool** of leads waiting for an independent verdict (`debt/pool/README.md`, AGENTS.md). Run `python debt/show.py` at the start of every session.
- **`REVIEWER.md`** and **`BACKLOG.md`**: the current reviewer role and the queue for replacing handwritten parts. **`REVIEW.md`** and **`review/<day>.md`** contain historical review notes.
- **`docs/`**: the project site (GitHub Pages, see `docs/README.md`). The landing page is a grid of buttons, one per page; the method is in `docs/method/`, the day-by-day journal in `docs/journal/`, the chapter-form history in `docs/notes/`.

## What is here (folders)

- **`ribbon/`**: point-cloud volumes whose shape matches the problem. **The main line since 12-07.**
  - Loops and seams for carries (`modadd.py`, `twistadd.py`, `seamfun.py`, `kit.py`), boards joined through the labelled port (`board*.py`), loop memory (`loopmem.py`), shape screens and spectra (`review_*.py`).
  - **`ribbon/tree/`**: curved (hyperbolic) tree volumes: OR and AND/OR trees (`treevol.py`), the twist tree (`twisttree.py`), hand-built trees (`handtree*.py`), sphere volumes (`spherevol.py`).
  - Plans: `ribbon/PLAN_basic_volumes.md`, `ribbon/tree/PLAN_twist.md`.
- **`walk/`**: creatures and toys.
  - Crawlers, snakes and millipedes; the super bug and maze navigation (`superbug.py`, `mazemem.py`, `wireschool.py`); the tentacle (`tentacle*.py`, `tentcontact*.py`, `tentacle_toy/`); the critters demo (`web/`, copied to `docs/critters/`).
  - Plans: `walk/PLAN_flight.md`, `walk/DESIGN_tentacle.md`.
- **`fly/`**: the flying fruit fly (12-09): the arrow-adder school (`sumcell.py`) and the flight board (`fly.py`: eyes, halteres, ocelli, wing hinge; 5 adders). World from `walk/flight.py`. Toy in `docs/fly/`.
- **`spider/`**: the web spinner (orb web from shelf eye + steer and the KEEP school); plan `spider/PLAN.md`, toy `docs/spider/`.
- **`sphero/`**: BOLT, the simulated twin of the Sphero BOLT and SPRK+ (sound map, light memory, recall, motor energy) and the Bluetooth host for the real robots; toy `docs/bolt/` (the featured toy). No result has been checked on a real robot yet (`debt/research/2026-12-12-bolt-real-floor-trials.md`).
- **`pillbug/`**: the fourteen-legged walker that curls up to roll; plan `pillbug/PLAN.md`, toy `docs/pillbug/`.
- **`volumes/`**: the volume compiler (descriptors built and verified into artifacts, Godot export; README Quickstart, `volumes/README.md`).
- **`library/`**: shelf code shared by the creatures (field parts, density schools, bend steering, reversing, antennae, calibration, energy).
- **`memory/`, `neurons/`, `decide/`, `vision/`, `water/`, `hopper/`, `biped/`, `bug/`, `energy/`, `tm/`**: memory rings and reflexes, typed neurons and plastic links, action selection, eye-ring schools, water creatures, the grasshopper, the human biped, the millipede of trained parts, energy budgets, Turing machines. Each has its line in `ROADMAP.md` and a page under `docs/`.
- **`agent_shelf/routing/`**: the "hive", routing questions between small local language models (ROADMAP 3h). **`rationality/`**: a deferred backlog only.
- **`cog/`, `cog_feel/`, `cog_orient/`, `cog_smallworld/`**: cognition schools (rhythm, pitch, same-or-different, permanence, extrapolation, orientation, small-world, folding), each with `PREDICTIONS.md` and `RESULTS.md` where written.
- **`ca/`**: Game of Life volumes (no longer a target, 2026-12-08).
  - `ca.py`: the shared-rule volume (594 weights) and training for Life, HighLife, Day & Night, Seeds.
  - `counter.py`: the neighbour-counting "feature school".
  - `transfer.py`: feature transplants.
  - `spatial.py` + `sparith.py`: spatial arithmetic between volumes (done 11-30 → 12-01; `results/summary.md`).
  - `proxdepth.py`, `clusterpass.py`: links by position.
  - Joining volumes (`compose.py`) lives only on the branch `claude/project-thread-pr6u79`, not yet merged.
  - Best volumes: `runs/tied_life_1_None.pt`, `runs/counter_0.pt`.
- **`arith/`**: long binary addition with a gated, settling 1-D volume (`add.py`; `runs/tied_two_0.pt` with `GATE=1` is the one run that learned it). Superseded by the ribbon loops.
- **`swarm/`**: learning a flock's hidden rule (`sim.py`, `learn.py` with `H=32 POOL=multi MIXL=1`; best net `rulex_1.pt`).
- **`tissue/`**: tissue classification by counting nuclei (paused; `tissue/PLAN.md`).
- **`rings/`**: living rings for a camera stage (done 12-02).

## Key findings so far (details in the logs)

1. **One shared local rule everywhere is the big win.**
   - Life was learned exactly from about 100 example pairs with 594 weights.
   - A per-location volume (152k weights) only blurs the rule; a dense net (526k weights) fails.
   - Shared rules run unchanged on bigger worlds.
2. **Traps:** HighLife (Life plus "born with 6") makes every network learn plain Life and stay there.
3. **Settling must reach a stable resting point.** Long addition worked only with a learned gate, scoring at two settle counts and noise during training (1 of 5 runs). The loops later made this routine.
4. **Flocks:** tracking first, then one shared per-agent rule, works. Raw pixels fail.
5. **Feature transplant:** only a network trained on a general sub-skill (neighbour counting) plugs into every rule with a new read-out, and escapes the HighLife trap.
6. **Shape that matches the problem extrapolates; shape that doesn't, fails** (12-06 → 12-07).
   - Loops learn wrap-round addition at 8 bits and run it at 128.
   - Curved trees run OR from 8 to 128 leaves exactly; flat trees crowd and fail.
   - Bending in ordinary space does not scale; topology and built-in curvature do.
7. **Seams are operations** (12-07). A seam turns a loop's carry over wherever it is placed, and several seams multiply out, in volumes trained with one seam. A twisted tree branch is a NOT.
8. **Parts join through a standard port** (12-07). With the labelled port, separately trained adders and subtractors form random boards exact to 64 bits.
9. **A stateless part must follow its current input** (12-07, two threads). Trained parts latch on what they saw first, which breaks joins. Training on late input or from the worst start cures it.
10. **The seed picks the solution** (12-08). In the twist tree, 3 of 9 seeds fall into one failing family that shows by step 1,000.
11. **Volumes must average, not sum** (12-08, PR 42). A part that sums over its neighbours only works at its trained point density and point places. A mean over neighbours plus a school at mixed density fixes it (relay: 100% followed from ¾× to 3× density, 3/3 seeds).
12. **A part should be a field, not 16 neurons** (12-09). ½x failed because thinning deleted a part's unique points and left port rings uneven. Even port rings plus field parts (place and drive smooth in angle, resampled at any density; `library/fieldpart.py`) hold the adder and wave at ½x (3/3 seeds), relay 3/4; seek and ¼x still fail.

## Working agreement: mini skill schools that compound (owner, 2026-12-08)

- **Use handwritten rules as scaffolding.** Build a runnable reference behind the intended port. Use it as a teacher or control, then test the frozen replacement on the same port with the reference and any fallback disconnected. Compare the live body on matched worlds and record which scaffolds remain. [School guide](SCHOOLS.md#build-with-scaffolding)
- **Separate assembly from growing the shelf.** Builders compose verified parts and geometric operations. School workers supply a reproducible school and a frozen part for the missing capability when the assignment calls for learning. Supervisors set the bar before work starts and verify the source of the live behavior. [Agent roles](SCHOOLS.md#agent-roles)
- **Start creature schools from an emotional reaction.** Identify what the animal senses, what it needs, and what it should want as a result. Train that reaction at the standard port and test how frozen movement parts use it in the body. Prefer an existing shelf part or geometric operation wherever it already supplies a sense, computation or movement. See [AGENTS.md](AGENTS.md) for choosing the next experiment.
- **Read `SCHOOLS.md` before designing a school.** It has the recipe, the checklist, and worked examples of how every working part was reached (what was tried, what failed, what fixed it). Site version: `docs/schools/`.

## Working agreement: autonomy and toys (owner, 2026-12-08 23:32)

- **Workers are autonomous within the brief.** Pick and start your own next step up to its stopping point. Keep the owner's turn open when they want to try something. Follow the [text shelf](agent_shelf/README.md) for handoffs. Ask the owner before changing direction (starting or dropping a line of work in `ROADMAP.md`) or changing a project rule.
- **Merge your own pull requests** when the result holds (a part meets its bar on fresh tests, or beats the shelf part it replaces); log failures plainly without asking. Fetch and merge `main` first; never force-push.
- **Both computers are free:** Roland and FP-WORKSTN-007 (owner, 22:32).
- **Every research success goes into a toy** in the same work. Use an existing toy page or a new one, replayed against Python. Exploratory sketches can stay local.

## Working agreement: the site (owner, 2026-12-08)

- When a toy is pushed, include its runnable page and assets under `docs/`. Verify the live GitHub Pages route and the assets it loads after deployment.
- **Update the site after every good result or interesting failure.** In the same PR as the result:
  - add a line to that day in `docs/journal/index.html` (newest day first; ✓ worked, ✗ failed and taught something, ~ partly; say how many runs it rests on; link the page it belongs to);
  - update the page the result belongs to (its numbers, claims table or schematic), or add a page if it deserves one;
  - a new page is registered in `docs/pages.json` (level, rank, plain blurb, schematic in `docs/style/cards/`), then `python docs/tools/site.py build` regenerates the landing buttons; never edit them in `index.html` by hand.
- **One look, one guide (2026-12-13):** [docs/style/SITE.md](docs/style/SITE.md). Every page loads `style/site.css` (after its own style) and `style/site.js` (top bar, level, "More" row); start new pages from `docs/style/templates/`. Pages are written for a general reader at their level (creature, part, inside a volume); only method, schools, journal, notes and labs are elaborate. CI (`repo-checks`) runs `python docs/tools/site.py check`.
- **Keep the animated or interactive part independent of the scrolling text and controls.** On a page with a canvas, animation or other live view, that view must stay in sight while the reader scrolls: lay it out as a sticky column beside the text on wide screens, and load `docs/style/pin.js` (`<script src="../style/pin.js" data-pin="#yourCanvas"></script>`), which moves it to a floating corner pane once the reader scrolls past it. Full-screen demos (`critters/`, `tentacle/`) do it by keeping the stage fixed and scrolling only the panel below.

## Working agreement: the owner's drawing style (owner, 2026-12-09: "All toys should have my drawing style")

- **Every toy and every drawing on the site is in the owner's pyrography style** (`docs/style/STYLE.md`, from the owner's own burnt-wood board): pale wood ground, burnt sepia lines that wobble a little and darken at their ends, legs and bodies as outlined tubes with knots at the joints, stippled shading (denser away from the light, upper left), short hatching, thin sagging threads for grids and room edges, soft smudges and fading trails for anything fast.
- **Draw with the shared kit, not new code:** `<script src="../style/pyro.js"></script>`, then `const P = Pyro.kit(ctx)`: `P.ground(w, h)`, `P.line`, `P.seg`, `P.thread`, `P.grid`, `P.ball`, `P.circle`, `P.stipple`, `P.hatch`, `P.tube`, `P.leg`, `P.knot`, `P.smudge`, `P.trail`, `P.arrow`, `P.label`, `P.plate`. Colour only as soft washes (`Pyro.tint('ember' | 'ash' | 'moss' | 'ochre' | 'plum' | 'sea' | 'rust' | 'clay', alpha)`), never bright fills. SVG schematics: class `pyro` on the `<svg>` (wobble filter) or `pyro-plate` on its box (wood and burnt ink in dark mode too; `style/pyro.css`).
- The board stays pale wood in dark mode (a lit board on a dark page): draw canvases with `Pyro.ink`, not the page's `--ink`.

## Working agreement: density-averaged links (owner, 2026-12-08: "averaging should be a rule")

- **Every new part is trained with density-averaged links.** What a point hears is divided by the point density (the expected neighbour weight), not summed raw. Use `library/density.py`'s `DenseStrip` with `norm=True` (or the same division in `port.Strip`, `vol.Ribbon`, `wave2` once they get it).
- **Schools vary the density.** Each batch samples a different density (½× to 3× points, copies jittered about 0.05), as `library/density_school.py` does, so a part learns a rule over a field rather than 16 tuned points.
- **Test every new part at other densities** (½×, 2×, 3×, with jitter) and put the result on its datasheet in `PARTS.md`.
- **The density line is checked** (2026-12-12): every ready part needs a `density` block in its JSON or an entry in `library/density_registry.json`, and every PARTS.md reference row a **Density:** sentence. `python library/density_status.py` prints the table; `--check` runs in CI. 16-point parts lose neurons at ½× even with even rings; field parts (`library/fieldpart.py`) hold it.
- Parts already on the shelf: all field-port parts were retrained with the rule on 12-08 (LOG 17:32). Averaged relay, body wave and number-to-angle replaced the old ones. Seek, angle, wave invert and leg kept their old (summed) parts, because the averaged versions were less precise (seek's cost a third of the bug's food). Cells may need another recipe (see ROADMAP).

## Working agreement: lab notebook

For [open exploration](AGENTS.md#leave-room-to-play), a short entry is enough. Put a hunch or an open question at the top, then add what you tried, what you saw and how to replay it. A surprise first noticed while playing can be recorded as such. Predict the next deliberate test before running it. Keep the seed and evidence rules below for learned arms and research claims.

- **Keep the log up to date: one file per entry (owner, 2026-12-08).** After every run or meaningful change, start a new entry with `python log/new.py "Title"`. It creates `log/<day>/<HHMM>-<slug>.md` with the `## <day> <HH:MM> — <title>` heading, stamped from the clock in Europe/Amsterdam time, and prints the path; write the body into that file. An entry holds:
  - what was run (command, env vars, seeds, steps), and code changes (file + one line why);
  - the numbers (copy the key lines; put long outputs in a `results/` file and link it);
  - anything odd, failed or suspicious, including results that look too good;
  - what you plan next.
- **Why and how this avoids conflicts.** Sessions on different branches and computers never write the same file, so merging the log cannot conflict. Add to your own entry file as the work goes on; never edit another session's entry (write a new entry that cites it, e.g. "LOG 2026-12-08 05:12"). There is no shared index to update: the day folder lists entries in time order by file name.
- **Reading the log.** `python log/show.py` lists every day and where its entries are; `python log/show.py <day>` prints that day's entries in order. Days up to 2026-12-07 are in `log/<day>.md` (one file per day; look there for "LOG.md 2026-12-01"). From 2026-12-08 they are in `log/<day>/`.
- **Do not append to `LOG.md`.** It is now a fixed header. Sessions that started before the change may still append there; that is harmless (`.gitattributes` union-merges it). `python log/rotate.py`, run by anyone at the start of a new day, moves such entries into `log/<day>/` files; it makes the same change on any branch, so two sessions that both run it merge cleanly.
- **Use the reviewer when a result needs steering or a scaffold needs deferral.** The reviewer sends an actionable next test within the worker's assignment or records a replacement in `BACKLOG.md`. Workers continue under the existing autonomy agreement. Older references such as "REVIEW 12-05 14:10" still point to the historical notes.
- Keep raw results as files (JSON or text) under `results/` or next to the script, not only in the chat. Never overwrite earlier result files; add a suffix instead.
- Use at least three independent training seeds per learned arm and count early failures. For frozen probes, identify the checkpoints and count placements, worlds and repeated readings separately. State which cases selected the model and which tested it.
- **Before a deliberate test**, log the design and predictions, then compare against them plainly when the results are in. For play, use the short entry above.

- **Before running:** write the design and predictions as a log entry, then compare against them, plainly, when the results are in.
- **Log stamps come from the clock:** let `log/new.py` stamp the entry (or run `date` in a separate call first if you write a heading by hand). Earlier sessions stamped ahead of the clock.
- **One shared `main` branch:** other sessions merge into it, only through pull requests whose required checks pass ([merge gate](AGENTS.md#merge-gate-on-main-owner-2026-12-12)). Fetch and merge before pushing; never force-push, rebase or amend. Stage your own files by name, and leave other sessions' untracked files alone unless the owner asks.
- **Plans:** each plan is its own file next to its code, listed in `ROADMAP.md`. Mark a plan's status there when it starts, finishes or is dropped.
