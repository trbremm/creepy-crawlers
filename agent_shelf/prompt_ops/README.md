# Prompt operations, experiment 149

Try an all-zero review from the repository root.

~~~powershell
python -m agent_shelf.prompt_ops 000
python -m agent_shelf.prompt_ops 010 --order 102 --names abc
python -m agent_shelf.prompt_ops 001 --names colors --genome agent_shelf/prompt_ops/review.json
~~~

Change one bit, the names or the order. The bits always mean reported value, observed value, unrelated value. On 000 the placed reader invents a discrepancy. In shared memory the first answer is 0 and the second is 0. Feed 1 in place of that first reply to the second reader alone and it says 1, with all three facts still zero. See the saved witness under claim trace noise → diagnosis in [the report](report.json).

This is a finite language experiment on a Python transcript. No generated text runs as code. The [Reviewer genome](review.json) reconstructs the binary source check and close/challenge decision in [Reviewer](../../REVIEWER.md) and [check](../parts/check.md). A challenge requests human inspection. A close here only means the two read bits agree. Neither action updates the lab. Human selection of the claim, source and relevance is a scaffold. There is no assessment of open prose, missing evidence or deployment authority.

## What was measured

[Surfaces](surfaces.py) enumerates legal prompts. [The existing hive collector](../information/single.py) measured a frozen SmolLM2-135M once per distinct prompt. [Raw records](smol/raw.json) include exact text, token count, top token, digit probabilities and logit difference. Each read chooses 1 iff its logit exceeds 0's logit. **Zero of 288 placed reads had a digit as the unconstrained top token.** The binary interface supplies a major part of the behavior. No claim about spontaneous answers follows.

[The interpreter](machine.py) looks up only prompts actually reached. Each fresh call starts with an empty context. Shared calls include the previous completed transcript, with no hidden state crossing the boundary. This is equivalent to replaying token history in a reset causal model under the recorded inputs. No separate minds or social independence are assumed. A single composed expression gives the simultaneous condition. The staged versions use two separate contexts or one extended transcript and an explicit comparator.

Each column has 8 equally weighted worlds × 6 line orders. The first two names are always the query. These are repeated measures on one checkpoint. The two transfer columns were reserved by name before inference, with the same syntax, labels and task. No independent task or architecture generalization follows.

| Correct discrepancy decisions /48 | A B C | red blue green | claim trace noise | input tokens per case |
|---|---:|---:|---:|---:|
| Facts only, no query |24|24|24|18|
| One XOR expression |26|24|24|26|
| Reversed operands |24|25|24|26|
| int(x != y) |21|25|18|28|
| Two isolated reads + exact comparison |24|27|25|48|
| Place only first target last |32|27|24|48|
| Place only second target last |31|30|22|48|
| Both last in separate copies |39|30|21|48|
| Instead place noise last for second |27|21|24|48|
| Both first in separate copies |33|27|30|48|
| Shared transcript, first then second |32|27|33|56|
| Shared transcript, second then first |30|29|27|56|
| Both last, Smol assignment comparator |27|24|21|68|
| Both last, Smol literal comparator |24|24|24|57|

The two placements improved ABC together more than either alone. The gains over baseline were +8, +7 and +15. No superadditive gain there. Every placed read gets the same information and length as an unplaced one. The compiler uses the requested **name** to permute lines, never the truth bit. This routing already does some addressing. Changing the requested name while keeping the displayed order fixed tests the remaining work. On ABC the single prompt print(A) got A 37 times, print(B) got A 27 times and print(0) got A 24 times, all at 24 tokens. Bare A got 41 at 21 tokens. The direct and staged budgets differ. Timing, instructions and extra computation are entangled there.

### A program that wins by losing both values

[School](school.py) inherits the six-node graph and enumerates 16 placement pairs on ABC. Rank by both bits correct, then verdict, then lower token cost. This exploratory search ran after the prediction and uses no transfer scores to choose. Middle/middle got **34** verdicts right, comprising **14** faithful pairs and **20** double mistakes. Last/last won with 36 faithful pairs and three double mistakes. Its changes vs untouched input were 21 gains and 6 losses, then 6/3 and 5/9 on transfer. The automatic audit returns a loss witness and rejects the candidate under the bilateral transfer prediction. No promotion or rewrite. This searches implementations inside a supplied grammar. It has no way to invent a missing primitive or its own test.

The best possible fixed decoder of only the two placed bits scored 39, 30 and 27, obtained by majority truth per message over all orders. Any collisions across labels survive every deterministic downstream adapter with that interface. Exact comparison got 39, 30 and 21. Optimizing only the receiver cannot restore every distinction.

### Memory and algebra

[Diagnostic](diagnosis.py) changes the answer shown in history while the comparator retains the real first read. Replace every donor world by its XOR with mask 1 through 7 within order. Each permutation keeps the response histogram, names, prompt length and facts fixed at the receiver. Mask 1 changes only the irrelevant bit at the donor. On claim/trace/noise it improved second reads from 33 to 35 (three gains, one loss) and verdicts from 33 to 35. Across seven substitutions second reads ranged from 31 to 35. A useful history need not contain the actual prior response. This doesn't identify which remaining feature helps.

| Number of different outputs /48 | ABC | colors | review |
|---|---:|---:|---:|
| Exchange fresh read scheduling, exact join |0|0|0|
| Exchange shared read scheduling, exact join |18|20|8|
| Force previous digit 0 versus 1, second read |23|13|25|
| Repeat first question after its answer vs first read |25|2|3|
| Swap XOR operands in a single prompt |4|3|8|
| (x ^ x) ^ y vs x ^ (x ^ y) |0|1|20|
| (x ^ x) ^ y vs y |15|30|11|

The last three rows test renderings. They do not disprove Boolean laws or associativity of ordinary function composition. On ABC both parenthesizations always chose 1. Even x ^ x returned 1 for all 48. A stable answer can be wrong. Repeating the first read reduced ABC accuracy from 37 to 28 but raised review from 42 to 43. One repeat cannot establish saturation or hysteresis. Finite tests leave longer memory, inverse instructions, autonomous discovery and genuine multi-agent negotiation open.

On the review vocabulary, shared vs fresh caught 12 vs 13 of 24 discrepancies, with 3 vs 12 false alarms among 24 agreements. Score increases here could be a bad trade for a reviewer who cannot afford a miss.

### Across substrates

The [archived Qwen3 1.7B Q8 experiment](../information/pair.py) used English chat instructions and digit grammar. On eight ABC worlds in canonical order, direct difference scored 6/8 and separate Qwen reads joined by its own four-entry receiver scored 7/8. Smol placed reads joined by Qwen scored 6/8, Qwen first plus Smol second also 6/8. These are fixed-input joins, with different prompts and decoding. No scaling inference. On oracle 00,01,10,11 the Qwen receiver emitted 0110, Smol with assignments 0111 and Smol with literals 1111. A two-bit adapter has to specify its representation.

[Parity tests](test_school.py) run the shelf's [radial selector](../../transformer_shelf/radial.py) for seeds 11, 29 and 47. For each, the selector passes all eight inputs and matches exact verdicts on all 144 placed scenes. Wiring supplies v and its complement. The frozen part selects between them using u. No claim that it learned XOR. This replacement preserves reader errors exactly.

## Reproduce

~~~powershell
python -m agent_shelf.prompt_ops.school
python -m unittest agent_shelf.prompt_ops.test_school
~~~

The first command rebuilds report.json from saved records with standard Python. The tests also need repository PyTorch, NumPy and the three frozen branch checkpoints. For new local measurements use the existing dish environment and a new output directory.

~~~powershell
agent_shelf/dish/.venv/Scripts/python.exe -m agent_shelf.prompt_ops.surfaces agent_shelf/prompt_ops/fresh
~~~

The school reads the original smol directory. Compare fresh/raw.json separately by prompt before replacing any evidence. One local CUDA run, torch 2.6.0+cu124, 3,608 distinct prompts, 97,748 input tokens, 45.4 s including loading. One next-token distribution each, no sampled continuations. Table costs count logical calls without cache reuse. [Datasheets and workflow](SHELF.md) · [Prediction and review](../../log/2026-12-14/0230-prompt-ops.md).

### Which question can be skipped?

Run `python -m agent_shelf.prompt_ops.questions`. The two isolated answers
are always read. Either conversational follow-up can be replayed using
the cached first reply. A fitted tree stops when every remaining example
agrees on all four readings, including mistakes.

On the 144 recorded scenes, giving the selector the vocabulary reduced
the total from 567 calls to 482. Even a fixed priority per vocabulary
with early stopping took just 483. The shortcut failed silently on three
rows when each assignment order was held out in turn. Keep both follow-ups
for unfamiliar cases. [Controls and costs](../../log/2026-12-14/0331-which-reviewer-questions-can-be-skipped.md)
