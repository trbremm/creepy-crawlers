# Whom should the hive ask?

The director can ask one of three frozen local Qwen3 1.7B Q8 contexts. Each sees the whole question. One has instructions to add, one to find a distance, and one to choose a maximum. Their names describe the prompts. The model can ignore its role. A fourth, general context sees the three options.

## Reproduce the experiment

From this directory with Python and NumPy, replay saved outputs without loading a language model.

~~~powershell
python -B director.py first score
python -B inspect_routes.py first
python -B -m unittest test_director
~~~

For fresh inference on Windows x64, put [Qwen3 1.7B Q8](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF/resolve/90862c4b9d2787eaed51d12237eafdfe7c5f6077/Qwen3-1.7B-Q8_0.gguf) at `../dish/.venv/models/qwen.gguf` and extract [llama.cpp b13171](https://github.com/ggml-org/llama.cpp/releases/download/b13171/llama-b13171-bin-win-cpu-x64.zip) so the server is at `../dish/.venv/llama/llama-server.exe`. Use a new run directory. The collector opens a temporary loopback llama server and shuts it down after each stage. It skips existing replies after checking their prompts. Freezing refuses to overwrite a checkpoint.

~~~powershell
python -B collect.py repeat train
python -B director.py repeat freeze
python -B collect.py repeat test
python -B director.py repeat score
python -B inspect_routes.py repeat
~~~

The first run used model SHA-256 061B54DAADE076B5D3362DAC252678D17DA8C68F07560BE70818CACE6590CB1A. Each request uses a fresh chat prompt with thinking disabled, greedy decoding and a 12-token cap. A reply must contain only an unsigned integer after trimming whitespace. Extra text and incomplete replies fail. The optional diagnostic counts invalid replies ending in the correct integer without accepting them.

## What learns

The 36 training briefs supply a vocabulary and three independent correctness bits per brief. Each network uses word presence, eight tanh hidden units and three sigmoid outputs. It estimates the probability of getting a usable correct answer from each specialist. It never sees the operands, example index, operation label, answer or candidate responses at decision time. Output ties favor the earlier role. The frozen arrays include the vocabulary. Seeds 11, 29 and 47 change initialization only. They share every local reply.

Four new operand pairs reuse the familiar templates. Six more pairs have new wording, sometimes with familiar cue words. Each pair is used for all three tasks. This is a fixed bank of 66 briefs and 264 actual local calls. Policy costs in the report count which saved replies a policy would have requested. The replay makes no latency or energy claim.

## Reading a trace

Open first/report.json and find a question. The four raw answers are in add, distance, maximum and generalist order. Each learned order lists the specialist indices from highest to lowest score. The keyword rule prioritizes a distance for "how much larger" and otherwise uses the first matching cue group, defaulting to addition.

On a strict failure the simulated environment supplies one bit of feedback. The router may try its next role once. The generalist has no other role and voting spends all three calls immediately. Voting ignores malformed replies and breaks ties by first valid answer in role order. The ceiling uses the hidden target and cannot be deployed. Uniform random scores average all orders without replacement. If k of three specialists succeed, first-hit probability is k/3 and the chance of a rescue is (1 - k/3) times k/2.

Report keys distinguish first hits, invalid replies, first calls, recoveries, final hits and total calls. Wrong well-formed replies equal brief count minus first hits minus invalid replies. No test feedback updates the networks.

## Do digits alone make the channel reliable?

The [integer channel probe](channel.py) changes only the decoder grammar within each pair. The grammar accepts one or more digits. It supplies no allowed answer list, width, arithmetic or operation label. The original 12-token cap remains. A reply that hits the cap can contain a valid-looking but incomplete number, so check the saved stop reasons.

The fresh arm has four groups of three questions. The same two operands can call for a sum, a distance or a maximum. One question per group cannot stand in for all three. Model, seed, roles, strict parser, word vocabulary, networks and readout order come from the first experiment. The collector alternates which arm runs first by question. Each question costs eight actual calls. A separate set of seven selected misses reuses saved free answers and costs four new calls each. No old miss contributes to a fresh score.

Replay the saved run with Python and NumPy from this directory.

~~~powershell
python -B score_channel.py integer1
python -B -m unittest test_channel test_director
~~~

For fresh inference on the same questions, run the following with a new folder name. Keep the original first directory for the frozen networks, reference scores and historical free replies.

~~~powershell
python -B channel.py integer_repeat
python -B score_channel.py integer_repeat
~~~

In integer1/channel-report.json the fresh and selected blocks contain both arm summaries, raw replies, role orders, stop counts and per-reader transitions. A rescue means at least one of the three specialists now gives the target where none did before. It does not imply the router found it. The separate equation block reuses only the free outputs for the nine fresh questions outside the jar group. This exploratory parser reads a completed equation's stated result, even if the arithmetic is false. It does not verify the equation.

## Choose the operation before doing arithmetic

The [intent probe](intent.py) uses 12 questions across four situations. Each situation repeats two operands for three different requests. The two Qwen label readers see identical descriptions in opposite menu order. Both use the same grammar permitting only ADD, GAP and MAX. The two numerical controls retain the original maximum and generalist prompts with no grammar. A hand-written extractor reads exactly two nonnegative decimal integers from the question. Python supplies addition, absolute difference and maximum.

The frozen networks do different jobs.

* The old networks predict success of each reader. Mapping their first choice to the corresponding arithmetic function tests whether a useful reader choice also identifies an operation.
* The text networks learn which operation was requested from binary word presence on the original 36 training questions. They never see the fresh questions in training.
* The wire networks learn the three legal one-hot labels from an identity table. They check the handoff after Qwen. Direct lookup bypasses them. They have no information to repair a mistaken label.

Use Python and NumPy from this directory. The offline scorer checks saved prompts and decoder settings. The tests also check that the excluded intent1 pilot fails this audit. Its ten replies were collected with grammar selection by question instead of reader. The corrected intent2 run kept the same frozen weights and repeated every call.

~~~powershell
python -B score_intent.py intent2
python -B -m unittest test_intent test_director test_channel
~~~

For another local inference run use a new directory and the installed dish model. The collector saves all four raw replies per question. Scoring writes report.json beside them.

~~~powershell
python -B intent.py intent_repeat
python -B score_intent.py intent_repeat
~~~

Each label route uses one local call per question, the same cost as each numerical control. The word networks and keyword baseline use no LLM calls. Do not mix the two menu orders into a vote. The grammar always lists ADD first, so this test isolates menu reversal in the prompt only.

## Does the hive preserve the difference between winning and winning by?

The [December 7 board experiments](../../log/2026-12-07.md#L837) give a reason to inspect what crosses a join. Even choosing the better sign for each pair put only 6/182 mixed joins above the 90% bar. Parts trained with a [common meaning for carry](../../log/2026-12-07.md#L876) cleared that bar on 40/40 boards at 16 and 32 bits and 39/40 at 64 bits. Four of six training starts supplied those parts. In the hive, the comparable question is whether two requests needing different actions still look different to the next part.

* [Ferry readers](../../log/2026-12-12/1650-hive-readers-and-the-cost-of-changing-answer.md) got 4/4 fresh paraphrases together in one reply and 0/4 when split. Keep a single reader as a control.
* [Specialist selection](../../log/2026-12-12/1727-hive-router-ties-its-strongest-fixed-reader-on.md) tied the fixed maximum reader at best on transfer. [Digit constraints](../../log/2026-12-12/1737-digits-only-can-turn-rejected-hive-replies-into.md) turned 29 rejections into 24 mistakes and five hits. Count paired successes and track individual changes even if totals tie.
* [Identity joins](../../log/2026-12-12/1747-hive-chooses-an-operation-before-verified.md) already copied the chosen operation faithfully. Leave the verified Python calculation in place and perturb only the input to the reader.

Replay from this directory with NumPy. These commands print the reports without writing over evidence.

~~~powershell
python -B margins.py score menus1
python -B margins.py score-cross cross1
python -B question_cut.py score cut1 menus1
python -B -m unittest test_margins test_intent test_director test_channel
~~~

For another local run with the dish installed, use unused directory names.

~~~powershell
python -B margins.py collect menus_repeat
python -B margins.py cross cross_repeat
python -B question_cut.py collect cut_repeat
python -B question_cut.py score cut_repeat menus_repeat
~~~

A, G and M stand for ADD, GAP and MAX in the prompt. The decoder grammar always uses AGM. Each file suffix indexes the menu in its own experiment, starting at zero. The scorer verifies the prompt, grammar and token count. Each full question uses one greedy call per order. No votes. The original token pair stays separate from three new stories. The two winner assignments within each story and six orders are repeated conditions on one frozen checkpoint.

The [cross](cross1/report.json) swaps number pairs between two stories sharing the exact question. The [cut](cut1/report.json) sends only the second sentence to Qwen. A handwritten split uses the known two-sentence format. The calculator still receives the original numbers. Identical questions share a recorded reading, including one shared by the selected and fresh groups. This cut cannot handle a request that depends on the missing context.

### What the reader lost

On the [six-order replay](menus1/report.json), look at race-1-GAP. Mia completed 12 laps and Jo completed 17. The reader answered MAX in the first three menus and GAP in the other three. The calculator follows that choice exactly, returning 17 or 5. Swapping the numbers changed the third choice. The word classifiers never saw the swap or even the difference between the two questions. All 12 inputs reduced to the same feature vector.

Cutting out the story made two equally accurate readers behave differently. In AGM the shortened questions all gave MAX. In MGA the margin questions gave GAP and the count questions gave ADD. That distinction is worth saving. Remapping ADD to MAX based on these results would hide the absence of real addition questions in this probe. Test all three operations before deciding whether a different join could help.
