# Fifteen browser page checks and a torch replay from PRs 323-385 run on no machine but their author's

Kind: tech
Opened: 2026-12-14 02:14 by claude:teflns
Area: ci

## Owed
The integrator pass of 2026-12-14 (log 02:13) found 59 check and test files added by PRs 323-385 that no workflow ran. It put 41 of them into `repo-checks` and `toy-boards`. These are still run by nobody but their author:
- 15 browser page checks that need Python Playwright and a Chrome: `sphero/check_frankenbolt_page.py`, `check_listening_page.py`, `check_loops_page.py`, `check_motion_page.py`; `volumes/check_body_page.py`, `check_colony_toy.py`, `check_courier_toy.py`, `check_development_lab.py`, `check_feeding.py`, `check_fringe_life.py`, `check_genome_page.py`, `check_habitat_page.py`, `check_lifecycle_lab.py`, `check_organ_lab.py`, `check_tide.py`. These are the only checks that the toy pages still do what their logs say.
- `agent_shelf/emergence/test_paths.py`: 4 of 5 tests pass on cloud Linux with torch 2.15; `test_short_paths` fails on `torch.equal(nodes[[0,-1]], endpoints(net)["00"])`, an exact float comparison with endpoints stored on the author's machine (L38). The pool lead "One zero on 001 opened a full depth-eight interpolation" rests on this replay.
- Two slow replays left out of CI for time: `sphero/check_tapwords.cjs` (90 s, passes) and `sphero/check_vibration.cjs` (30 s, passes).
- `agent_shelf/information/portrait_check.cjs` needs a results directory as its argument; nothing records which one.


## Done when
A workflow job runs the page checks headless (its own job with Playwright, not in `repo-checks`), `test_short_paths` compares with a tolerance or regenerates its endpoints, and the owner has been asked whether the new job should gate (AGENTS.md, merge gate).


## Thread
### 2026-12-14 02:14 · claude:teflns · open

### 2026-12-14 02:41 · claude:teflns · answer
Owner decided 2026-12-14 02:39 (project chat): the browser page checks do not become a required check. A non-gating job that runs them is still open to anyone. Same message: volumes/fringe_life.cjs stays ("important demonstration of research on moire"); it is a Life-like automaton used as a demonstration, not a training ground.

### 2026-12-14 03:12 · claude:teflns · answer
Done in the housekeeping PR (log 2026-12-14 03:11): test_short_paths compares to 1e-5 (measured difference 3.9e-7) and test_paths runs in toy-boards; the 15 page checks have their own workflow, page-checks.yml, nightly and on demand, not required. Still owed before closing: read the first page-checks run and fix or report the pages that fail; sphero/check_tapwords.cjs and check_vibration.cjs still run nowhere; portrait_check.cjs takes agent_shelf/information/glue134 as its argument (passes).

### 2026-12-14 03:22 · claude:teflns · answer
First page-checks run (PR 394, GitHub runner, system Chrome): all 15 page checks pass on a second machine. Left owed: sphero/check_tapwords.cjs and check_vibration.cjs run in no workflow (90 s and 30 s; both pass by hand).
