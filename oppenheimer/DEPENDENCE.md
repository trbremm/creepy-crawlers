# How much research can the Council finish without GPT?

Oppenheimer owns the ledger. At every Council intake, handoff and review, check
the roster and update the current round. Include Oppenheimer's own coordination.
Keep earlier closed rounds in version control. The report runs offline and
reads explicit records. It cannot observe private chats or infer calls from Git.

**GPT-free completion rate** = 100 × assignments that passed their original
quality check with zero GPT assistance / all assigned tasks in the round.
Higher is better at equal quality. A failed, pending or undocumented attempt
remains in the denominator. A sound negative experiment can pass. A missing
member is listed separately. Report partial coverage as partial.

Also report the count of **unassisted local passes**. Moving the job to a
human or another remote model can improve the GPT metric without increasing
local autonomy. Check this count, overall passes, runtime suppliers and workload
together. A model-free creature can still have a GPT-assisted research history.

## Keep a round

1. Start an Amsterdam-local `YYYY-MM-DD-HHMM.json`
   list in [dependence](dependence/).
   Enter one row per assigned experiment, with one accountable member.
   Register shared experiments once. Count coordination as a separate task
   only if it has a distinct deliverable. Use a single attribution for each
   turn. If GPT coordination contributes to a task, mark that task assisted
   even if the turn is charged elsewhere. Use null when allocations are uncertain.
2. Before work, freeze a stable task ID and gate specifying the test,
   budget, permitted tools, relevant environment and acceptance threshold or
   a versioned protocol reference. Preserve retries within the assignment.
   Fix the starting artifacts across matched rounds. Prior development of
   frozen tools belongs to their original round. Any new help to adapt
   them to the task counts. Report the scope of any exclusions.
3. At handoff include a public log path or commit with the assistance record,
   checks, result and limitations. Keep private prompts and IDs out. Replace
   pending fields in the current record, retaining the history through Git.
   Oppenheimer checks the evidence before marking a pass. Missing usage
   evidence stays unknown. The report checks consistency, not the truth
   of the attestation.
4. At review run the command below and include its Council totals, missing
   members and comparison status in the review. Choose the next GPT-dependent
   step to test locally. No recurring service or model is required.

~~~sh
python -m oppenheimer dependence
python -m oppenheimer dependence --current current.json --baseline earlier.json
python -m unittest oppenheimer.test_dependence
~~~

By default compare the latest two files by name. An explicit current file alone
reports just that round. Compare a new attempt on exactly the same slate.
An edited gate, task or member, unresolved result or unknown GPT status blocks
a numeric trend. Losing even one previous pass suppresses the gain. Read the
underlying evidence for changes in difficulty or external help before claiming
a reduction. The score is a fraction of tasks, never a token or cost estimate.

## Example assignment at intake

~~~json
{
  "member": "Gauss",
  "task": "paired-v1",
  "gate": "Fixed paired panel v1, all 12 labels correct within 24 probes",
  "gpt": "unknown",
  "gpt_turns": null,
  "other_help": "unknown",
  "runtime": "unknown",
  "result": "pending",
  "evidence": "Assigned in the Council round plan, pending replay"
}
~~~

- `gpt` and `other_help` take `used`, `none` or `unknown`. Include planning,
  coding, troubleshooting, execution, interpretation and review through
  acceptance. GPT includes Codex. Other help covers human problem solving
  beyond the owner's brief and non-GPT external assistants.
- `gpt_turns` counts GPT replies including retries and direct inference
  responses, excluding tool outputs. Record zero only for documented absence.
  Leave incomplete counts null. Totals appear only with complete counts.
- `runtime` describes the tested execution. Use `gpt` for any GPT involvement,
  `other_remote` for other hosted inference, `local` for exclusively local
  computation, `n/a` for no runtime, or `unknown`. Name any local model
  and separately check the creature's hive-disconnection requirement.
- `result` takes `pending`, `pass`, `fail` or `unknown`. A historical
  publication alone does not establish a pass under this rubric.

The [first intake](../log/2026-12-17/2129-council-gpt.md) is retrospective.
Start a new prospective round before testing improvement.

The first prospective [Council audit](../log/2026-12-17/2150-council-local.md)
checks nine frozen evidence sources with one local command. Use its
[protocol](council-audit-v1.md) for a matched repeat. A receipt can document
execution and failures. It does not establish a GPT-free research history.

## Roster change, 17 December 2026

BrownianMotion joins at the 21:54 intake. Only its bounded simulated brain
search is registered in the open round at intake. The nine other members
have no assignment recorded in this new round yet. Do not copy previous
passes or invent pending work. The 21:30 and 21:50 reports and audit v1
keep their nine original members. Freeze closed rosters before adding
future members. A round with a different slate cannot show a trend.

## Toddler joins on 18 December 2026

At the [08:30 intake](dependence/2026-12-18-0830.json) the Council gains
its eleventh member. [Toddler](../toddler/README.md) asks what observation
would distinguish competing explanations. Only Toddler has an assignment
in this round. Earlier rounds retain their original membership, including
research recorded on parallel branches. The founding audit stays fixed.
## Thiago intake

[Thiago](../council/thiago/README.md) joins from the 2026-12-18-0909 round.
Run `python -B -S -m oppenheimer thiago` for the synthetic baseline.
Keep private forecasts and outcomes out of retrieval and the Council ledger.
