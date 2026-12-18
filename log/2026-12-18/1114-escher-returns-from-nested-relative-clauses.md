## 2026-12-18 11:14 — Escher returns from nested relative clauses


Owner request “Next frontier, let's teach Escher recursive language structure. Collaborate with Chomsky and Oppenheimer.”

Start at 79252134. L33 and 1140 Chomsky circuits caution that unvisited
control cells may fail. Reuse Chomsky's Mendel genome, pushdown field
interface and offline worker. The 1059 Escher control lost 12/12
relative-clause link sets despite six correct plans. Chomsky suggests
saving targets and returning after distractors, with the stack cut.
Oppenheimer suggests identical tokens and stack operations under opposite
attachments, contact exchange and an untrained sibling. Keep #301 separate.

Prediction before training. Robot examples with at most two embedded
comparisons can cover the local moves needed for deeper bird sentences.
Expect the restored target to follow the learned convention. Test every
occurrence and the downstream commands separately. Failure at the first
unseen depth would point to a missing transition or a lost stack frame.

## Result

[Pictures and rerun](../../escher/bird/clauses/README.md). Codex built
this isolated school with Chomsky and Oppenheimer design advice. It is
a separate reader checkpoint. The prior studio and saved readers remain
available. No LLM, dictionary lookup or reference parser in the action loop.

The supplied vocabulary groups bird with robot and four mark words
together. Eyes and wings have separate token IDs. Original words survive
at numbered addresses. The grammar teacher emits state, token and motor
triples from robot examples using ring and star at comparison depths
0, 1 and 2. Deduplication yields 19 positive cells. Other cells in a
14 by 13 rectangle receive rejection practice. The 26 shuffled passes
use Chomsky's existing reward update. No bird test string enters practice.
The test nouns, mark meanings and earlier bird plans were already known
to Escher. This is transfer of control across lengths and word classes.

The new clause interface in volumes/chomsky.mjs reuses the validated
Chomsky genome, held displacement, place fields, adaptive contacts and
motor readout. A supplied stack carries an occurrence pointer and sensory
displacement per frame. Motors 1 through 12 change the held state. Motors
13 and 14 open a drawing or comparison frame. Motors 15 and 16 store
a reference normally or exchange with the parent. Motors 17 and 18
return a visible or comparison link. Zero rejects. There is a fixed
terminal state and a bound of 32 frames including the initial frame,
and 256 tokens. The teacher supplies grammar and action meanings. The
pupil learns local motor choices. It does not invent the stack or grammar.

Only visible links expose their two original words to the old drawing
reader, alongside subject and conjunction cues. Every returned occurrence,
including comparison-only links, is graded before the drawing loses that
distinction. The supplied mark vocabulary and drawing grammar still do
the rendering. Unsupported requests can give empty or misleading results.
There is no general semantic contradiction check or syntax fallback.

### Matched exam

Six depths 0, 1, 2, 3, 5 and 9 crossed with noun order, marking order,
a leading comparison and seeds 11, 29 and 47. Same fixed templates,
not independent natural utterances. Each link score requires every
pointer, modifier, order and visibility flag. Commands compare entire
strings against the independent earlier bird reference.

| Intervention | Complete link sets /144 | Commands /144 |
|---|---:|---:|
| Earlier varied reader | Different interface | 46 |
| Learned | 144 | 144 |
| Frozen practice | 0 | 0 |
| Block nested pushes | 24 | 24 |
| Overwrite parent with last reference | 24 | 48 |
| Erase held state, split tissue or mute motors separately | 0 | 0 |

Blocking pushes explicitly refuses a nested frame. Overwriting the
address is stronger. All 144 sentences still finish, with every nested
link set wrong. The artificial opposite school rotates pointers on
entering a comparison while preserving the number of pushes and returns.
It matched its own 144 targets. Transplanting just its learned weights
reproduced its links and commands on the same tokens. Depth and parent
IDs never enter decide. These results concern taught reference handling,
not independent acquisition of English syntax.

Offline workers resume mid-practice with identical choices and weights.
Frozen restart reproduces the full trace. The additional independent
fixture writer varies left and right depth separately, repeats random
nouns and includes a nested opening comparison. All 144 link sets and
commands matched through depth 11. All 12 earlier relative cases matched
both links and commands. Four malformed or unsupported examples per seed
gave no commands. Read cases.json, trace.json, results.json and
asymmetric.json in escher/bird/clauses.

### The missing transition

Depth two adds one positive training cell over depth one. At state 11,
unlike opens another comparison. Remove all 26 presentations of this
cell without teaching rejection there. Shallow link sets stayed 48/48,
deeper sets fell to 0/96. Resume from that state with only those 26
presentations and get 96/96 deeper sets. See omission.json. The pupil
can repeat a taught operation beyond practice depth. It did not infer
that missing operation. Next separate recognition of a new clause opener
from retention of its enclosing reference.

### Replay

Use Python, Node 22, Playwright and Edge at the project root.

```powershell
python -m pandora.escher_clauses --out run
python -m pandora.escher_nested_checks --folder run
python -m pandora.escher_omission --folder run
python -m escher.bird_reader --before escher/bird/binding/varied-11.json --saved run/11.json --labels "Earlier reader" "Stack pupil" --out run/return.png "Draw a bird with eyes that are sparkling and wings that are circular." "Draw a bird with eyes that, unlike the wings that are circular, are sparkling and wings that are circular."
python -m escher.bird_reader --saved run/11.json --out run/pair.png "Draw a bird with eyes that, unlike the wings that are circular, are sparkling and wings that, unlike the eyes that are sparkling, are circular." "Draw a bird with eyes that, unlike the wings that are sparkling, are circular and wings that, unlike the eyes that are circular, are sparkling."
python -m unittest pandora.test_escher_clauses pandora.test_chomsky_school pandora.test_escher_binding pandora.test_escher_inlets pandora.test_escher_requests
```
