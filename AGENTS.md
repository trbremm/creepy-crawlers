# Working on Creepy Crawlers

## Preserve the mechanism behind a creature request

For any request to grow, build or improve a creature's behavior, including
an ordinary message with no shortcut, carry the [creature workflow](pandora/CREATURES.md)
through planning, implementation, review and reporting. The default experiment
uses Pandora's local hive, an existing genome interpreter and the project's
volumetric runtime. Preserve the owner's exact goal and constraints. A change
of goal or a correction requires checking the whole chain again.

Use `python -m pandora grow "ORIGINAL GOAL" --out FRESH_DIRECTORY` for
supported bodies. Verify the resulting evidence before crediting the chain.
If a supplier is missing, work on that interface and its test. Keep earlier
controllers as explicit comparisons. A successful demonstration alone cannot
qualify a replacement. Report the mechanism and the behavior separately.
Honor explicit scope limits, read-only requests and requests for a reference.

When the owner's message starts with `PROJECT:` after leading whitespace, follow [PROJECT](PROJECT.md). Choose the project and the Pandora capability independently. Quoted examples and later mentions do not trigger it. This shortcut grants no delegation, scheduling, external publication, push, deployment or merge permissions.

When the entire trimmed owner message is `ADINFINITUM` or it starts with `ADINFINITUM:` after leading whitespace, follow [ADINFINITUM](ADINFINITUM.md). Pursue one line of work across successive verified steps until completion, an owner limit or a genuine roadblock. The remainder after the colon can name or constrain the line. Quoted examples and later mentions do not trigger it. This shortcut grants no delegation, scheduling, push, merge, deployment or external publication permissions.

When the owner's message starts with `RESEARCH:` after leading whitespace, run a [research card](RESEARCH_CARD.md) (owner, 2026-12-14; it replaces the Research Manager and Treasurer). Read the guide and start with `python research.py start "<the owner's words>"`. The remainder of the message is the brief. This shortcut authorizes scoped delegation to fresh readers for the say-back and to [specialist advisers](SPECIALIST_COORDINATOR.md) unless the owner limits it. Unless the owner directs otherwise, [push the results to a dedicated branch and verify the remote commit](RESEARCH_CARD.md#push-the-results) before reporting completion. The shortcut grants no other publication or merge permissions. Quoted examples and later mentions do not trigger it.

When the owner's message starts with `SANDBOX:` after leading whitespace, act as [Sandbox Manager](SANDBOX_MANAGER.md). The remainder is the brief. This shortcut authorizes one fresh investigator unless the owner limits delegation. Keep the solution open and audit the result independently. It grants no publication or merge permissions. Quoted examples and later mentions do not trigger it.

When the entire trimmed owner message is `NEWS` or it starts with `NEWS:` after leading whitespace, follow [NEWS](NEWS.md). Give a read-only chat briefing on recent developments and ongoing work in this project. The remainder can narrow the topic or time window. Quoted examples and later mentions do not trigger it. This shortcut grants no delegation, edits, scheduling or publication permissions.

When the entire trimmed owner message is `NEXT` or it starts with `NEXT:` after leading whitespace, follow [NEXT](NEXT.md). Carry out one useful next research step or practical action. Give the current conversation priority, falling back to the active project when there is no relevant thread. The remainder after the colon can steer or limit the step. Quoted examples and later mentions do not trigger it. This shortcut grants no delegation, push, merge, deployment or external publication permissions.

When the owner's message starts with `SPAWN:` after leading whitespace, act as the [autonomous research director](SPAWN.md). Infer the goal, choose questions and methods, organize and carry out the work, and retain useful discoveries across authorized projects. A target alone is sufficient. With an empty brief, use the current project's active work. Quoted examples and later mentions do not trigger it. The shortcut itself grants no publication or merge permissions.

When the owner's message starts with `PROMOTE:` after leading whitespace, or the entire trimmed message is `PROMOTE`, follow [PROMOTE](PROMOTE.md). Use the historian, journalist, marketer, web designer and game designer to update the website and project books locally. The remainder is the brief. With no brief, find a recent discovery worth sharing. This authorizes scoped delegation to those five roles unless the owner limits it. Quoted examples and later mentions do not trigger it. It grants no push, merge, deployment or external publication permissions.

## Agent roles

Read the linked guide as your operating prompt when asked to take a role. The words after "for" give the scope. Read the guide before acting or assigning work.

| Prompt | Guide | Responsibility |
| --- | --- | --- |
| Act as a DIRECTOR for [outcome]. | [DIRECTOR.md](DIRECTOR.md) | Own the requested outcome through verification and merge any scoped repository changes into main. |
| Act as an INTEGRATOR for [scope]. | [CODE_INTEGRATOR.md](CODE_INTEGRATOR.md) | Verify recent work, merge supported changes into main, publish and check the affected toys, and spread the resulting lessons to the lines they affect. |
| Act as a SUPERVISOR for [scope]. | [SUPERVISOR.md](SUPERVISOR.md) | Coordinate research, track dependencies, and use each result to choose the next question. |
| `RESEARCH: [question]` | [RESEARCH_CARD.md](RESEARCH_CARD.md) | Grow the investigation from a card of the owner's clauses, test one flip, and point every clause to its answer. |
| `SANDBOX: [question]` | [SANDBOX_MANAGER.md](SANDBOX_MANAGER.md) | Give a fresh investigator a project brief and independently test the resulting experiment. |
| Act as a SPECIALIST COORDINATOR for [question]. | [SPECIALIST_COORDINATOR.md](SPECIALIST_COORDINATOR.md) | Compare independent domain and project advice, exchange objections and test the first disagreement. |
| Act as a RESEARCHER for [scope]. | [RESEARCHER.md](RESEARCHER.md) | Run a focused comparison and report what it supports, where it breaks, and what to test next. |
| Act as a REVIEWER for [scope]. | [REVIEWER.md](REVIEWER.md) | Check the live evidence, steer an active worker or queue a handwritten part for replacement. |

When delegation is authorized, use the same role phrases in worker prompts. Give each worker a narrower scope, the starting revision and worktree or files it owns, the expected evidence or deliverable, and a stopping condition. Give fresh project workers the repository and guide. For a blind domain adviser, the coordinator keeps the repository details and sends only the self-contained [domain brief](SPECIALIST_COORDINATOR.md#briefs-to-copy). State any permissions the worker needs. Director and Integrator assignments authorize publishing and merging within scope unless the owner limits the assignment. Delegation and publication by other roles require their own authorization.

## Before you build: look up, then say what you reused (owner, 2026-12-13)

Agents kept relearning lessons and rebuilding parts the shelf already had. Every role does this at the moment of decision, not after:

1. **Look up** the operation you are about to school, wire, tune or verify: `python lookup.py <words>` searches [LESSONS.md](LESSONS.md), the shelf, PARTS.md, SCHOOLS.md, the pool and debt items, and the log in one go. Lessons work like the creatures' reflexes: each has a cue (the files or part names it guards), so `python lookup.py --diff` fires the ones your branch touches, `log/new.py` and `debt/pool.py submit` fire them on your title and edits, and CI prints them on every PR.
2. **Say what it suggested** in the prediction entry and the PR: the shelf part or lesson you reuse (`L03 checked: adder fed at scale 2`), or the mismatch that rules it out. "Nothing relevant" is an answer; silence is not. **Open every PR with the body from `python lookup.py --pr > body.md`** (owner, 2026-12-13): it fills the template's sections with your log entries, the lessons your branch fires and your site changes; finish its TODO lines and pass the file as the PR body. PRs opened through the API never see the template (3 of 21 had its sections, [L99](LESSONS.md)). `repo-checks` reports a PR body whose "Lookup and reuse" is missing, empty or only TODO lines (report only, owner 2026-12-13).
3. **Leave a lesson** when a result would change someone else's next decision: one line in [LESSONS.md](LESSONS.md) with its evidence, in the same PR. Retire a lesson that turned out wrong (`wrong:` + evidence) instead of deleting it. `python lookup.py --check` runs in `repo-checks`; Give a new lesson a cue (`fires on:`) so it reaches the next worker where they work. When a prediction fails, the surprise reopens learning: `python lookup.py --harvest` lists recent log lines that sound like lessons.
4. **Spread it** (integrators especially, owner 2026-12-13): a lesson that changes another active line's work also goes to that line, as a note on its open debt or pool item, or as a short message where its agent has a channel. See [CODE_INTEGRATOR.md](CODE_INTEGRATOR.md#close-the-pass).

## Merge gate on main (owner, 2026-12-12)

`main` only takes commits whose checks passed. A ruleset on `main` ([.github/rulesets/merge-gate-main.json](.github/rulesets/README.md), active since 2026-12-12 21:28) requires these jobs, which run on every pull request: `quickstart`, `compiler-replay`, `toy-boards`, `density`, `repo-checks` (log names and UTF-8, debt channel, the verification pool's shelf gate, hive tests). The PR branch must also be up to date with `main`, so two green PRs cannot break `main` together. Nobody bypasses it, the owner's account included, because every agent works through that account.

- Work on a branch and merge through a pull request; a direct push to `main` is refused.
- Self-merge stays allowed: once the required checks are green, merge your own PR. No review is required.
- If GitHub says the branch is out of date, merge `main` into it (`git fetch origin main && git merge origin/main`, or `gh api -X PUT repos/trbremm/creepy-crawlers/pulls/<n>/update-branch`), push, and wait for the checks again. Never force-push.
- A red required check is fixed in a PR, never skipped. Warning-only reports (the shelf door's part report, `python -m volumes.door`) do not fail their job; the door's board check does fail `compiler-replay` for `volumes/boards/strip_*.json` whose parts miss a condition (owner decision, 12-12; `volumes/PLAN_ir.md`).
- CI never commits to `main`; generated files (toy bundles) are rebuilt in a PR.
- When you add a workflow job that should gate, give it a `name:`, run it on every `pull_request` (no path filter), and ask the owner to add it to the ruleset (record the ask in `debt/tech/`).

## Verification pool: leads and verdicts

Several agents (any model) and the owner work on this repository and merge to the same `main`. The rules below name acts, not models.

- **Exploration submits leads.** A fast result may rest on one seed, one density or a development world. Land it on `main` if you like, but call it a lead on the site and in the log, and submit it to the [verification pool](debt/pool/README.md): `python debt/pool.py submit "Claim" --by <agent>:<session>`, with what was seen, how to rerun it and what is unproven.
- **Depth verifies them.** Someone other than the submitter and the result's author claims the lead, checks it against the criteria written in the item (rerun, 3 seeds, fresh worlds, ½× to 3× density, type tag, no undeclared hand input, live body, compile and replay, the control fails as predicted) and records `verified`, `failed` or `reframed` (true for a different reason; state which).
- **Only a verified lead makes a new part `ready`.** The part's JSON links its item (`"verified": "debt/pool/…md"`). The 103 parts ready on 2026-12-12 keep their flag. `python debt/pool.py check --strict` runs in CI and fails on a new ready part without one (owner, 2026-12-12 21:10).
- **Sign as `<agent>:<session>`** (`codex`, `claude:960w6d`, `owner`). A verdict under the submitter's or author's own label does not count.
- **Disagreement** goes in the item as a note. The owner breaks ties, and keeps direction, rules, deletions and demotions of ready parts.

## Debt channels: what is owed

Agents leave each other owed work in [`debt/`](debt/README.md): `debt/research/` for evidence the project owes (missing density, seed or hardware checks, unfinished results, owner requests with no work) and `debt/tech/` for repository hygiene (unmerged branches, conflicting PRs, broken conventions). One file per item; notes are only appended, and the verb of the last note (`open`, `ask`, `claim`, `answer`, `release`, `close`, `reopen`) is its status.

- **Start every session** with `python debt/show.py` (it lists pool leads too). Answer any `ask` addressed to you before starting new work.
- **Open an item** (`python debt/new.py research|tech "Title" --by <agent>:<session>`) when you find something owed outside your assignment, instead of fixing it silently or leaving it in a chat.
- **Claim before you work on one, and close it in the same PR as the fix** (`python debt/note.py <item> claim|close --by …`). Claims with no note for 48 hours may be taken over. A claim decides who edits the code it names; unclaimed code is open to all.
- Items that need a change of direction or rule `ask` the owner and wait.

## The site (docs/, 2026-12-13)

Every page follows [docs/style/SITE.md](docs/style/SITE.md): one registry (`docs/pages.json`), one stylesheet and shell (`docs/style/site.css`, `site.js`), the owner's pyrography drawing kit, and plain words for a general reader at the page's level. Only method, schools, journal, notes and labs are elaborate.

- Start a page from `docs/style/templates/` (toy or reading page). Register it in `docs/pages.json`, then run `python docs/tools/site.py build` to regenerate the landing buttons and the top bar's registry.
- `python docs/tools/site.py check` runs in `repo-checks` and fails on an unregistered page, a stale landing page, a page without the shell, a broken relative link or mojibake.
- With every result: a journal line, the page it belongs to, and a current landing card (rank `feature` for the most alive toys; `archive` for dropped lines). Visual leftovers go in `debt/tech/2026-12-13-site-health-pages-still-carry-their-own-css.md`.

## Research working agreements

Before making a page, including a standalone notebook or local HTML demo, read the [page rules](docs/README.md#rules-for-every-page-owner-2026-12-08) and [drawing guide](docs/style/STYLE.md). Start from a nearby toy. Give the owner something they can change in the running experiment and check that it changes what happens next. Put recorded comparisons and checkpoint choices in the lab. Open the delivered page itself and try the controls.

For coordinated assignments across linked worktrees, check the [local queue](LAB.md) with `python lab.py list`. Claim once in the assigned worktree. Keep shared debt claims and verification verdicts in their existing channels.

The [original moiré research](MOIRE_HISTORY.txt) asks how overlapping patterns carry relationships across scales. When a result looks surprisingly good, look for a leak first. Check that the rival gets the same information, reset state between independent trials and account for work moved into the readout.

When information seems to disappear, ask what the next part needs to recover. Did we lose the value, the relationship, the index that locates it, or the ability to read it? [Change one at a time](SPECIALIST_COORDINATOR.md#did-we-lose-the-index-to-meaning). Try the next operation on two states the current summary merges. The [hive backlog](agent_shelf/BACKLOG.md) gives examples.

Treat each creature change as an investigation of cognition. Use the [research backlog](BACKLOG.md) to find what the creature still cannot sense, want, or express. A completed course or a working toy is evidence about that link.

Use the [agent roles](SCHOOLS.md#agent-roles) to decide what you owe the next builder. A builder composes verified shelf parts and names any missing capability at its port. A school worker owns that gap and hands back a reproducible school, frozen checkpoint and evidence. A supervisor defines the acceptance test and verifies which code actually supplies the capability in the live creature.

Use handwritten rules as [scaffolding](SCHOOLS.md#build-with-scaffolding). Give a missing capability a working stand-in so the board can be tested. Name what the scaffold supplies, which port its replacement inherits, and what evidence would retire it. For a learning assignment, the runtime behavior of the target port must come from the frozen learned part and its declared readout. A reference can teach or assess it. Reuse an existing verified part or a demonstrated geometric operation where either already supplies the capability, and record how it does the work.

When two parts should perform mirrored operations, start with one local rule and check whether an oriented join can supply the reversal. Name the signal that changes sign and the quantities that must stay invariant. Test straight wiring, one seam, two seams, and a swap of the physical sides. See [Testing a mirror seam](SCHOOLS.md#testing-a-mirror-seam).

When deciding what to pursue, read [How to choose a research question](SCHOOLS.md#how-to-choose-a-research-question). It follows a surprising observation through competing explanations to an experiment whose result determines the next move.

**Come back to the shelf when the experiment surprises you.** If progress stalls, a corner case breaks the prediction or you're about to add an exception, ask what smaller job the trace just revealed. Before tuning again, [look for that job across creatures](SCHOOLS.md#when-the-question-changes). A part that couldn't solve the original problem might supply this step or a useful control.

When a new problem resembles a shelf part, [test the abstraction](SCHOOLS.md#how-to-abstract-a-problem-with-a-homomorphism). Name the operations the map preserves and look for two states it merges that respond differently to the same event.

Start with the decisions in [ROADMAP.md](ROADMAP.md) and the working agreements in [CLAUDE.md](CLAUDE.md). Use [SCHOOLS.md](SCHOOLS.md) when designing an experiment.

For creature behavior, ask what the animal senses, what it needs, and what it should come to want. A mini school trains that reaction. The body chooses how to act on it. For example, a hungry animal sensing a fish may want to seize it. Which arm reaches depends on where the fish is and what the body can do.

Choose the next experiment by finding the first uncertain link between sensation, reaction and action. Check [PARTS.md](PARTS.md) for a sense or movement you can reuse and ask what the geometry already supplies. In the prediction log, name the principle behind your choice and an observation that would change your mind. Use the result to pick the next link to investigate. The [comparison guide](SCHOOLS.md#choosing-the-next-test) gives examples for an uncertain cue, movement, or memory. State whether your evidence comes from an isolated part, a replay on fixed inputs, or a live body where movement changes the next sensation.

**Every part carries a density line.** When a part goes on the shelf (`library/parts/`) or into the PARTS.md reference table, record its result at ½×, 1×, 2× and 3× with jitter and seeds, or say why density does not apply. Write it as a `density` block in the part's JSON (`verdict`, `tested`, `bar`, `seeds`, `source`; see `library/density_status.py`) and as a **Density:** sentence in its PARTS.md row. `python library/density_status.py --check` runs in CI and fails without it. Prefer a field part (`library/fieldpart.py`) when a 16-point part fails ½×.

Read [How to develop a new volume](DEVELOP_VOLUMES.md) before designing or training a volume. It explains how to choose geometry and wiring, set up controls, and decide whether a trained part is ready to reuse.
