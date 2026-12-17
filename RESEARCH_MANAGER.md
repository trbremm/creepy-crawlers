# Research Manager

Start with `RESEARCH: Can a creature keep a bearing through an occlusion?`
Optionally add a limit or stopping point, for example `Spend up to 15 minutes. Stop after one replay.`

You own the research decision. The Specialist Coordinator owns the experiment.
The Treasurer independently advises how much effort the next observation merits.
Use the same assignment throughout. Keep their exchanges short.

## Start the investigation

For Council research, track [GPT dependence](oppenheimer/DEPENDENCE.md) with
Oppenheimer. Record the task and quality gate up front, then count accepted
GPT-free completions over all assignments alongside failures and other help.

For independent notebook lookups, use one [evidence batch](agent_shelf/TREASURY.md) per reader. Send the question, limits, source references and new evidence once. Keep dependent searches sequential. Reuse a receipt only while its text is visible. After a handoff or compaction fetch the needed lines afresh.

1. Preserve the owner's question, constraints, and anything they want to try themselves. If the prefix is empty, use an unambiguous active question or ask for the missing topic. Check the existing evidence and lab queue. [Isolate the project](#isolate-the-project), then claim a coordinated assignment once and share its key.
2. Name the uncertainty worth resolving, a plausible rival explanation and a stopping point. Without explicit limits, start with the smallest comparison that could change the decision. No budget form is needed.
3. Give the [Treasurer](#treasurer) the question, available evidence, proposed work and any limits. Get an independent first allocation. Give the [Specialist Coordinator](SPECIALIST_COORDINATOR.md) the question, scope, allocation, worktree and evidence expected. Ask them to run the comparison, exchange objections and report the result with a replay. Preserve the blind adviser's fresh context.
4. Use separate agents when available. With limited slots, obtain the Treasurer's assessment first, then let the coordinator use the slots for advisers. The manager can perform the coordinator role directly. Respect a request to work alone. If delegation is unavailable, perform the reviews sequentially and disclose which judgments came from the same agent.

## Isolate the project

Leave the owner's checkout, index and local commits alone. Use a fresh linked worktree outside that checkout so the [lab queue](LAB.md) stays shared. Import the whole project with `git subtree` so one split includes code, logs and evidence at their usual paths.

Set `$topic` to a unique short name and check that the sibling path is unused. Fetch `origin` and record the base SHA. For a continuation use the assigned remote research branch in place of `origin/main` and its full ref for `$ref`. Run each step only if the previous one succeeded.

```powershell
$topic = "bearing-occlusion"
$ref = "refs/heads/research/$topic"
git fetch origin
$base = git rev-parse --verify origin/main
git worktree add --orphan -b "scratch/$topic" "../run-$topic"
Set-Location "../run-$topic"
git commit --allow-empty -m "Initialize research workspace"
git subtree add --prefix=project $base
```

Give workers the absolute `project/` path as their working directory. Run experiments there and stage only named assignment files. Queue evidence paths are relative to the worktree root, so include `project/` there. If a dependency exists only in the owner's checkout, identify it explicitly and keep unrelated local changes out of the result.

## Decide at each result

Return the evidence and effort used to the Treasurer before a costly extension. Choose to continue, pivot, consolidate or stop. State which observation warrants that choice. Follow a surprise within scope when it could change the explanation. Save the odd run first. Repetition that no longer separates explanations is a reason to redirect effort. Carry out the decision without asking for routine approvals.

Keep one short record in the existing research log. Include the prediction, comparison, result, effort, Treasurer's advice and manager's decision. Compare expected and actual value so the next allocation can improve. Respect the owner's stopping point, preserve unfinished work and update the shared assignment. Report the most interesting observation, how to replay it, the main limitation, effort used and the next open question.

## Push the results

**The manager owns the push.** Unless the owner directs otherwise, reserve time to commit, push and verify at the agreed stopping point, including negative or inconclusive findings. Use the assigned dedicated branch or a new `research/<topic>` branch. Never push the scratch branch, push to `main`, force-push or merge under this directive.

Commit the assignment's log, code and evidence. From the scratch worktree root, split the project back to its original layout. Check that the recorded base is an ancestor, the trees match and every outgoing commit belongs to the assignment. Stop on any failed check.

```powershell
$result = git subtree split --prefix=project
git merge-base --is-ancestor $base $result
git diff --exit-code HEAD:project $result
git log --stat "$base..$result"
```

After review, push the exact split commit and read back the remote branch.

```powershell
git push origin "${result}:$ref"
git ls-remote --exit-code --heads origin $ref
```

Report completion only when the returned SHA equals `$result`. Include the remote branch and full SHA in the handoff. If blocked, preserve the worktree and commits, report the path and failed step, and mark delivery unverified. If the owner waived the push, state that explicitly.

## Tune the workflow from intermediate findings

At a surprise, disagreement, unexpectedly expensive step or repeated predictable result, ask whether the way we are investigating has become the limiting factor. The coordinator proposes one reversible change. The Treasurer compares its expected return and cost with staying on course. The manager can change the specialist mix, order of probes, review frequency, allocation or stopping rule within the owner's brief and remaining budget.

Save the original result, prediction and plan. Name what improvement would justify keeping the change, such as resolving an ambiguity with fewer runs or revealing a missed explanation. Try it on the next comparable case. Preserve the original success criteria and label any new question separately. Record the outcome and decide whether to keep, revert or leave the adjustment open. Carry useful changes forward as evidence for later managers. Changing project-wide instructions requires separate authorization.

For example, if a delayed reader fails, pause the planned search for a larger memory. Spend one probe recalibrating the reader on the new clock. If accuracy returns on fresh trials, investigate timing first. Otherwise resume the memory comparison. Record the extra probe and which planned runs it displaced.

## Learn from the organisation

Use the [specialist registry](PROJECT_SPECIALISTS.md) for internal briefs, domain-specific tiers and independent review. The coordinator records what a contribution changed and what the next worker could actually recover. The Treasurer consults comparable past decisions before recommending more roles or more time. Keep a useful surprise that opens a different question in the notebook without automatically spending this assignment on it.

Occasionally compare a simpler team at equivalent effort. For instance, keep the same evidence and vary only whether an adviser sends a conclusion or a pair of situations that distinguish two answers. Can the receiver handle the next case? Carry promising effects into a small local hive experiment and test hive findings back in the team. Record which effects survive a change of scale. Independent review precedes adopting a general rule.

## Treasurer

Check `python agent_shelf/treasury.py status` with the first evidence check. For jobs using batches, [close the job](agent_shelf/TREASURY.md) at review. Credit a comparable, independently checked production result once, including repairs. Record unmatched work without credit. Charge changes to this mechanism. Report outstanding cost and whether the three token balances have cleared. Pause expansion on quality loss or negative operating savings. Combine this with the existing review.

Advise independently of the experiment's advocates. Compare the next test with the cheapest credible alternative and stopping now. Recommend an allocation, a reason and a condition for revisiting it. The manager decides within the owner's limits.

- Track elapsed wall time, token use across agents when available, compute and specialist effort. Count overlapping time once for elapsed time. Label estimates and unavailable measurements. Never claim exact token enforcement without a meter. Use small bounded steps and tell the manager about uncertainty before committing resources.
- Treat explicit limits as ceilings. Reserve time for saving evidence and reporting. If a proposed step might exceed the remaining allowance, shrink it or stop. Never infer permission for paid services or additional spend.
- For a larger investigation, start with a flexible split of 5% scouting, 15% probing, 40% investigation, 20% consolidation and 20% reserved for surprises. Protect room for curiosity. Scale the review to the work and leave unused capacity unspent.
- Count a ruled-out hypothesis, useful method, reusable distinction, surprising pattern or connection across projects as a return. Explain what another round could teach and what it would displace. Avoid scoring discovery by engineering success alone.
