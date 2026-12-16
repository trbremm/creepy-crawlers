# Project Democracy

**[Inheritance experiment](GENOME.md)** · A cell that fell short yesterday can win the next chance to divide, even when both cells have the same energy today. Run `python -B -m democracy.verify` to replay the genome comparisons.

Which capability should we develop next? Try giving four research roles a common shelf with only `aim` and `notice` installed. Each role reports what it still needs to produce a reply. A credit buys access to one existing instruction for everyone, including future rounds.

Run from the lab root with Python 3.10 or later.

```powershell
python -B -m democracy.council 4
python -B -m democracy.council 4 1 --urgent curiosity
python -B -m democracy.council 4 1 --urgent curiosity --double report
python -B -m democracy.check
```

With four credits, Investigate, Play and Together can all compile. Mark Curiosity urgent and it takes all four credits. Look at Investigate's remaining needs. Curiosity already paid for its report. The fifth credit buys check and completes Investigate. Play could also finish for one credit. Alphabetical order breaks that tie, so this choice says nothing about a preference for helping Together later.

## What goes up and what comes back

[The council](council.py) reads the dependencies of the [actual boards](../agent_shelf/README.md) using [Fractal](../fractal/README.md). A need carries a member ID, required parts and priority. The demand list names everyone missing each part. A social benefit here means several members can use the same purchase. Sharing an instruction leaves each invocation's inputs and outputs separate.

Every group can call the same decision function on members or nested groups. Pool merges by member ID, counts identical reports once and rejects conflicting copies. Local proposals show what each group would do with the available balance. Only the council holding the purse spends. It sees every named request, so regrouping preserves the information by construction. This is a centralized settlement with recursive reporting.

Choose the affordable bundle completing the greatest total priority, then most members, then least cost, then alphabetically by sorted part names. Priority defaults to one. The urgent flag gives one member four. Only new completions count. The empty purchase is legal and spare credits carry forward. The search enumerates unions of requests and can grow exponentially. Each round installs the chosen shelf in a temporary directory, checks which boards compile and carries the installed set forward in memory.

## Could we send less?

[Prediction](../log/2026-12-14/1136-project-democracy-and-the-missing-second-choice.md) · [Check](check.py) · [Replay](replay.json)

I expected a locally rejected purchase to cost the group a completion. Across seven two-group splits, eight budgets from zero through seven and eight price schedules (unit prices or one part doubled), restricting purchases to the union of local proposals lost **0 of 448** equal-priority comparisons. The restricted chooser still saw all needs to score those purchases. This leaves open whether proposals alone suffice to decide. The check independently tried all 128 shelves through the compiler. Flat, nested and repeated-report decisions agreed throughout.

These are deterministic cases on one dependency graph. A compiled reply measures available instructions. We have no evidence yet about reply quality, real development costs or how to infer urgency. The priority rule is a handwritten experiment. No agent runs, learns or spends money here.

Next, repeat short grants with fresh Play requests while Curiosity waits. Compare a fixed priority with one derived from unsuccessful rounds. Track both longest wait and total replies. If urgency rises but no credits accumulate, test saving for a bundle separately from deciding whose need matters.

## Five credits, two futures

With report priced at two, compare the third command above with `python -B -m democracy.council 5 --urgent curiosity --double report`. Five at once completes Curiosity. Four now buys check, play and share, leaving one. The next credit pays the rest of report and completes Investigate. Curiosity still lacks three parts. The council knows the urgency but only plans one round ahead. Carrying unspent credits alone failed to protect the larger request.
