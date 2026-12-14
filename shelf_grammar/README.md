# Can a shelf grow a language?

Follow-up experiment · [Discovering memory from two silent clauses](MEMORY.md) · [Play with silence](../docs/grammar/index.html#silence)

Open [What can grow here?](../docs/grammar/index.html) directly in a modern browser. No server, model or device needed. Start on **Follow links**. The beetle follows the light and the light follows the moth. The two middle letters touch. Swap the branches. Both links are still alive, but the path is gone.

Try all four trees under **Try a tree**. Untick **hear**. The grammar still has a path rule, yet the language has no complete sentence. Restore it and fold the original answer into a part. Remove **hear** again. The folded part keeps working because it carries a copy of the knowledge. Unfold it to expose the missing dependency.

In **Crossings**, slide from two copies to three. One short growth instruction changes the number of cells. In **Signs**, set x to 0 and y to 1, then y to 0 and x to 1. Clear memory. The inputs stay put while the answer changes.

## Reproduce

From the repository root with Node 22, Python and the project's Python dependencies, run

~~~powershell
python -m shelf_grammar.export
python -m shelf_grammar.transfer
node shelf_grammar/check.cjs
node shelf_grammar/cli.cjs shelf_grammar/third.json shelf_grammar/third_tree.json shelf_grammar/frames.json
python shelf_grammar/page.py
~~~

The check rebuilds [results](results.json) and the toy's samples. The last check uses Playwright and installed Chrome. The CLI needs only Node. Give it a shelf alone to print the generated specification, reference, example trees and smoke cases. Optional tree and frame files add a compiled organism and a trace. The supplied frames give 1, 0, 1. Smoke outputs come from the interpreter. Independent checks live in [check.cjs](check.cjs). The page saves the current language and genome. Load the inner shelf object in the shelf editor. Local edits reset on reload.

## What the designer supplies

A shelf is a finite typed interface and total deterministic operations. [Sign](sign.json), [follow](follow.json), [registers](third.json) and [rails](rails.json) are complete examples. A tiny new shelf could be

~~~json
{"types":{"tone":["low","high"]},"inputs":{"ear":"tone"},"goal":"tone",
 "parts":[{"id":"turn","args":["tone"],"out":"tone","table":["high","low"]}]}
~~~

Identifiers start with an ASCII letter and continue with letters, digits or underscores. Domains are ordered distinct strings. Each part has one output. Tables enumerate input tuples with the last port changing fastest. With a positive integer states field, provide one block per state starting at zero. Each row then holds [output, next state]. The adapter must supply the actual transitions. Notes describe intent for readers and are never executed. Extra metadata has no enforcement semantics. Only use finite, bounded descriptions you trust. Large products and deeply nested expansions can exhaust resources.

The [shared generator](../docs/grammar/core.js) produces a specialized reader, checker and interpreter by closing over a validated shelf. One production per part returns its output type and demands ordered child types. Inputs are terminals. Repeated closure finds types with finite witnesses. Compatible joins and legal repeat sites are inferred. Different parts with the same signature can differ on any row, so no implementations are merged by signature. Names are supplied. The meta-language chooses nominal equality, single-output trees, free input copying, private state, a synchronous clock and one externally selected goal. A table is a relation from (state, ordered input tuple) to (result, next state). The grammar projects that relation onto types, a genome selects occurrences and the compiler schedules their dependencies. Erasing order, state or editable addresses loses information.

Use JSON arrays for calls and quoted input names for leaves. For example, ["*",3,"turn","ear"] feeds the result back into the first socket of a fresh copy twice after the initial call. The other children are copied too. This is bounded construction, with 1–32 repeats per instruction and 256 expanded nodes per tree. A finished tree and a growth instruction can thus share the same child-first schedule. Each copy owns a state cell. Every tick reads a complete frame and runs every branch once, including unselected ones. Trace paths start at root and use zero-based child indices. Repeat paths mark the expansion. No arbitrary graph cycles, shared internal memory, inferred geometry, competitive growth, physical stability or implicit repair. Compatibility does not imply a desired effect. Depth counts ignore repeat aliases and the execution budget. For the reported depth-two shelves the budget never binds.

## What was measured

[Source adapters](export.py) restrict volumes.engine.OPS to closed sign and flag domains, bind previous latch output as private state, and sample the existing language_shelf.clause.Scene for four sentences and four hunger patterns. The adapter supplies the link encoding and explicit endpoint equality. A separate two-clause schedule from language_shelf.chain.develop evaluates all 64 pairs and hunger settings. These are fresh single ticks with the reference parser. The projection forgets why a link is silent, so it cannot answer the shelf's blank-tick resumption question. The rail adapter copies volumes.relations.RAILS when available. On main it uses the saved rails.json fixture.

After the core freeze, an independent reader chose the [transfer slice](transfer.py) and wrote two indexed readers and parity against transformer_shelf.channel.answers. This tests adapter portability on all eight worlds and six questions. The reader had the whole world and the target function. No trained transformer, compression or learned graft ran. The only post-transfer change in the core names the root in traces. The test removes that line change in memory and checks the original LF-normalized digest. The raw freeze is in the [notebook](../log/2026-12-14/0236-can-a-shelf-generate-its-genome-language.md).

| Shelf | Typed / arity-only trees through depth 2 | Correct | Compact shelf bytes including tables | Table array bytes | Genome bytes |
|---|---:|---:|---:|---:|---:|
| Signs | 202 / 11,662 | 729/729 three-tick histories | 830 | 233 | 73 |
| Follow | 4 / 885 | 64/64 frames | 886 | 194 | 59 |
| Registers | 6 / 590 | 48/48 frames | 923 | 407 | 69 |

The sign writer used a deeper tree than this census. The arity-only baseline allows every leaf and every constructor at every socket. Sizes use compact JSON UTF-8. Table cost measures an array containing just the tables. The shared core is 7,107 bytes with LF line endings, folding another 1,406. The shared Python export including reference cases and rails was 4,019 bytes and the transfer script 2,269. These figures exclude dependencies, prior compiler, UI and tests. One informal Node run took about 16 ms for 10,000 traced sign ticks. No stable speed or model cost estimate.

A fresh model received the syntax and relevant capability lines, tasks and an offer of diagnostics. [Three submissions](writer.json) compiled first try, with no example, source or correction. One writer, two initial requests and one follow-up. First task asked for product while latched by nonzero x with nonzero y resetting, otherwise negative y. A shortcut also passed 729/729 because the latch can be on only when y is zero. The follow-up reversed x while latched by nonzero y, with nonzero product resetting. Now the same (1,0) frame can return either sign. Returning x alone still passed 653 histories. The follow task asked for the first link followed by the second. Its four valid trees scored 54, 64, 44 and 54. A uniform valid draw has exactly one chance in four of solving all cases. Renaming and reordering the parts preserved 64/64. Reversing the links lost 20. No smaller-model or timed authoring comparison.

Local edits enumerate distinct checked replacements, compatible leaf changes, swaps, wrapping and pruning. From the correct parents, all proposed edits compiled. Neutral vs destructive counts were 12 vs 42 for signs, 0 vs 3 for follow and 1 vs 8 for registers. Neutral means still exact on this finite panel. Destructive means losing any case. From weaker starting trees, 0/4, 1/2 and 0/2 edits respectively improved the score. No independent novelty criterion. No claim about random raw edits or duplication advantage.

[Fold](../docs/grammar/fold.js) promotes a selected pure tree by tabulating its distinct input names, retaining the tree and used definitions. It refuses state and more than 4,096 rows. The new production brings the follow behavior within one call, down from two. All 64 outputs survive. The call costs 33 bytes instead of 59, but the part costs 1,286 bytes. At identical savings it would take 50 uses to recover that cost, before delimiters. A second fold round-trips the first call. Selection is manual. Unfolding resolves names against the current shelf, so inspect the saved origin before trusting a changed dependency. The two straight and two crossed rails both implement identity. Replacing the inner operation by constant zero gives opposite constants. Equal boundary behavior cannot choose a safe migration for future edits.

## What remains open

[Earlier developmental genomes](../volumes/GENOME_LANGUAGE.md) preserve physical organization and phase that these trees omit. [Nuclear relations](https://github.com/trbremm/creepy-crawlers/blob/fa0b6b814c4ba8df4a3ac097b97c0f6a94aac96b/volumes/RELATIONS.md) motivated keeping child addresses. The [prompt shelf](https://github.com/trbremm/creepy-crawlers/blob/004664972f2d7ce2a78f415b4d720c746c58198e/agent_shelf/prompt_ops/README.md) charges constrained readout separately, and the [grafting study](../agent_shelf/dish/colour_graft_report.py) checks untouched roles. Those precedents motivate exposing adapter work and scoring held behavior after edits. They do not establish transfer to full prompts, volumetric bodies or trained grafts.

The [next experiment](MEMORY.md) held two quiet link outputs fixed and cleared hunger one tick later. Other open questions include automatic motif discovery, migration across old and new shelves, local spatial growth, matched duplication controls, language learning by smaller models and bounded self-application. No generated program modifies the compiler or executes source text.
