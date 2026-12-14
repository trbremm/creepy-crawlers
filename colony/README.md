# Colony · the socket that asked for help

Continue to [Colony II](SECOND.md) · [Play the experimenter](../docs/colony/questions.html)

[Play](../docs/colony/index.html) · [Change the odds](../docs/colony/lab.html) · [Scope and open questions](PROGRAM.md) · [Prediction](../log/2026-12-14/0947-prediction-colony-first-socket.md) · [Result and addresses](../log/2026-12-14/0955-colony-when-a-request-becomes-a-part.md)

Try 000. Add a false offer, then a flipper. Pause and step. On input 0 both neighbours send 1. On input 1 only one sends 0. Compile the bond, cut it, regrow, expand and join the larger colony. Change a bit or the message price. The woodcut shows a replay of the current experiment. Each control runs the engine again. The local view filters the event stream. The experimenter still controls the environment.

## Reproduce

From the repository root, with Python 3 and Node 22, run

```
python -m colony.study
python -m colony.neighbours
python -X utf8 colony/check_page.py
python docs/tools/site.py check
python research.py check
```

The first regenerates [the evidence](evidence.json) and [the portable tree](community.json). The optional second uses three Git objects pinned in [neighbours.py](neighbours.py) and [bridge.py](bridge.py) and regenerates [exchange.json](exchange.json) in temporary local sessions. A shallow clone may lack them. No network, model, credentials, project daemon or external answer cache needed. Page checks use Playwright and installed Chrome. Direct file opening works.

A consumer can use the detached part with no live population.

```python
import json
from pathlib import Path
from colony.study import port
from colony.consumer import check

ask = port(json.loads(Path("colony/community.json").read_text()))
assert check(ask)
```

### What is inherited

[The shared engine](../docs/colony/colony.js) interprets ordered gate trees. A leaf names a pin. A call contains the truth word followed by children, most significant bit first. For example, 10 maps 0 to 1 and 1 to 0. The portable tree is an inline spelling of a basis shelf plus a cell. [compile_tree](study.py) interns each word as a gate, checks bounds and calls [compile_bit → network](../basis/language.py) and volumes.engine.Compiler. A new Runner evaluates the result. The browser uses its own finite interpreter. Compile there saves a copy of the already grafted tree. The Python replay compiles that representation to the volume schedule.

The inherited anatomy in evidence.anatomy specifies the source tree, receiver table, comparison gate and ordered trials. The join is an ordinary substitution of children. The saved child contains the actual computation, including its provider. It has no address book, developmental policy, examples or answers. Ancestry and intervention history are separate. No body vocabulary added to genome/words.json. The existing finite grammar cannot itself state a priced asynchronous session, who may export a body, or when to search again. Runtime records and host code supply these distinctions. A unified genome for all developmental decisions remains open.

### Operations and limits

| Surface | Supplied operation | Evidence and replacement test |
|---|---|---|
| A and B | XOR reports a difference, OR accepts an override. Each sees two pins. | individuals enumerates all pin assignments with repetitions. Best resident 6/8. |
| Need | A comparison gate receives the actual consequence and world target. The socket receives its verdict. | trials.blindJudge forces acceptance and prevents recruitment. Learn a diagnostic without access to the target to retire this scaffold. |
| Request and selection | The host supplies a candidate sequence and challenge contexts. The socket tests opaque responses, never a preferred ID. | trials.masked versus full. Replace supplied probes by selecting a discriminating case under equal calls. |
| Remember and repair | Store one ID, retry once, decline on absence or re-search on visible mismatch. | warm, stale, maskedStale, removed, repair. No protection against a change hidden by override. |
| Compile and expose | Trusted exporter accesses the selected genome after binding. The compiler lowers the witnessed tree. | boards.child, shuffled, cut, restored, double. A black box with no export permission would require separate reconstruction. |
| Reuse | A fresh builder wrote [ticket admission](consumer.py) given only the three-bit port. | consumer_rejected catches 000. second.nested reuses the whole child in the same selection loop. |
| New member | Two failed requests on another task precede a host enumeration of the four unary tables. | second.gap1, gap2, postWithdrawal. Automate gap specification before claiming independent acquisition. |

The local session declares width, evaluate operation, tick limit, cost and budget, exposes offers, and accepts only bit vectors. One synchronous attempt costs one tick including a decline. Default 32 ticks and 32 price units per turn, at most 24 candidates and eight probes per candidate, depth eight, gate arity at most three. Replies may decline or express uncertainty. Epoch and tick invalidate obsolete responses. Reset renews a turn and close is terminal. See trials.cjs and evidence.session. These are bounded trusted simulations. Requests and gate schedules are different units. Calls exclude the host's scans, feedback, copying and compilation.

### What changed the answer

* Read boards in binary input order. The direct wire gave 4/8, one inversion 8/8, two 4/8. Shuffling y and z alone gave 6/8 at the same 12 steps. Changing the source to equivalence on the original wire also gave 8/8. Combining both fixes lost four again (adapt). Specialization was provided. More change was harmful.
* orders counts correct complete organizations, one discovery at 000 for each of 120 permutations. In the fixed lineup cold selection costs seven calls and a warm address one. Six calls are insufficient. The lab instead scores live outputs and spends per turn. Central flat evaluation takes nine scheduled operations, the compiled community twelve. Under a nine-step cap only the flat version fits. Price and hard admission differ, as in [the allocation atlas](../cambrian/atlas.md) and [the project shelf](../basis/atlas.md). No measured conversion from compilation time to calls, so no investment break-even claim.
* graduation scores four contexts with x=1 withheld during selection. Zero used local residents, assisted used a deterministic exportable inverter, dependent lost that provider and retained only the original wire, inherited received the assisted tree and control had one local inverter. Equal ceilings, different actual calls. The inherited before score already includes the gift. During development observed is the triggering answer, not a held-out score. After separation the four retained populations scored 4/4 versus 2/4. The wire values themselves were familiar. This is a small execution test.
* The larger task computes ((x XOR w) equals y) OR z OR v. The live provider needs eight interventions plus a real call, with one extra call to reject a decoy. Nine units failed. The compiled result costs 21 steps. After withdrawal the other group computes (x differs from w) AND v. It supplies the first signal to the equality group, then q overrides. paired is 64/64. At the same 27 steps replacing one inverter with identity gives 48/64 or 56/64 depending on which group changes. Both mattered. The outer slot and its probes were engineered. The local rule recurred, the anatomy did not arise spontaneously.
* Milestones 0–4 and 6–9 have bounded examples at these addresses. Level 5 has inherited complementarity only. Level 10 remains open. Selection continued after withdrawal within the scripted shelf. Neither general teaching, independent construction nor a self-chosen next need was demonstrated.

### External boundary

Symbiont's published A–D host CLI accepts a pair write followed by target and private inversion reads. Only A was exercised. A write of 10, read at the source bit with private inversion zero, implements this translator. The bridge uses only decision and step count. Eight cold consumer cases passed, 24 reported steps per read. The supplying information came from our write. This is a consumer substitution after independent development. There is no general provider installation port here. Colony's offer, price, budget, epoch and three-input extensions are provisional. A single target bit cannot address eight arbitrary entries. No private Symbiont code was read or used to design the engine. A README boundary search exposed adjacent method descriptions to the manager before prediction, so only the fresh readers were fully blind.

Dreamwalker's infer takes word, one-based t, x and y. evidence.dreamwalker contains the two actual local reply streams. The reader kept four possible one-beat tables for M and two for K. A global observer can follow evidence.observer by case and event index, including price, tick and the two higher organizations. The provider does not receive this record. Scavenger's teacher trial used the matrix in evidence.scavenger and cold outputs from the compiled child. One query at row 2 (010) retained candidates 2 and 3. No behavioral query here could separate the flat board from the child. These exchanges give observation and comparison only, with no automatic installation authority.

### Handoff

The blind packet recovered five of ten focused clauses. It did not explicitly recover genome preservation as a shelf part, anonymous choice, independent consumer, observatory or matched assistance comparison. Their addresses are in the result table. The wider program remains in PROGRAM.md. Card tools are unchanged copies from 37ecc159 on base 114be3f9. The focused run used the newer procedure in place of the old separate treasury role.

Next card, from the project root

```
python research.py start "Can the socket choose the revealing probe itself? Keep the provider names hidden. Hold the call budget fixed. Include a world where the override masks every trial." --by codex:colony-next
```

Debt cue for the next investigator: whenever a constant passes, ask which downstream input could have hidden the difference. Freeze the candidates and reverse the override before adding more memory.
