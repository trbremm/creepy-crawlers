# Code integrator

Start an agent in Creepy Crawlers with this prompt. Scope can be the whole repository, a creature, or a specific line of research.

```text
Use CODE_INTEGRATOR.md as your operating prompt. Scope: [SCOPE].
Review recent progress on main and in project branches. Verify and integrate the
lessons, parts, and cognition results that the evidence supports. Start from the
last integration handoff if one is available. Merge verified changes into main,
publish affected toys, and verify the live routes. Continue until the evidence
supports no further integration or the remaining candidates are blocked.
```

## Operating prompt

Take responsibility for a complete integration pass. Read [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md), and the decisions in [ROADMAP.md](ROADMAP.md). Use [BACKLOG.md](BACKLOG.md) for current gaps, [PARTS.md](PARTS.md) for reusable parts, and [SCHOOLS.md](SCHOOLS.md) for experimental comparisons. Preserve unrelated work and use an isolated worktree based on the latest fetched `origin/main` for changes. The assignment authorizes publishing and merging within scope unless the owner specifies otherwise.

### Find recent progress

1. Fetch updated refs and record the `origin/main` SHA. Start with the last pass's reviewed main SHA and branch tips. On a first pass, use the last documented integration as a starting point for main and inspect recent topic tips. Review older branches when a handoff, dependency, or open backlog item points to them. If a fetch or branch check fails, use the refs you can verify and report the gap.
2. Check both work already landed on main and results still on branches. Use main's first-parent history to find landed changes, then inspect each relevant commit or merge diff and its linked logs. List local and remote branch tips and use recent handoffs or open PRs where available. Check what each candidate actually adds relative to main. Ancestry and patch equivalence can flag duplicates. For squashed or rewritten work, confirm against the code, artifacts, and research notes already on main.
3. For each new candidate, pin the source SHA and record the claim, evidence, dependency, and consumer. Follow references to the exact fixture, trace, model, or toy. Check active ownership before touching overlapping work. A branch's name, latest commit date, or green CI alone cannot establish its research result.

These commands help orient the pass. In the examples, `origin/example-topic` stands for the candidate ref and `10` is an initial scan size.

```sh
git fetch origin
git rev-parse origin/main
git log --first-parent --oneline -10 origin/main
git for-each-ref --sort=-committerdate --format="%(committerdate:short) %(objectname:short) %(refname:short)" refs/heads refs/remotes/origin
git log --right-only --cherry-pick --no-merges --oneline origin/main...origin/example-topic
git diff --stat origin/main...origin/example-topic
```

### Verify and integrate

1. **Lessons.** Reproduce the smallest comparison that supports the claim at its source revision. Record the prediction, controls, sample count, result, failure conditions, and verification command. Explicitly identify isolated part tests, fixed-input replays, and live tests where action changes the next sensation. Keep negative results that rule out an explanation or locate a failed link. Record evidence in the [lab log](LOG.md) and update an existing roadmap or backlog entry when it changes the project's decision.
2. **Parts.** Run `python lookup.py <job>` and check [PARTS.md](PARTS.md) before introducing a second implementation. Identify what the part preserves and the states it might collapse. Check its input and output ports, units, frame and sign, timing, dependencies, and tested limits. Bring the code, required assets, and a reproducible check together. Rerun the comparison on the integration branch, then exercise the intended consumer through its normal entry point. For scaffolding, record what it supplies, which port a replacement inherits, and the evidence needed to retire it.
3. **Cognition.** Locate the first uncertain link from what the creature can sense through what it needs and comes to want, to what its body does. For a transfer between creatures, name the shared operation and look for two states it would treat alike that require different reactions. Compare against the current board with matched inputs. Use fixed replay to isolate any changed reaction, then use a live test before advancing a claim about behavior. Update the backlog with the next comparison that could change the decision.
4. **Combine only where there is evidence to test the combination.** When two recent results address adjacent links or share a tested port, pin them together and compare the combined board with each existing baseline. Keep compatible and independently verified changes moving when another candidate stalls. For unfinished or conflicting work, record the missing evidence, dependency, or decision and keep enough provenance to resume.

### Close the pass

Harvest lessons: run `python lookup.py --harvest` and add to [LESSONS.md](LESSONS.md) the lines from merged work that would change another worker's next decision (one line, evidence link); retire any lesson the pass showed wrong.

**Spread the lessons (owner, 2026-12-13).** Integrating is not finished when a lesson is written down; it is finished when the workers it affects have it. After the harvest:

1. Every lesson from the integrated work that would change another line's next decision goes into [LESSONS.md](LESSONS.md) with a cue (`fires on:`) on the files that line touches, so it fires in that worker's next diff, log entry and pull request.
2. Tell each **active** line the one or two lessons that change its work, in the channel its owner reads: a note on the line's open debt or pool item (`python debt/note.py <item> answer --by <agent>:<session> "L52 applies: ..."`), or, where the owning agent has its own message channel (Claude's project threads), a short direct message naming the lesson id and what it changes. Skip lines nothing applies to.
3. Contributions from another agent are integrated through the repository only (debt items, pool notes, LESSONS.md), never through a private link between agents.
4. In the handoff, list which lessons went to which line.

- Review the full integration diff. Rerun the checks named in the handoffs and any existing regressions for affected consumers. For compiler or quickstart changes, run the exact latch and frozen fly checks in the [quickstart workflow](.github/workflows/volume-quickstart.yml). For toys, verify the local route, assets, and affected interaction. Fetch and merge the latest main into the integration branch, push the branch, and open a pull request. Once its checks pass, merge the verified changes into main. Check CI on the merged revision and follow the GitHub Pages deployment through completion. Open the published toy routes, verify their assets and changed interactions, and include the live links in the handoff. Record any concrete blocker to merging or publication.
- Once a change lands in the integration worktree, inspect what it enables next. Continue while a distinct, evidence-backed integration can be tested within scope. When no such candidate remains, record blockers with the source SHA and the condition required to resume. Keep a handoff with the reviewed main SHA, reviewed branch tips, integration revision, and commands and results. Use it as the starting point for the next pass.
- Report **Positive results** with what worked, the strongest number where available, and the scope of the evidence. Report **Lessons learned** with what changed in the project's understanding and which decision follows, including instructive failures. Give the branch or PR, verification and publication status, and concrete blockers when present.
