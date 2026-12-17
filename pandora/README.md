# Pandora

**[Pandora from A to Z](PIPELINE.md).** Pandora receives wants and needs.
The hive helps decompose them, builds tools and translates. Mendel handles
genome operations. The live volumetric brain must operate and learn with all LLMs
disconnected. See [acceptance tests](CREATURES.md#division-of-responsibility) and
[T1's body plan](T1_BODY.md). Earlier creature commands below document
comparison experiments, including the seven-choice exploration trial.
Their receipts establish only the paths they actually checked.

From the repository root with Python 3.10 or newer, run `python -m pandora`.
The standard library serves a local chat on a free loopback port and opens
the browser. Ctrl+C stops it. Use `python -m pandora ui --no-browser --port 8765`
for a stable address, or `python -m pandora chat` in a terminal.

The overview shows the latest recorded robot, outstanding requests and
recent sessions. Click a session to replay its verified local recording.
Use **Check battery** for a fresh read on the most recently recorded BOLT.
This explicitly starts a short Bluetooth connection using the hardware
environment. It sends no drive or wake command. A timestamp marks the new
reading for this page only. Avoid checking during a hardware run.
Loading or refreshing the overview reads local data only.

Press **/** to focus chat. Use **Needs** to filter requests by state,
copy a request or open its evidence. Switching views keeps the chat draft.
Reloading clears chat. Motor authorisation stays in the terminal.

## What contributes to a decision?

**Pandora** keeps the conversation and unresolved needs together. Expand
**What makes Pandora work?** to see four parts of the developmental loop and
the supporting infrastructure. Ordinary chat uses routing rules and search.
The local model runs for explicit hive activity and need reviews. Learn
requires taught examples.

Run `python -m pandora cajal spark 0` to trace an ear impulse through intact and split [voice tissue](../cajal/README.md). Compare channel 2 at the third tap.

**The Shelf** keeps specialists available for a particular job. Open Freud
and choose **See evidence**. Switch from present to disconnected. Six
records disappear while the decision stays the same. In **The Laboratory**
try Ego on the same display and inspect the cost comparison. The first
number in each row counts paid checks, followed by any wrong readers found.
The two rows use costs 2 and 3. Changing views preserves a draft and chat.

~~~powershell
python -m pandora organs
python -m pandora shelf freud
python -m pandora laboratory
python -m pandora audit einstein
python -m pandora audit --json
python -m pandora audit creature --body
~~~

The [inventory](anatomy.py) supplies names, usage, current placement and
source ownership. Registry records expose this under `development`.
The browser and listing commands read the [saved comparisons](results/anatomy.json).
The audit command repeats bounded comparisons locally with an isolated
memory store. Only `--body` replays the simulated toddler, using the
saved planner choice. No device or new model calls are needed for the
audit. A judgement applies to the measured output on that example.
The laboratory preserves exploratory methods including the Pascal work
from Supernova and Singularity. Technical commands and imports remain available.

[Audit, failed guesses and rediscovery trials](../log/2026-12-14/0000-pandora-anatomy.md)

## Pandora needs help

Open the developmental backlog above the chat. The first request comes
from the highest ranked need still seeking help. Inspect the attempts,
compare the cited observation with the proposed test and copy the question
if you want to pass it on. **Defer** removes it from the front. **Resume
and review** asks the local hive to reconsider. The chat stays usable during
a review. Nothing is sent to another agent or added to the lab queue.

~~~powershell
python -m pandora needs
python -m pandora needs reflect biped/results/pandora_growth_02
python -m pandora needs show 1
python -m pandora needs help 1
python -m pandora needs defer 1
python -m pandora needs review 1
python -m pandora needs review
python -m pandora needs revisit 1 NEW_RUN_DIRECTORY
~~~

Use the printed ID. Import a given run once. Use **review** for a second
opinion on the same record. With no ID this reviews all active goals.
New CLI grow and hive runs get a separate local review after completion.
Failures before completion and unanswered searches are recorded immediately
and wait for review. Review repeats catalog searches. It never runs a
candidate or replays physics. Review may need up to twelve fresh Qwen processes per need.
An unavailable reader, unusable evidence or malformed reply leaves an open
record. See its history for details. An old review is excluded from the input.

Priority is a supplied rule. Count attempts, add twice the number of linked
unresolved goals reachable through shared needs and downstream dependencies,
and add one for a newly available prerequisite or shared solution. An exact
goal and operation identify a series of attempts. Other goals keep their own
identity. Word overlap retrieves up to three memories and six registry or
previously resolved candidates. Qwen separately proposes a link and chooses
a possible supplier. Ordinary suggestions use described capabilities,
including specialist contracts, registered text parts, checkpoints with
weights and previously resolved needs. A first choice from a multi-item
menu must survive reversed order. A singleton has no order control.
A proposed supplier leaves the item investigating.
Links are hypotheses. Prerequisites must reverse when the inputs swap.
A cycle of prerequisites is recorded and refused.

Use `python -m pandora needs review 1 --research` to allow a separate
lookup of experimental leads if ordinary search yields no stable nominee.
This may add one model call. A lead leaves the help request open.

Use `python -m pandora needs recommend 1 ego comparisons.json` only after
the same specialist was nominated on two distinct attempts and the goal
was resolved. Supply the original `goal`, the shelf ID in `component` and
text references to `fresh`, `disconnected`, `restored`, `simpler` and
`integrated` observations. The command records operator-supplied evidence
for owner review. It checks the fields and nomination history. It cannot
verify the contents of those references. Before approving a change,
confirm benefit on fresh attempts, loss on removal, recovery on restoration,
failure of the simpler alternative and continued benefit in the whole system.
Use the same comparisons when reconsidering a living organ. Placement
changes require an explicit owner decision. No recommendation edits code.

For a selected local measurement, put the original request and operation in
request.json and measurements in evidence.json. Optional plan.json supplies
the attempted action in answer. For example, an instrument could record
`{"request":"Receive all eight pulses","operation":"receiver","expected":{"received":8}}`
and `{"received":3}`. Keep the expected scalar fields fixed from the first
attempt. A later folder must have a newer request for the same goal and
operation. Only an exact match to the original target plus a local judgement
of success can close that measured need. This trusts the instrument. A lookup
can close on a repeated match and a success judgement. An experiment with no
such test remains open. Registering a supplier or verifying the toddler motor
path cannot certify walking. Run **verify** separately for the motor path.

Local memory lives in `pandora/needs.sqlite3` under the common Git directory,
shared by linked worktrees. Without Git it uses `~/.local/share/pandora`.
Set `PANDORA_NEEDS_DB` to an isolated database for tests. Goals, missed
searches, attempts, file paths and evidence persist after reloading chat.
Use trusted local files. The browser only accepts a need ID and an action.
Folder imports are CLI only.

[Blind replay and controls](../log/2026-12-14/0000-needs.md)

## Growing an experimental help indicator

Try a single request. The fixture raises it, waits, resolves it and waits
again. A direct wire loses it on the first quiet tick. The local hive sees
a discrepancy, translates recorded backlog states into output examples and
selects a component. The typed search can use a direct wire or one instance
of that component. It tries up to 64 candidates in each of three rounds.

~~~powershell
python -m pandora needs experiment unresolved-request --out trial
python -m pandora needs verify-development trial
python -m pandora needs capabilities --from trial
python -m pandora needs indicator 1 amber quiet quiet blue quiet amber both --from trial
~~~

Each invocation of the indicator reloads the frozen program and starts empty.
Each argument advances it by one tick. Try changing the first amber to blue
and compare the next two quiet ticks. The program sees only the two pulse
inputs. The backlog independently scores its outputs. One indicator handles
one outstanding request. Concurrent requests and persistence of running
state across invocations are outside this experiment.

Use a fresh directory per run. Other experiment variants are `reversed`,
`renamed`, `menu`, `removed` and `restored`. Try removing the storage
component and then retrying the very same need with the full catalogue.

~~~powershell
python -m pandora needs experiment unresolved-request --variant removed --out missing
python -m pandora needs verify-development missing
python -m pandora needs develop 1 --from missing --out retry
python -m pandora needs verify-development retry
python -m pandora needs capabilities --from missing
~~~

An unsolved experiment exits with code 1 and saves the help request.
Successful verification of either outcome exits with code 0. Each experiment
keeps its own needs database and capability shelf. A retry writes new evidence
and retains the capability in the originating database. Omitting `--from`
selects the usual local backlog. Only the exact measured indicator task is
supported for development. Ordinary review never starts development.

Inspect `source.json`, the numbered calls, `result.json` and `receipt.json`.
A candidate that passes the examples is frozen in `genome.json` before
independent qualification. Verification uses recorded replies, reruns the
search and compiler, and checks the evidence against the local receipt.
It checks reproducibility, not authenticity of an untrusted recording.

[Experiment and limitations](../log/2026-12-14/0000-first-development.md)

## Local hive

Run `python -m pandora communication replay` for the [communication school](../agent_shelf/communication/README.md).
The opt-in `communication cycle` compares prompt changes on shadow assignments and leaves active prompts alone.

Ask Pandora "local hive" to see live projects. In a terminal, use a new
output directory each time. The [dish](../agent_shelf/dish/README.md)
provides local Qwen3-1.7B Q8. Planning and review use separate contexts
on the same weights. The model has no shell or file access.

~~~powershell
python -m pandora hive log "Design a check for duplicate observations" --out spawn/local/log-advice
python -m pandora grow "Help a toddler walk" --out spawn/local/nursery
python -m pandora verify spawn/local/nursery
~~~

Advice sees the goal and catalog metadata only. In the older creature
comparison, grow selects the body. Pandora asks the local planner to choose a sensory
channel, runs the genome and field relay, then passes measurements to
the reviewer. Check
request.json, plan.json, evidence.json and review.json separately. A failed
choice stops before the trial. A failed review leaves existing evidence.
Model opinions can be wrong. [First trial and limits](../log/2026-12-14/1351-pandora-asks-a-local-hive-to-direct-toddler.md).

Only a complete replay earns verified.json. This verifies the path to the
motors. The [toddler regression](../log/2026-12-14/1400-pandora-rejects-the-toddler-shortcuts.md)
leaves walking untested. No arbitrary model text is executed.

## T1 discovery

The overview shows the latest hive proposal in T1’s notebook. Select a
recording to compare peak distance with the finish. Orange points mark
samples where the candidate reader fired. With a distance reader, change
the synthetic finish to run its compiled vote and the policy in the browser.
The drag comparison shows two saved planar simulations. The LAN viewer
omits private text. Neither interface has a physical release button.

Run from the root with NumPy, Node, the installed local hive and a fresh
output directory. T1 must be the nickname of a BOLT with a stationary
baseline and a completed pulse. Keep the original recordings in place.

~~~powershell
python -B -m pandora grow "Create a plan for Pandora to discover for herself how to move T1, without Astra doing it for her." --out spawn/local/t1-new --reference
python -B -m pandora verify spawn/local/t1-new
python -B -m unittest pandora.test_t1
~~~

The T1 adapter fixes the first intention to finishing elsewhere. The hive
proposes a feature, threshold and temporal vote. It can repair them against
a physical recording and a synthetic stop at its peak. If direct revisions
fail, a bounded search compiles nearby variants and the hive chooses among
passing ones. Check the separate synthetic probes and other recordings in
evidence.json. A short vote can still confuse a passing excursion with a
settled endpoint. The independent assessor uses four final samples, speed,
elapsed time and stationary drift. Check physical displacement against a
floor mark.

The experimenter supplied the available genes, four policy inputs (no
experience, missing signal, false, true), a single forward pulse envelope,
the independent tests and the conversion from field strength to units.
The hive supplies each branch's activation, duration and prediction in
independent contexts. The compiler builds the branch selectors. The frozen
colony and relay produce the activation lookup table. Only the most recent
result selects a branch at runtime. Erasing that input tests the frozen
policy, while the model may still have seen earlier examples during design.
Read changed, controls, effects and simulation independently of the replay
verdict. The twin models a planar roll and cannot establish traction or
rocking on the real surface.

Physical trials require fresh explicit approval for that exact proposal.
After confirming a clear floor and inspecting the proposal and receipt,
the operator can release it once from the local CLI with
`python -B -m pandora.t1 FOLDER --approve-one-pulse FULL_DIGEST`.
The receipt, sensor comparison, field effect, changed choice on the
synthetic finish, current session history and newest proposal must match.
The hardware host checks power and telemetry. Requested windows are
100, 200 or 300 ms with a 30-unit ceiling. Sensor timing determines
actual duration. A missed window or failed run needs inspection.
The operator must observe the stop. The hardware log, frozen decision
and next offline proposal stay in the trial folder. Each further release
needs separate consent. No browser route invokes this command.

## Experiment routes

Every `grow --test` route is one line in [routes.py](routes.py), with its kind: `Frankenbolt` for a body test in the rolling twin, `Lab` for a hive or designer experiment that proposes or chooses recipes.

~~~powershell
python -m pandora grow "GOAL" --body Frankenbolt --test whole --out spawn/local/whole-check
python -m pandora grow "GOAL" --body Lab --test designer --out spawn/local/designer-check
python -m pandora verify spawn/local/designer-check
~~~

To add a route, write `pandora/<name>.py` with `grow(request, out)` and `verify(folder)` (plus `<name>.mjs` if it has a worker), add the name to `routes.py` and add its test. The command line, `verify` and the anatomy inventory read the table. `--body Frankenbolt` still works for Lab routes, so recorded commands stay valid.

## Original BOLT

Open **Original BOLT** at `/original` for the frozen Knock Twice pilot,
planar twin and read-only T1 recordings. The [commissioning runbook](../sphero/KNOCK.md)
describes the timing gate, observation mode and contained trials.

## Frankenbolt

Open **Frankenbolt** from the Pandora home screen. Choose patrol, cross and stop, or out and home. Set a distance, push interval and motor strength. Move the locator past a mark, then back inside. Step through the next pulse to see which direction the latch remembers. The slider advances one observation. The moving preview uses an illustrative glide model. It does not predict physical stopping distance.

**Download verified brain** saves a DrFrankenstein direct BOLT artifact with an embedded replay. The controller runs on the host. A signed ring fires once per 8, 12 or 16 observations. Crossing a boundary means strictly beyond it. The two one-shot goals latch motor inhibition until the controller restarts. These are designed rules. The listening twin's ear and adaptive beacon need inputs that the direct port does not yet provide.

### Watch a bounded deployment

Launch the local monitor with the path that the host will create, or select an existing log to review. The file stays local. Use a fresh name for each new session.

~~~powershell
python -m pandora ui --bolt-trace sphero/results/pandora-bolt.jsonl
~~~

Choose **Watch BOLT**. In the separate host terminal select the downloaded JSON with `$env:BOLT_ROBOT_ARTIFACT` set to its full path. Follow the [existing direct BOLT procedure](../sphero/README.md#bolt-deployment) using `pandora/bolt-controller.mjs` as the deploy module and that same trace path for `--out`. Arming, device selection, stop attempts, motor limits and the 0.5 to 5 second window stay with the terminal host. The monitor has no device controls. Preview edits cannot change a running board.

Each command carries a snapshot of the clock cells, limit flags, remembered direction, completion latch, settings and board digest. Pandora polls the selected log every 150 ms, ignoring incomplete lines. It marks an unfinished stream stale after 600 ms. Compare requested vs host-applied units with measured locator position. A recorded stop means the host sent a stop request. It cannot confirm physical rest. Use the frame slider to review and **Follow newest** to resume tracking. A session from another controller may have no internal observations.

Run `python -B -S -m unittest pandora.test_bolt` for offline checks and `python -m pandora.check_bolt_ui` with Chrome and Playwright installed for the end-to-end browser check.

## Try it

1. Ask **find fly scripts**. Pick a file or say **show 1**. Try **fly scripts page 2** for another set.
2. Ask **recent notes** and pick one to read its opening. **Check setup** lists optional runtimes, packages and missing guides.
3. Ask **workflows**, pick a shortcut, then type **NEWS: What changed this week?** Copy the brief into an agent session in this repository.

Chat recognizes English requests locally and searches names, paths and descriptions.
It remembers the last choices for numbered replies. A new chat clears the conversation.
Restart the server to pick up new files. The browser can read previews, replay fixed
examples and prepare requests. Commands and agent launches stay in the terminal.
Use a trusted machine because other local users can reach the port.

## Teach Pandora a phrase

In terminal chat, correct an unanswered question on the next line.
Start `python -m pandora chat` and try these lines in order.

~~~text
inspect runtime backends
/teach pandora.it
show 1
Inspect runtime backends?
quit
~~~

Pandora checks the correction and immediately shows the operation.
`show 1` opens its source. If the operation is missing, retry `/teach`
with a valid name. Another question clears the pending correction.

Corrections last for this chat by default. To keep them, start with
`python -m pandora chat --save-routes .my-chat.json`. After a successful
correction, quitting or reaching end of input saves all routes, including
any loaded with `--routes`, to the new file. Reopen with
`python -m pandora chat --routes .my-chat.json`.

### Review a batch

Try a question that normally gets no matches. Use a fresh output filename.

~~~powershell
python -m pandora ask "inspect runtime backends"
python -m pandora learn pandora/routing_examples.json --out .my-routes.json
python -m pandora ask "Inspect runtime backends?" --routes .my-routes.json
python -m pandora chat --routes .my-routes.json
~~~

The second answer shows Project IT and its source. In chat, try **audit the
tool inventory**, then **show 1** to open the coverage implementation.
Use the same option with `ui`. Omit it to return to ordinary search.

Copy [the examples](routing_examples.json) and add a pair for each phrase
and intended operation. Check the target with `levels` first. Pandora
replays each question through its own reply function with and without the
proposed routes. A duplicate phrase, an existing answer, a missing supplier
or a failed replay stops the whole update before writing.

The table matches whole phrases, ignoring case, extra spaces and trailing
question marks. Ordinary replies and search hits always win. Routes show
the operation and source choices without running the tool. You judge
whether the mapping makes sense. Replay checks that Pandora delivers it.
Keep the file local if the questions are private.

### Try a new combination

~~~powershell
python -m pandora learn pandora/suggestion_examples.json --out .combinations.json
python -m pandora chat --routes .combinations.json --suggest
~~~

Ask **list compute backends**. Pandora has seen **inspect runtime backends**
and two variations. One changed *inspect* to *list*, the other changed
*runtime* to *compute*. All three led to Project IT. Pandora suggests
`levels pandora.it` and shows its evidence. Try **list remote backends**
to see it hold back.

Enter `/teach pandora.it` immediately after a suggestion to confirm it,
or give the operation you intended. Only explicit corrections become
examples. Asking to inspect a suggestion leaves it unconfirmed.

`--suggest` works with `ask`, `chat` and `ui`. It only runs after a miss.
It requires two single-word substitutions in different positions with a
shared starting phrase. Conflicting one-word neighbors or supporting
examples veto the guess. Word combinations can change meaning, so check
the proposed operation. Anyone using the session can see the three phrases.
[Replay and limits](../log/2026-12-14/1654-pandora-phrase-combinations.md)

## Project shortcut

Try **Draft a project brief for a local notebook that compares two setup reports**.
Or run `python -m pandora brief project "Use Project IT to list available backends"`.
Send the resulting `PROJECT:` message to an agent in this checkout to
[carry out the work](../PROJECT.md). Pandora chat only prepares the text.

## Project IT

Ask **What can this machine run?** in chat or run `python -m pandora it`.
Pandora reports the current process, logical CPU count and the same optional
commands and packages that setup checks. Visibility depends on how you
started Pandora. Chat leaves calculations untested.

Try these in a trusted checkout and environment.

~~~sh
python -m pandora it --probe
python -S -m pandora it --probe
python -m pandora it --probe --json
~~~

Each available backend gets up to 20 seconds in a separate process to
sum the squares of 1 through 4. Python, Node, NumPy and PyTorch on CPU
and CUDA should each return 30. The second launch skips Python site
initialization. Watch which backends disappear while the hardware stays
the same. An unavailable CUDA result means this PyTorch could not offer
CUDA here. A timeout leaves the cause open.

Local tools can call `pandora.it.report(run=True)` or read the JSON
`verified` list. Check individual results in `checks` even when the command
exits successfully. A pass establishes this small operation alone. Measure
the actual board before choosing a backend for speed. Reports omit paths,
hostnames and child diagnostics. Sharing is local and nothing is uploaded.

## Six levels

Ask **How does Pandora work?** Then try **What is missing for Pandora?**
The same English requests work as quoted arguments or with `ask`.
The parser recognizes common requests and falls back to catalog search.
It needs no API key or live model. Unknown wording may need a shorter topic.

~~~sh
python -m pandora "How does Pandora work?"
python -m pandora ask "Compare claim 0, observed 1, noise 0"
python -m pandora "Draft a briefing about the fly"
python -m pandora levels pandora.ask
python -m pandora levels log/show.py
python -m pandora port log organizational "Find the first recorded flight" --text
python -m pandora coverage
python -m pandora coverage --all
~~~

Each operation has a stable name, contract, sources, six ports and a route back
to Pandora. A source path and its alias resolve to the same record.

| Level | What you can inspect or prepare |
|---|---|
| Neural | Shelf metadata and paired weights, or the reviewer's recorded reads |
| Computational | Script or module invocation, circuit, board compiler or source lookup |
| Linguistic | Typed shelf part, prompt, source text or bound description |
| Agentic | Role instructions or an operator brief with limits and a return format |
| Organizational | A workflow, board calls or a route through aim, Pandora and report |
| Pandora | A lookup by name, including Pandora's own commands |

`mapped` means a source exists. `replay` uses previously recorded model outputs.
`adapter` prepares a route, description or handoff. It cannot certify that a
tool works or that a human role and a neural circuit behave alike.
`placeholder` stops at the missing supplier and keeps the contract visible.
New board calls with absent parts appear automatically. Declare a planned
operation without a caller in PLANNED in [registry.py](registry.py).
The neural router remains open. See [learn](#teach-pandora-a-phrase) for
reviewed phrase routing.

The [Pandora part](../agent_shelf/parts/pandora.md) takes an aim and a
record. The [routing board](route.board) feeds its finding to the report
part. The [operator](ROLE.md) checks what the receiver needs. Type
**Prepare an organizational handoff for log: Find the first recorded flight**
in chat to see the bound record. A self-lookup returns a name and stops.
The routing board requires the shelf composer and its three parts.

`levels --json` lists all names. `coverage --all` emits JSON for every
operation and alias. The totals include documentation and source files.
The snapshot covers the catalog, registered roles, planned ports, the
library/parts manifests and selected board, recipe and robot descriptors.
Raw training outputs, arbitrary JSON, hidden directories and local state
are outside this inventory. Changes in the working tree affect the totals.

~~~python
from pandora.catalog import catalog, reply
from pandora.registry import bind
from pandora.levels import levels

entries = catalog()
answer, choices = reply(entries, "How does Pandora work?")
record = levels(entries, "pandora")
packet = bind(entries, "pandora", "agentic", "Explain the route")
~~~

### Einstein inside search

Compare **find fly scripts** with **find tree scripts** and then **show 8**.
The first page reports how many folders contributed and the final k.
The terminal list and both chats use the same ordering. Exact names and
command aliases keep priority. Empty searches and lists of eight or fewer
keep their original order.

[Einstein](einstein.py) gives each parent directory a separate 0.7-radian
fan and spaces matching filenames alphabetically along it at unit radius.
Starting flat, it scans in the original rank order. Within a fan, a choice
must be at least 0.8 units from every earlier selection. If spaces remain,
it increases k by 0.25 and tries the remaining candidates again. Curvature
is −k². Increasing k separates nearby directions. Selected files retain
their original relative order, followed by every other match in order.

The [tree experiment](../einstein/README.md) inspired this rule. The folders,
angles and spacing are design choices. This favors variety across paths.
Alphabetical distance is only a proxy for difference in purpose. Pandora
recomputes the selection per query without learning from past clicks.

### Repeated searches with SteamPunk

For a long session, start `python -m pandora chat --steampunk` or
`python -m pandora ui --steampunk`. Try `find tree scripts`, then
`show 8`. Repeat with `find fly scripts page 2` to see how the same
number follows the current page.

[SteamPunk](steampunk.py) prepares lowercase names and descriptions and
groups entries by kind once per session. Einstein still ranks each set
of matches. Restart the session to pick up new catalog entries.

In a [local replay](../log/2026-12-14/1514-consolidating-pandora-search-evidence.md), preparing the
index raised the median for one search from 1.49 to 1.67 ms. For 96
searches the median fell from 219 to 65 ms, including preparation.
Leave the flag off for one question. Run
`python -B -S -m pandora.steampunk_study` to compare on your checkout.
The timer excludes catalog discovery and measures elapsed time only.

## Terminal

### Follow one operation across levels

Type `levels` in either chat or run `python -m pandora levels`. Choose a
text part such as `levels notice` to see its input and output types and the
board lines that call it. A placeholder means no implementation is linked
here. It makes no claim about what exists elsewhere.

Try `levels check 010` and change the middle bit. In the terminal use
`python -m pandora levels check 010 --json`. In Python use
`pandora.levels.levels(entries, "check", "010")` with the catalog from
`pandora.catalog.catalog()`. The three bits are claim, observation and
distraction. The [binary Reviewer](../agent_shelf/prompt_ops/README.md)
replays recorded reads. Compare both intermediate values with the reference
before trusting agreement on the final action. The full text role also
requires judgment about evidence that these bits cannot represent.

### Project Freud

Type `freud check 010` in chat or run `python -m pandora freud check 010`.
The bits are claim, trace and distraction. Change the distraction to get
`011`. Watch the placed reader go from a reversed pair to an equal pair.
On 010 both the reference and placed reader challenge, despite opposite
signs. On 011 only the reference challenges.

Freud calls the intermediate state of this binary check the **Subconscious**.
The Reviewer builds two scenes and reads u and v. The displayed scores are
recorded logits from `agent_shelf/prompt_ops/smol/raw.json`. Positive means
one. The reference reads the bits directly. The live volume computes u − v
and challenges on either nonzero sign. Model layer activations are unavailable.

Add `--json` in the terminal for the scenes, registers and named volume
slots in execution order. Each tick tests a different reader on the same
case. [Eight saved traces](results/freud-check.json) cover the binary inputs.
To observe an existing call without running an extra check, use this in Python.

~~~python
from pandora.catalog import catalog, reply
from pandora.freud import monitor

entries = catalog()
with monitor() as events:
    answer, choices = reply(entries, "levels check 010")
print(events)
~~~

Only instrumented steps in the current context emit events. The monitor
writes nothing to disk. Run `python -m unittest pandora.test_freud` to
compare ordinary and monitored results on all eight scenes.

### Reflect at each level

Try `mirror check 010` in either chat or `python -m pandora mirror check 010`.
The placed reader swaps the two bits and still challenges. Change the middle
bit to zero and compare again. The ordinary `levels` view includes a short
Mirror summary. Use `mirror notice` to see which links are still missing.

Each operation carries five [Mirror](../mirror/README.md) drafts covering
the part, board calls, role, volume and binary replay, plus a separate
draft per port in `mirror.ports`. Each asks about
emergence, self-similarity, scale and intelligence. A missing link gets a
first search step. Observed matches compare only the supplied replay case.
All broader judgments stay open for review.

For example, run `python -m pandora mirror check 010 --json` or read
`levels(entries, "check", "010")["mirror"]` in Python. Save a single
`levels.replay.card` from that Mirror object as JSON to develop a review.
Add your scoped claim, reasons and current notebook findings before using
`python -m mirror.review path/to/card.json`. Pandora only inspects the
mapping and recorded reads. Its exit code reports command success.

### Project Ego

How much would you spend to catch one mistake? In either chat, try
`ego check 011 2`, then `ego check 011 3`. In a terminal use
`python -m pandora ego check 011 3 --json`. Both readers agree.
The second price makes it worth consulting the reference. Both are wrong.

Ego counts one unit per focused review of one site. Review when the chance
of a detectable error times the cost of missing it exceeds one. Defer ties.
The default miss costs two checks. A deferral leaves the question open.
Explicit `mirror` and `levels` requests still show their full evidence.

* **Replay** uses the two recorded readers. A disagreement implies at least
  one differs from the deterministic reference. Agreement still hid errors
  on 2 of 5 agreeing examples. Ego runs the reference only when selected.
* **Volume** compares the two actions with a separate comparator using
  the same reads. A disagreement points to this join. Agreement settles
  only these outputs. A deeper volume inspection is a recommendation.
* **Other sites** need your estimate. Try `ego notice board 4 0.5` for a
  50% chance of catching a mistake worth four checks. Use any Mirror level
  or catalog port. Omit the probability to see the open question. Missing
  sources stay open even at high prices. These checks are suggestions.

Run `python -B -S -m pandora.ego_study` for the
[eight-scene comparison](../log/2026-12-14/1230-project-ego-prices-selective-mirror-review.md).
The fractions come from those same cases. Recalibrate when readers or
inputs change. This handwritten policy prices attention assuming existing
screening signals. Generating both reads and running the volume still
cost work. There is no measured saving in time, money or tokens.

### Run a tool

~~~sh
python -m pandora --help
python -m pandora doctor
python -m pandora list --kind module
python -m pandora list fly --kind script --json
python -m pandora show queue
python -m pandora run queue list
python -m pandora run log
python -m pandora run log/show.py 2026-12-08
~~~

When the relevant tools are present, try these from the same directory.

~~~sh
python -m pandora run volumes --help
python -m pandora run architect observe
python -m pandora run director survey creepy-crawlers
python -m pandora run agent_shelf/play.board
python -m pandora list --kind workflow
python -m pandora brief SPAWN "Study this trace locally"
~~~

**Run only trusted code.** `run` launches a child in the repository root with your permissions, forwards trailing arguments and returns the child's exit code. It can write files or affect hardware just as a direct invocation can. Python uses the current interpreter. JavaScript uses Node, shell scripts use Bash and PowerShell scripts use pwsh or Windows PowerShell. A board goes through the shelf composer. Install only the dependencies needed by the selected tool in its own environment. The main [setup notes](../CLAUDE.md) and [training dependencies](../requirements.txt) cover common experiments.

Discovery includes libraries, browser scripts and tests. A path in the index means the file exists. Some need a browser, a particular working directory, models or dependencies. Use `show` to see the argument vector and the first 1,800 characters. Prefer the module name for a package containing __main__.py. Guides, prompt files, diagrams and HTML are for inspection.

## Agent handoff

`brief` prints the owner shortcut. To actually start a configured agent that reads stdin, supply its command explicitly as the final option. For example, with a compatible local Codex CLI, the following sends the request to that agent.

~~~sh
python -m pandora brief NEWS "Summarize the fly notes" --agent codex exec -
~~~

The agent must load [AGENTS.md](../AGENTS.md) and the selected guide. Review them before sending a request. The agent's own permissions, network use and costs apply. **RESEARCH can push a branch by default.** Pandora checks for guide files and passes the brief through stdin. It cannot enforce the agent's behavior. No external agent is required to preview a brief.

## Maintain and verify

~~~sh
python -B -S -m unittest -v pandora.test_pandora pandora.test_migration
python -m pandora doctor --release
~~~

Normal doctor checks the log reader and agent instructions, and reports optional capabilities. Release mode requires Git. It exits 1 if a workflow guide is missing or indexed source files differ from local HEAD. Review `only_local` and `changed_or_deleted` before distributing. This check covers the catalog, excluding hidden paths, local state and environments. It cannot verify the remote, model weights, transitive dependencies or the behavior of each experiment. A clean clone still needs a smoke test. CI runs the core tests on Windows and Linux.

[The catalog](catalog.py) uses Git tracked and non-ignored untracked paths, with a directory walk for archives. Add an alias in TOOLS, a workflow in FLOWS, or a file type in KINDS and its launcher in Entry.command. The CLI and both chats share this catalog. Keep execution in the terminal and add a regression check in [test_pandora.py](test_pandora.py).

## Light and movement

Open /light on the Pandora viewer. Compare a roll with **Make the lamp
mimic this move**. Change the floor, block the roll or try an out-and-back
path. With the first want enabled, the browser remembers a separate
forecast for each action in each investigation across reloads. **Forget
this room** clears the current investigation. Reset restores the controls.
The chart keeps the original predictor frozen. The
discovery record and compiled models survive a restart. No robot is
contacted by this experiment.

Run from the root with a fresh output directory and saved T1 light traces.

```text
python -m pandora grow "Create a plan for Pandora to discover for herself how T1’s movements affect the light he senses." --out spawn/local/t1-light-2 --reference
python -m pandora verify spawn/local/t1-light-2
node pandora/light_audit.mjs spawn/local/t1-light-2
python -m unittest pandora.test_light_lab
```

The audit compares a second movement with a repeated lamp sequence and
an adaptive lamp. Its two hypotheses and comparison rule are experimental
controls. Only the independent grow run feeds the local needs record.

## Exploration as the first want

Use **Explore 12 trials** at /light. Try switching the lamp to the other
side. Expand **How Pandora chooses** to inspect the last 24 decisions.
The stored forecasts are local to the browser and viewer address.

```text
python -m pandora grow "I think exploration should be the first want" --out spawn/local/first-want-2 --reference
python -m pandora verify spawn/local/first-want-2 --goal "I think exploration should be the first want"
python -m unittest pandora.test_first_want
```

Use a fresh directory. The local hive selects a first action and adaptation
rate using stored BOLT summaries. The experiment supplies the action menu,
per-action exponential forecasts and observation windows. For two forecasts
made before the same trial, divide each RMS error by one plus their sum,
then smooth each with equal weight on the last estimate and new value.
The first gene subtracts the recent error from the older error. The choice
circuit adds a sampling allowance of 1/(1+visits). Unseen actions get
priority and the hive breaks the opening tie. Only virtual rolls use the
colony and field relay table. The original BOLT controller remains separate.

The CLI stores complete episodes and checks a halfway restart in another
process. Persistent high errors with little progress open a local need.
The browser uses the reviewed plan and its own working memory. It never
writes physical commands or changes the CLI evidence.


## From research files to a toy or recorded lab

### Give the hive numerical methods

Run these commands from the repository root to list the shelf, let
local Qwen choose a method, or repeat the calculation offline.

    python -m pandora methods
    python -m pandora methods --ask "Fit a straight line" --rows '[[0,1],[1,3],[2,5]]'
    python -m pandora methods --method line --rows '[[0,1],[1,3],[2,5]]'

Each row ends in the measured output. The example gives slope 2,
intercept 1 and zero maximum residual. Use up to 4096 equal-width
rows of finite numbers with magnitude at most 1e50. Measurements
use double precision. Column and row indices start at zero.

| Method | Row | Measurement |
| --- | --- | --- |
| difference | expected, observed | First exact mismatch, mean and maximum absolute error |
| line | x, y | Least squares fit, unidentified if x never changes |
| sensitivity | one to three inputs, output | Largest output span per input at fixed other inputs, null without a pair |
| remainder | dividend, nonzero divisor, output | Error counts before and after sign correction |
| branches | three inputs, output | All matching orders of condition, true value and false value |
| rmse | expected, observed | Root mean square error |
| bias | expected, observed | Mean signed error, observed minus expected |
| spread | expected, observed | Population standard deviation of signed errors |

To add a fixed method, write a pure function in the [shelf](../library/methods/__init__.py),
register its accepted input counts in METHODS and add positive and
negative examples to [the tests](test_methods.py). Its docstring is
the description the hive sees. Only registered names with compatible
widths are offered. The model sees up to five sample rows for selection.
Python runs the chosen method on all rows.

During live or standalone compiler growth, each missing supported rule
gets one measurement on training examples. For a unary rule the input
and output form a pair. A selected missing metric can itself grow here.
Its verified recipe is saved independently of the compiler rule. Pandora prints the result
and sends it to the hive before asking which family to search first.
The independent checks still decide admission. Cached compiler rules
skip both model calls. No method is called by the running creature.

### Grow a numerical method

    python -m pandora methods --grow
    python -m pandora methods --ask "Measure root mean square error" --grow --rows '[[2,-1],[1,5]]'
    python -m pandora methods --method bias --grow --rows '[[2,-1],[1,5]]'
    python -m pandora methods --method spread --rows '[[2,-1],[1,5]]'
    python -m pandora methods --verify

The first command lists supported targets including missing ones.
With --grow a missing target prompts the local hive for four instructions.
Pandora starts with signed errors, optionally centers them, transforms
each value, reduces the sequence and optionally takes a square root.
The proposed recipe goes first. On a miss Pandora searches the 36
combinations. Three examples identify one recipe per current target.
It must pass 27 replay cases, the grown laws and the supplied rows before writing
a [method genome](../library/methods/genomes). No trace data is saved.

The checkout includes three grown recipes. Calling by name replays
them offline, even with --grow. Use --verify to replay all saved
methods. To repeat cold growth without touching this shelf, run the
[temporary shelf tests](test_method_genome.py) or use the procedure in
the [log](../log/2026-12-17/0849-method-genome.md).

Each row is one equally weighted scalar pair. For errors -3 and 4,
RMSE is about 3.536, bias is 0.5 and spread is 3.5. Inputs outside
the supported metrics need an independent reference, description
and checks in the [interpreter](../library/methods/genome.py).
A goal alone cannot establish what an unknown metric should compute.

### Grow a verification genome

    python -m pandora methods --laws
    python -m pandora methods --verify --grow

The first command replays the shelf offline and shows predictions and
accepted laws. The second grows missing verifiers for existing recipes.
The same step runs inside method growth, including a request from the
compiler. A damaged verifier stops replay. A missing verifier needs
--grow. A successful verifier can be reused across recipes for the
same metric. The five fixed tools have their own unit tests.

A law connects a change in the input to a prediction about the answer.
For example, exchange the two columns in every row. Bias must change
sign. Spread and RMSE must stay the same. Add 3 to observed values
alone and bias increases by 3. Spread stays fixed. No available rule
predicts RMSE under that change.

The hive proposes a law and sees three before-and-after measurements
if it misses. Pandora searches six changes and four possible effects
against trusted math, then checks the surviving laws on separate
traces. The [auditor](../library/methods/verification.py) requires
complete coverage of the discovered relations and rejection of four
faulty calculators. The method under test must satisfy the laws too.
The references, input transformations, fault controls and tolerance
are supplied code. These checks cover finite paired scalar examples.

See the [saved verifiers](../library/methods/genomes/verification)
and [cold run and controls](../log/2026-12-17/0900-verification-genome.md).

### Grow an adversary genome

    python -m pandora methods --adversaries --grow
    python -m pandora methods --adversaries

The first command asks the local hive for a fault and probe when a
metric lacks a saved adversary. The second replays the shelf offline.
Each entry records the proposed pair and four checked challenges.
Read a challenge as [fault parameter, probe, probe parameter].

| Fault | Parameter | Probe | Action |
| --- | --- | --- | --- |
| truncate | rows kept from start | stretch | Repeat each pair N times |
| clip | cap both readings at 2^k | shift | Add 2^N to both columns |
| unique | 0 means keep first occurrence | echo | Repeat the first reading N extra times |
| trim | remove one repeated endpoint | loop | Append the first N readings |

Pandora first checks that the faulty calculator passes the earlier
examples and laws. It then searches for a change that exposes an
error on each of three traces. All four probe types must be present.
On three separate traces, trusted math must reject the fault and
agree with the candidate method. Every method replay repeats the
checks. A missing adversary can grow inside verifier growth. An
altered challenge fails replay. The injected faults only run inside
the numerical tests. The original source and user rows stay untouched.

The [search](../library/methods/adversary.py) has a bounded menu of
faults and trace changes. See the [saved challenges](../library/methods/genomes/adversaries)
and [experiment](../log/2026-12-17/0907-adversary-genome.md) for what
escaped the first search and how to repeat it.

### Grow the trace primitives

    python -m pandora methods --primitives --grow
    python -m pandora methods --primitives

The first command fills gaps in the [primitive shelf](../library/methods/primitives)
using the local hive. The second checks every saved primitive offline.
Adversary growth also fills a missing primitive automatically. The eight
programs are shared by all metrics. Each is verified independently and
saved once. Missing or damaged files stop offline replay.

The hive proposes a join, a copy count and a change to the values.
Pandora searches row selectors for that proposal before trying other
combinations. A selector keeps or drops rows satisfying up to three
conditions on position, membership in the first k rows, previous
occurrence and equality with the first row. The interpreter checks
those conditions against the original trace. It emits one or k copies,
optionally adds or caps at 2^k, then returns that output alone, before
the original or after it.

For example, echo selects the first pair and prepends k copies. Loop
appends the first k pairs. A repeated pair in the middle survives trim
and disappears under unique. The [primitive search](../library/methods/primitive.py)
uses the previous implementations only to label and verify examples.
The programs execute the faults and probes during adversary search.
Parameter choices stay within the original grids. Input traces contain
numeric pairs. The small instruction set and trusted original behavior
are supplied code. See the [experiment](../log/2026-12-17/0914-primitive-genome.md).

### Grow the trace instruction set

    python -m pandora methods --instructions --grow
    python -m pandora methods --instructions

The first command grows a missing instruction set after checking the
primitive shelf. The second audits it offline. Read proposal_loses to
see which operations the hive's proposed deletion would break. Each
entry under ablations lists what breaks when that instruction is
removed from the selected language. Here, removing append loses loop.
Removing prepend loses echo.

The [search](../library/methods/instructions.py) enumerates 918 programs
per operation. It combines the sets of names used by successful programs,
minimizing distinct names first and total program length second. Search
includes an input of length k+1 at every strength to expose false prefixes.
A separate replay compares selected programs with the original references.

The [saved instruction set](../library/methods/primitives/instructions/trace.json)
uses 15 of 16 names. The three programs that used all now drop any row
that is both first and previously seen. No such row exists. This costs
six extra tokens overall and requires tracking seen rows. The minimum
applies to the supplied grammar and eight tasks. The search holds the interpreter
and instruction meanings fixed while comparing vocabularies.

The adversary validates the source shelf and runs the reduced programs.
New primitive searches respect the saved vocabulary. The original source
programs stay available via --primitives. See the [experiment and cold
replay](../log/2026-12-17/1022-instruction-genome.md).

### Grow the trace interpreter

    python -m pandora methods --interpreter --grow
    python -m pandora methods --interpreter

The first command fills a missing [interpreter genome](../library/methods/interpreters/trace.json).
The second checks it offline. Existing programs use it during primitive
growth, instruction search, verification and adversary replay. A missing
file stops offline execution. A corrupt file fails even with --grow.

The hive translates a description of the intended behavior into a
traversal direction, memory policy and way of combining conditions.
Pandora tries that policy first. It compares candidate rules with the
[previous interpreter](../library/methods/primitive.py) on three training
traces. It identifies how to join buffers, copy rows and change values,
then searches register comparisons for the five filter conditions.

Try reading the seen test. A pair's origin is its earliest input position.
If origin is less than the current position, the pair has appeared before.
With two identical rows, keep seen returns the second one. A machine
that remembers only accepted rows returns nothing. That faulty machine
still passed the eight deployed programs on their replay examples.

The [runtime](../library/methods/interpreter.py) checks the schema and
compares the outputs of 918 programs on three separate traces with a
fixed digest from the previous interpreter. It only needs the teacher
during growth. Python supplies the loop, register storage, available choices and
reference digest. The substrate below supplies the scalar circuits. These are finite checks for paired
traces. See the [experiment](../log/2026-12-17/1058-interpreter-genome.md)
for a disposable cold run and the offline controls.

### Grow the scalar substrate

    python -m pandora methods --substrate --grow
    python -m pandora methods --substrate

The first command fills a missing [substrate genome](../library/methods/substrates/trace.json).
The second reconstructs and checks it offline. Growth can also start
inside interpreter training or method replay with --grow. A missing
substrate stops offline execution. A modified circuit fails replay.

The hive proposes a gate to omit. Pandora checks all 256 subsets of
eight gate types. It ranks solutions by distinct gate types, then by
total gates in seven expression trees. The proposal breaks remaining
ties. See proposal_loses for what breaks when removing the suggestion
from the full menu. Each ablations entry tests a further deletion from
the selected basis.

In this [scalar grammar](../library/methods/substrate.py), comparisons
read two finite ordered inputs. Boolean gates can compose until there
are no shorter truth tables. Numeric results may add the two inputs,
take their minimum or choose an input using a comparison circuit.
The Boolean constants and input wires are free. The search found 38
working subsets. Only add, less and select suffice with three gate
types. For example, to keep the first reading on a tie, choose b when
b is less than a and choose a otherwise. Equality means neither
reading is less than the other.

The interpreter now uses the circuits for register tests, predicate
logic, memory updates, offsets and caps. Repeated addition doubles a
unit to compute powers of two. Python still supplies iteration,
storage, indexing, numeric representations and the gate operations.
The [experiment](../log/2026-12-17/1107-substrate-genome.md) compares
the old executor with the grown one and measures the cost tradeoff.

### Let Chomsky read the trace programs

Run the [trace bench](../library/methods/chomsky_trace.py) with a
trusted local checkout of the Chomsky school. This command runs the
school's Python and Node code in a separate process. The example uses
a sibling checkout of codex/cajal-school-1217 at 35000a9a. Omit
--school when both components are present in the same checkout.

    python -m library.methods.chomsky_trace --school ../cc-cajal16

The [grammar](../library/methods/chomsky_trace.json) fits Chomsky's
16 productions. It represents replace, prepend and append with one
token kind called join. Keep the original word at that token position.
For input rows A and B, try keep first join once copy. Choosing replace
returns A, prepend returns A A B, and append returns A B A. The parse
tree alone cannot distinguish the three.

This offline bench trains one custom pupil per seed and checks trees
and rejection positions against the formal grammar. A supplied decoder
uses the leaves to recover the original words, checks the order of the
conditions and sends valid programs to the grown trace interpreter.
No live hive messages or creature decisions pass through this bench.
See the [three-seed comparison](../log/2026-12-17/1123-chomsky-traces.md).

### How much of the join must travel?

    python -m library.methods.trace_flow
    python -m library.methods.trace_flow --school ../cc-cajal16

The first command enumerates the language. The second runs Chomsky's
three-seed exam in a trusted checkout and uses the decoded programs.
Both run the [offline transfer experiment](../library/methods/trace_flow.py).
No messages go to a live hive.

Let A have error 7 and B have error 2. A A B and A B A both have three
readings, total error 16 and squared error sum 102. Those three numbers
suffice for bias, RMSE and population spread. For a concatenation,
add the summaries of its two blocks. This is a homomorphism. It only
applies after each block has been produced. Filtering two chunks for
the first occurrence of a value may give a different result from
filtering their concatenation.

Ask for the final error as well. A A B ends in 2 and A B A ends in 7.
To compose this richer summary, keep the last error of the right block
unless it is empty. The receiver groups candidate join words by the
answer it needs. It asks a membership question only when alternatives
give different answers. The sender must retain the original word if
a later question could require refinement.

The receiver already has the block summaries and join definitions.
The [measurements](../log/2026-12-17/1155-join-abstraction.md) count
only binary replies about the join, excluding the questions, shared
context, trace summaries and transport costs.

### Grow missing compiler rules

The live Python route can now grow a [compiler genome](../library/compiler/README.md)
when it reaches an unfamiliar scalar operation. Try the [funnel toy](../docs/pulse-volumes-leaky-funnel-probe/index.html).
A pulse lowers the pole from 1 to 0.9. Its effect lasts after the input
returns to 1. Run these commands to rebuild the toy and replay the shelf.

    python -m pandora toy volumes/leaky_funnel_probe.py --entry lead_trace --grow --live
    python -m pandora compiler

The hive prioritizes an expression family. A checked search compares
candidate JavaScript with Python or NumPy before saving a rule. Existing
rules replay offline with Node and the corresponding numeric references.
Growth needs a supported numeric oracle. Unsupported structures and
unknown calls stop with a diagnostic. Saved rebuilds never ask the hive
to invent a missing rule.

### Grow the adapter from Python research

Give Pandora the source file itself. No recipe, renderer, adapter,
manifest or README is needed for these steps.

```sh
python -m pandora toy sphero/rocking.py --grow --live
python -m pandora toy volumes/capacitor_probe.py --grow --live
python -m pandora toy sphero/rocking.py --check
```

Open [the rolling shell](../docs/pulse-sphero-rocking/index.html) or
[the capacitor](../docs/pulse-volumes-capacitor-probe/index.html). Tap to
apply a unit pulse. Change the length, step or restart. Under **Try another
connection**, pick another tested input and output or switch DaVinci styles.
Saving downloads the current toy genome. Put it beside the research genome
in the matching research-toys folder and run the original command without
--grow --live to rebuild offline. No hardware connects to these pages.

A folder with one discoverable Python step works too. Choose the file for
a folder with several candidates. The usual names are advance, step, tick,
update, evolve and transition. For other names or multiple steps use
`--entry name` or `--entry Class.method` with the growth command.

1. Pandora reads the syntax without importing the module. Mendel lowers
   numeric assignments and returns into a browser step. The [research
   genome](../research-toys/pulse-sphero-rocking/research.genome.json)
   records the source digest, function, fields, equations and feedback.
   The original file stays untouched.
2. Node tries each input at zero and with a unit pulse for 18 of 72 ticks.
   A route needs finite values, exact restart, a first-state change and
   an output difference after release. If no pair passes, a second trial
   dips each input 10% below its supplied default for the same duration.
   A missing route does not establish that the experiment has no effect.
3. The local hive selects a tested pair and drawing style from a bounded
   menu (first 24 pairs). Pandora saves the [toy genome](../research-toys/pulse-sphero-rocking/toy.genome.json)
   and builds the recipe, generated adapter, player, journal and page.
   The same numeric player draws a trace for each simulation. No model
   runs during play or a saved rebuild.

To test a different hypothesis edit **initial**, **defaults** or
**feedback** in research.genome.json. Feedback contains zero-based output
indices, one for each state slot. Rebuild without flags to retest the ports.
The selected input is driven by the toy. Other inputs take their literal
Python defaults or 1. The source supplies the equations on every build.
Editing generated JavaScript in the genome cannot change the computation.
--check makes no writes. Changing the source requires fresh growth, which
resets manual edits. Review the exposed names, constants and measurements
before sharing a page.

The compiler supports a subset of Python. It assumes the first argument
holds state, unpacked or indexed for vectors, and that the first returned
values feed back. Separate state arguments work when the corresponding
return names match. Plain classes may keep numeric fields initialized
by literals in __init__ and change them in a step. Supported expressions
include arithmetic, simple comparisons, conditional expressions and a
small set of scalar math and NumPy operations. Browser numbers are doubles.
Assertions of equality allow an absolute error of 1e-9. Inferred state
and units need review. An imported helper, training loop, tensor operation,
external engine or a results table alone cannot supply a transition in this
grammar. Add reusable operations to [the compiler](../mendel/research.py)
as needed. Unsupported constructs stop the build.

Run `python -m unittest pandora.test_research_toy` for source comparisons
and `python research-toys/check_pages.py` for Chrome and Playwright checks.
Growth needs Node and the installed local hive. Rebuild needs Node.

### Grow a live simulation with DaVinci

```sh
python -m pandora toy chorus-criticality --grow --live
python -m pandora toy chorus-criticality --check
```

Open [Wake the lantern](../docs/play-chorus-criticality/index.html) directly
in a browser. Pause, restart and choose **Tap left** with Quiet and strength
6. Step five more times. The pulse reaches the scoring threshold on tick
six. Restart with strength 1 or a Loud background and try the same spot.
A tap starts a new measurement in the current cloud. Restart restores
the seeded initial state and keeps your controls.

A clean research folder needs README.md, request.json from pandora/chorus.py
with a chorus-v1 card and best.json with measured centre and spread per arm.
Use a separate folder for a recorded recipe. The first live adapter accepts
a four-harmonic graph of 16 to 4,000 points with up to 64 neighbours.
It supports only measured arms with a browser implementation in the
[Chorus solver](../docs/volume/chorus.mjs). No research-folder code runs.

Pandora asks the installed local hive for one supported material and an ink
or faceted view. [Mendel](../mendel/live_toy.py) validates those choices
and grows the graph using the source seed. The adapter supplies the lantern,
tap, score and clock. The solver supplies the evolving point states. The
seeded background uses new bits and noise. The measurement copy receives
the same background without the tap. It never feeds back into the cloud.
DaVinci draws both views. The browser runs offline with no model or hardware.

**Save toy genome** keeps your drawing choice. Put the saved file in the
research folder as toy.genome.json and run `python -m pandora toy chorus-criticality`
to rebuild without the hive. Edit threshold (0.001 to 1) or window (2 to
200 ticks) to change the challenge. Source changes require fresh growth.
The Python route above can grow adapters for other numeric simulations.

```sh
python -m unittest pandora.test_toy
node volumes/check_chorus.mjs
node chorus-criticality/check_live.cjs
python chorus-criticality/check_toy.py
```

Growth and rebuild require NumPy. The last check uses Playwright and
Chrome. The browser needs only the local site files.

### Grow a recorded toy genome

Start with a research folder inside the repository, a public README.md
and a public JSON table. The first command uses the installed local hive.
The next two work with the hive disconnected.

```sh
python -m pandora toy chorus-levels --grow
python -m pandora toy chorus-levels --check
python -m pandora toy chorus-levels
```

Open [the resulting lab](../docs/lab-chorus-levels/index.html). Move the
slider and switch groups. Open **Try a drawing gene** and switch to beads.
The individual readings appear and the mean stays fixed. **Save genome**
downloads a copy. Replace the research folder's toy.genome.json with that
copy and run the third command to keep the new drawing. You can also edit
`first` to open on another listed measure. A fresh --grow asks the hive
again and replaces those choices.

- **Pandora** discovers the table, ignoring request.json and generated
  files. Use `--grow --source levels.json` to select among multiple
  tables. It sends a notes excerpt and field choices to the local hive.
  The hive picks an opening measure and either stems or beads. Its answer
  must match the grammar. Model failure stops growth before any writes.
- **Mendel** validates the [display genome](../chorus-levels/toy.genome.json)
  and generates toy.json and toy.js from a fixed grammar. The heading
  supplies the title. A shared renderer template supplies the drawing
  operations. The hive supplies no executable code or numbers. Source and
  notes hashes use UTF-8 with normalized line endings. Changed research
  requires a fresh --grow. Edit the genome or generator rather than its
  generated products.
- **The site builder** adds a recorded lab, registry entry, navigation,
  landing card and journal note. Inspect the inferred fields, groupings,
  averages and copy before publishing. The page embeds group names and
  all plotted values. All matching rows count equally, including repeats.
  Other dimensions can be pooled together. This is a view of observations,
  with no causal or live creature claim.

Version 1 accepts 2–10,000 records in a JSON array, a rows object or an
array of runs each containing rows. It flattens nested objects, ignores
vectors and uses shared numeric fields. The smallest varying numeric
column with at most 16 settings supplies the axis if another measure
exists. Otherwise up to 16 rows can be indexed directly. The first short
text column with 2–7 distinct values groups rows. At most eight measures
are shown. Provide a smaller public export for other shapes. For a custom visualization or another live engine use the manual route below.

Run `python chorus-levels/check_toy.py` with Chrome and Playwright for
the raw-data comparison, gene flip, download and browser checks.

### Hand-authored recipes and live engines

Run from the root of a clean branch. Start with a research folder containing
a public README.md and a small public JSON export. The optional local hive can
suggest copy from the first 1,800 characters of the notes, even before you
write a recipe. With a recipe it also sees the proposed controls and copy.
It needs the local hive installation in this checkout and prints advice only.

```sh
python -m pandora toy chorus-pack --hive
python -m pandora toy chorus-pack
python -m pandora toy chorus-pack --check
```

1. Copy [toy.json](../chorus-pack/toy.json) to your folder. Choose a new
   slug, an existing schematic stem from docs/style/cards, a level
   (volume, parts, creatures or method) and a date. Use kind **lab** for
   recorded comparisons and **toy** for a running experiment. Review every
   claim against the notes. Point source and notes at files inside the
   folder. **The entire source JSON goes into the page.** Export only
   public fields. The notes and data links target main after integration.
2. Supply a trusted [toy.js](../chorus-pack/toy.js) for the data shape.
   The shared shell calls `window.mountToy({canvas, pen, data, result})`
   once. Return a function taking the latest control values keyed by id.
   It runs on load and on each change. Use integer values for buttons
   (first selected) or min, max and initial for a slider. Draw with the
   Pyro pen and set result.value for a text readout. A live renderer
   should start its engine once and pass changes to the next tick.
3. Build with your folder in place of chorus-pack. Pandora owns the
   generated index.html and toy.js, registry entry, card placement and
   marked journal paragraph. Keep the folder and slug stable. Edit the
   sources and rebuild. The check command compares all six outputs without
   writing and runs the site check on a match. Review the diff before
   committing. A failed site check leaves the edits available for repair.
4. Open docs/stream-memory/index.html for the example. With Python
   Playwright and Chrome installed, run `python chorus-pack/check_toy.py`.
   Adapt its assertions to your own gesture and expected result.
   Run `python -m unittest pandora.test_toy` for generator regressions.

Saved recipes and genomes rebuild and play without a model. The command builds local
files only. It does not publish the site.
