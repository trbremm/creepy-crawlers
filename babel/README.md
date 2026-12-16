# Babel · the first word

[Play](../docs/babel/index.html) · [Unabridged programme](BRIEF.md) · [Prediction](../log/2026-12-14/1038-prediction-babel-first-word.md) · [Result](../log/2026-12-14/1043-babel-and-the-first-word.md) · [Interfaces](ATLAS.md) · [Next card](../log/2026-12-14/1045-next-card-babel-asks-twice.md)

Try **Laboratory · who changes after a miss?** Begin silent, then step four encounters. In encounter 2 the keeper learns to lift door 1 for silence. That makes seed 0 fail at encounter 4. The scout changes what it sends for that seed. Now a bright pulse gets door 0. Begin silent again and force both to change. Why can they never finish?

A miss means the current pulse lifts the other door. If both change, the scout abandons that pulse and the keeper makes it lift the current door. The other seed now either uses that wrong door or shares the new pulse. No double edit after a miss can end in perfect play. This proof assumes two states, binary deterministic tables and flipping exactly the visited entries. It says nothing about general simultaneous learning.

## Replay

From the repository root, Python 3.13 with assertions enabled. Use a clean checkout. No third-party training package or external data.

~~~sh
python -m babel.study
python -m babel.check
python -m babel.local
python genome/check.py
python babel/browser.py
~~~

Last command uses Playwright and installed Chrome. Open docs/babel/index.html directly. For the original search choose Laboratory → Replay the first start with strict unchecked. Press Watch them learn. At proposal 14 flip, cut and restore. Grow apart uses schedules 1 and 6. Swap scouts, then fit a translator. Each proposal retests all four previous/current histories with the current table. The previous-seed control is a fixed-history delay intervention. The canvas shows the selected previous seed's effect on both current alternatives. The three-voter switch simulates majority and the body outline changes the view. The extra parity operation runs in Python. Local encounters use the first stream's environment and coin draws, independent of either creature's choices. The display redraws after the edit. The encounter line records the action before it.

## What grows

[Trial dialect](../genome/words.json) and [first genome](word.json). Each side compiles on its own with a single input x. The scout's x is the private observation. The keeper's x is the delivered pulse. Both table entries are free. The local gate shelf includes identity and mirror, plus parity and majority for the larger test. A constant is a literal. basis.language lowers expressions into volumes.engine, then we cache all outputs of stateless gates. [check.py](check.py) reads the saved genes afresh and independently rebuilds the developmental trace. The seed and edit schedule are supplied. Heredity here is explicit serialization, not evolution of the update law.

| Operation | Input → output | Evidence and cost |
|---|---|---|
| Scout and keeper | one bit → one bit each | Two table bits each, one lookup each. First word uses three compiled steps per mirror. |
| Development | start, proposal seed, limit and tie policy → two expressions | 14 proposals plus initial score, 30 world evaluations for first success. Search and evaluator external. |
| Local update | visited entry and success → same or flipped entry | One private coin per side per encounter. No access to counterfactual rewards. |
| Bridge | one success bit → identity or mirror | One stored choice. No protection against collapsed messages. |
| Temporal read | current pulse and previous pulse → two action rails | One logical bit of history, duplicated across two separately run boards. Supplied reset, phase and two ticks. |
| Community | three copies → majority → bridge → keeper → parity with local bit | [study.py](study.py) compiles the composite. Vote and operand supplied. Identical scouts can be merged by an optimizer. |

No dictionary is consulted at runtime. The field language names the available gate basis, not the convention. The actual language is a relation between participants. Input order, time boundaries, meaning of reward and what counts as a door are fixed. Success does not disambiguate a report from a request. The study is a finite signaling game. No live animal or neural representation was trained.

## Read the evidence

[trials.json](trials.json) contains start, schedule, final pair, correct count out of two and last accepted proposal. [results.json](results.json) saves accepted changes as proposal, entry, pair and hits. [local.json](local.json) saves seed, pulse, action, feedback and post-update tables for all 64 encounters of the first start per treatment. [controls.json](controls.json) saves the following separate interventions.

* Joint selection. Full 16 × 32 design, matched schedules across starts, 64 proposals maximum. Strict 384/512, neutral 512/512, unrelated reward 64/512. The unrelated coin gives zero twice the weight of either other outcome and runs the full budget. Shuffling each original neutral reward stream, including its initial score, gives 81/448 perfect among imperfect starts. This diagnostic can stop early on a false perfect score. It uses the actual trace length and is not an unbiased convergence estimate.
* Local selection. Balanced pairs of encounters shuffled independently of two private streams. After 64 encounters independent coins yield 512/512 perfect, compulsory simultaneous edits 64/512, unrelated fair feedback 64/512. Of the 448 initially imperfect cases the counts are 448, 0 and 60. All final checks freeze updates. Repeated schedules are paired comparisons, not 512 independent samples. No training state is novel at binary evaluation.
* Cross-play. Equal copy and mirror counts imply half compatibility for independent uniform draws with replacement. Same dialects always pass, opposite always fail. The two-by-two matrix uses one representative per dialect. Identical aggregate performance hides two incompatible languages. Calibrate on 0 and test 1. Cutting to either constant gives half. Flipping twice cancels. Replacing the receiver alone after a task change loses both old cases. In turnover replace the scout then keeper from all 16 naive combinations with one partner fixed at a time. Both original individuals are gone, 16/16 pass after feedback. This preserves competence under a controlled succession, not spontaneous cultural stability.
* Third world. All 72 instantaneous and 5,184 two-tick candidates scored by total successes. First best wins. Repeating the final tick of every word yields three zeros. Reversal exchanges actions 1 and 2. Memory and packet length are supplied. The search chooses entries, never the number of ticks. At the same two-bit sensory input, asking for left, right or parity leaves exactly two winning one-bit encodings each, one the complement of the other. The three sets are disjoint.
* Holdout. Match complete two-bit actions on 00, 01 and 10. Among the 384 perfect free table pairs, only 24 also answer 11 correctly. All 24 permutation pairs and all four independent-rail pairs pass. A holistic bijection supplies the missing answer by elimination. Intervening on a component is the next grammar test. No evidence that use shortens the code. A silent constant gives one hit per two seeds. One bright pulse buys one extra hit, breaking even at price one.
* Observer. Among 16 possible pairs, seeing a balanced wire leaves eight. Anchoring seed 0 to pulse 1 leaves four. Seeing door 0 on pulse 1 leaves two. Trying pulse 0 and seeing door 1 leaves one. Observer assumes deterministic stateless tables and balanced coverage. Ambiguity would return with hidden histories.

## Milestones and boundary

0–2 supported here under fixed feedback rules. Three messages demonstrate capacity with a supplied clock, with no evidence of reusable vocabulary or acquired composition (3–4). Limited adaptation, translation and inheritance (5–7) require the stated edits, permutation assumption and copying. Turnover and compiled nesting are fixtures for 8 and 10. No recursive language (9). The first word can be internal wiring in a bigger computation. Whether a community learns to organize itself that way remains open.

Base 527e84198e233055a53a3ff13df3de01576960c7, queue #180. Research Card tool from 37ecc159de1f09269787c12b98d2db52f89e2939 run separately. No global shelf promotion. Preserve v1 results when varying the task. The next distinguishing pair is a constant 1 and a mirror, identical on seed 0. Price the second example before inviting another partner.
