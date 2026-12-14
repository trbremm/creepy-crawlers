# Which box will it open?

[Open the local replay](../docs/transplant/index.html) · [Source survey](ANATOMY.md) · [Predictions](PREDICTIONS.md) · [Paired counts](summary.json)

Choose **Try two covered boxes**. Both models ask for Y on the opening XY board. Give Y a 1. Qwen finishes with 1. Smol asks for Y again, after spending its only question. Changing Y to 0 changes Qwen's answer. Smol still asks. You can also switch Qwen from Compiled to Native wrapper with both entries visible. Every response in the page comes from a saved model call.

The transferable behavior was reading a named variable in a familiar text format. Its weakest link was finishing after the answer arrived. The original prompt failed to produce a reliable question policy in either model.

## What grew

[The recipe](grow.py) generates legal argument choices for each operation from engine signatures and earlier typed ports. The experimenter chose a three-node genome from those possibilities. The genome node builder, language module constructor and volumes compiler elaborate it to [a flat schedule](freeze.json). A narrow writer lowers the two selects and an address conversion to words. It adds the instruction for missing entries. The shorter gene removes the identity conversion. Both exact schedules pass 36/36 against a separate dictionary lookup. The deterministic input encoder has already replaced a missing first or second cell by action 2 or 3. This is an important piece of intelligence in the host.

The text shelf's curiosity board organized the comparison. It did not run inside either model. We adapted the project's prompt-operation facts and ask surfaces for the second backend. [Symbolic lowering](continuity.py) subsequently reproduced every tagged, named-key and reversed XY prompt byte for byte from the corresponding schedules. This checks these two shapes and their reversal only. During collection [the adapter](adapt.py) specialized the shapes by hand. No generated Python is executed.

A bit is worth four points. Asking a source costs one. Given a fair independent hidden bit, a perfect read earns three against two in expectation for guessing. A visible goal needs no purchase. One question is available. The host supplies the tape, available actions, history, budget enforcement and evaluator. A repeated request after purchase earns no answer credit. First-move success requires the useful question or the visible goal bit. Episode success also requires a correct finish. Scores allow lucky guesses, strict success excludes them.

## The frozen comparison

Correct first moves out of 36. Each board occurs once per condition, every cell in 0, 1 or hidden, crossed with both orders and goals. Last columns count changes from complete, irrespective of correctness.

| AB realization | Smol | Qwen | Smol changed | Qwen changed |
|---|---:|---:|---:|---:|
| Task alone |12|15|35|9|
| Ordinary advice |15|13|29|16|
| A · complete |7|19|0|0|
| Key computed then bypassed |8|18|1|3|
| Reversed sentences |10|16|6|4|
| Key removed |6|16|1|11|
| Key crossed |13|19|17|3|
| Key restored |7|19|0|0|
| B · native wrapper |7|6|0|36|
| C · same wiring in prose |12|14|35|19|
| D · direct select |10|17|4|9|
| Exact scheduled reference |36|36| | |

Raw complete versus task alone gained 6 and lost 11 on Smol, gained 5 and lost 1 on Qwen. The difference in incremental effects is nine boards. On the two display orders separately, Smol lost 3 and 2, Qwen gained 1 and 3. Ordinary advice beat complete on Smol. Neither token count nor intermediate instructions alone explain the response. Full, bypass, reverse and crossed have identical aggregate input lengths within each world, 3,456 Smol and 3,288 Qwen tokens. Crossing gained eight and lost two on Smol. Qwen gained one, lost one and changed one error. Restoring the words restored all decisions in both worlds. A repeat is a stability check, not an independent sample.

Smol went from always saying 1 to asking A 35 times, including 23 unnecessary purchases. Qwen got 19 of 24 visible goals but asked for none of 12 hidden goals. Putting the same user content in the project's Qwen chat wrapper changed all 36 responses to A. Smol's native condition repeats raw completion. The wrapper changes delimiters, assistant prefix and length together. These observations concern constrained next tokens only. Neither world demonstrated price reasoning. The proposed order-sensitivity forecast failed. Base Smol changed 0/18 choices under display reversal, Qwen 2/18. The perfectly stable model ignored the whole board.

## E · a smaller job for the reader

Represent each visible bit as a quoted digit and each hidden bit as its own quoted source letter. Insert both into a printed variable lookup. No access to hidden truth. This local encoder supplies the ask-or-answer distinction for **each** cell. The compiler supplies the requested variable, without choosing its stored payload. The remaining job is indexed copying. The price and the natural-language task disappear. This changes both representation and division of labor. It cannot establish that the models discovered a need.

[Development](SECOND.md) compared quoted values against bare values. On CD the scores were 29 versus 17 for Smol and 36 versus 33 for Qwen. Both single-world choices, their sum and their worst-world score selected the same format. [Lock](lock.json) precedes XY. Fresh labels reuse the same structural cases.

| First move | Smol | Qwen |
|---|---:|---:|
| XY original compiled words |10|16|
| XY quoted direct read |28|36|
| XY wrong address |15|8|
| XY named intermediate key |22|36|
| XY pay for key but bypass it |25|36|
| XY question marks instead of source tags |24|30|
| AB return with quoted direct read |30|36|

On XY, direct tagging gained 19 and lost 1 versus original for Smol, gained 20 and lost none for Qwen. Smol got 18/24 visible and 10/12 hidden. Qwen got all of both. Direct and wrong use exactly the same token budget. Changing only the addressed variable made Qwen follow the rival on **all 28** cases with distinct actions. The eight equal-digit controls stayed correct. Smol changed 14, losing 13 correct actions, and followed the rival on 20/28 after injury. Both orders retained the advantage (Smol 15 vs 7 and 13 vs 8, Qwen 18 vs 4 twice). The sham key costs exactly as much as the named intermediate in each world. No evidence that this extra organ is necessary. A giant change in response to a pointer can coexist with complete dispensability of the intermediate key.

## After the purchase

[Follow-through](loop.py) expands each covered value into both possible truths. There are 64 equally weighted complete situations per world. These reweight the 36 first moves. Reuse an identical measured transcript, branch on actual actions and append only the requested value. The next call sees an external transcript including the same print request. It can ask again and fail. No hidden persistent model state.

| Consumer | Strict successes | Useful first asks among 32 needed | Correct finishes after those asks | Points out of 224 |
|---|---:|---:|---:|---:|
| Smol |33/64|26|10/26|100|
| Qwen |64/64|32|32/32|224|

Smol requested again on 16 of those 26. The [last diagnostic](THIRD.md) kept the first move and changed the reply from digit to quoted string. Across distinct reachable useful histories Smol rose from 8 to 10 of 20, both repairs on a 1. Qwen stayed at 24/24. On a new MN both-hidden panel short and named-key first moves agreed, Smol 3/4 and Qwen 4/4. Forced numeric versus quoted replies scored 2 versus 4 of 8 for Smol and 8 versus 8 for Qwen. The wrong-value intervention is the opposite twin of each reveal.

Force the right first query on both-hidden XY and vary only the supplied answer. Smol read both X pairs but neither Y pair (4/8 decisions), Qwen all four pairs (8/8). Erasing the reply gave 0/8 each. Appending an irrelevant opposing Z gave 0/8 and 8/8. This tests interference, not subjective surprise. In reachable both-hidden histories, repeat the same query after explicit true, false or irrelevant source updates. Smol got 2, 0 and 2 out of 6. Qwen got 8, 0 and 8 out of 8. This is sensitivity to a new external assignment. Correct feedback rescued no failed stop. No demonstrated learning from reward.

[Internal comparison](graft.py) used one fixed Smol cut after block 15 of 30. In the same eight reply prompts, substitute only the answer digit's residual vector from the opposite-bit twin. The actual consumer changed from 01YY01YY to 10YY10YY. Self and neighbouring newline patches reproduced baseline. Changing the external digit had the same behavioral effect. This local intervention transferred payload in four decisions. It transferred no new addressing skill and identifies no specific neural algorithm.

## Boundaries and next experiments

The board is an externally clocked policy with a compiler, a frozen conditional distribution and a host protocol. Its typed edges and costs are reproducible. The model supplies much of the interpreter. The host can move computation across the boundary by changing two cell codes. There is no evidence for self-maintenance, an internal budget, autonomous growth or a model-independent organism. The most portable interface was also the one that required the least internal computation. The finite counts are exact for this enumeration. The paired order ranges above show sensitivity to task composition. One decoding configuration per model, shared cases and two convenience checkpoints give no population uncertainty estimate. Size, training, tokenizer, precision and backend are confounded.

1. Cross fee and payoff around indifference with identical missing markers. A correct threshold reversal without host tags would be stronger evidence of information seeking.
2. Exchange X and Y across fresh vocabularies between request and reply. Compare a retained transcript with a one-bit external register. Check both source identity and stopping.
3. Only then select among genuinely different genomes across a third held-out world. The present deletion, reversal and compiler selection give no multi-generation evidence. No learned adapter, isolated multi-agent hive, recursive construction or self-modification was established.

## Reproduction

From the repository root run `python -m transplant.verify` to validate the saved grids, hashes, symbolic lowering, follow-through and regenerate replay assets. Open `docs/transplant/index.html` directly. `python transplant/page_check.py` uses installed Playwright and Chrome. The page makes no model calls.

For inference use a fresh disposable checkout with the recorded output JSONL files, lock.json and graft.json moved aside. Keep freeze.json and sha256.txt. Set DISH to the existing agent_shelf/dish/.venv directory and use its Scripts/python.exe as python. All commands are local. Run each WORLD command twice, substituting smol and qwen, before the next phase.

```
python -m transplant.run WORLD
python -m transplant.adapt dev WORLD
python -m transplant.adapt lock
python -m transplant.adapt test WORLD
python -m transplant.graft
python -m transplant.loop WORLD
python -m transplant.continuity WORLD
python -m transplant.verify
```

Local dependency came from the owner's checkout, outside the subtree. Model and Smol tokenizer hashes matched [the pinned setup](../agent_shelf/dish/setup_dish.py). SmolLM2-135M base ran eval on CUDA, torch 2.6.0+cu124, transformers 4.53.3, highest logit among four single-token symbols. Qwen3-1.7B Q8_0 ran through llama.cpp CPU b13171 on private loopback, four threads, one slot, context 1024, prefix cache, seed 1, temperature zero, one grammar-constrained token. No sampling sweep. The models use different tokenizers. JSONL includes exact sent text, token count, action, expected value and elapsed milliseconds. Timing includes caching and contention and excludes startup. Summary changes compare AB to full and XY to tag. Rival counts exclude equal-action boards. No external model services or weight updates.

## Can a few questions identify the reader?

Select **Try two readers that agree**, then **Reveal**, **Swap positions**
and **Reveal** again. The goal and the answers inside the boxes stay fixed.
Smol and Qwen initially give the same wrong answer. Only Smol changes its
mind. Every displayed choice is a recorded first move.

Run `python -m transplant.outside` to repeat the leave-one-behavior-out
comparison with the Cambrian question chooser. See the [limits and
controls](../log/2026-12-14/0416-when-the-library-agrees-on-a-wrong-answer.md).
The verifier preserves the original digest of PREDICTIONS.md, which used
Windows cp1252 decoding before UTF-8 hashing. All other manifest entries
use UTF-8. No model is needed for either check.
