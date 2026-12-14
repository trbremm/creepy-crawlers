# A genome organ grafted onto a frozen language model

Owner, 2026-12-13: `RESEARCH: genomic injection in llms`, then "Use the lessons on cognition from this project and all the information theory findings", then "Are there small llms that could run natively in a browser? I would need one that I can inject skills in. Can you already prepare the infra for it?"

Logs: [prediction](../log/2026-12-13/2231-genome-organ-grafted-into-a-frozen-small-llm.md), [results](../log/2026-12-14/0329-genome-organ-grafted-into-a-frozen-small-llm.md). Toy: [docs/graft/](../docs/graft/index.html).

## The answer

**Yes, if the organ gives the model an address and not a feeling.** A beat written the way the genome writes it (two rings of 9 and 11 cells and their entry points, [vernier](../vernier/README.md)) was built as an organ with no trained numbers and grafted onto GPT-2 small (124 million weights, all frozen). The organ hears the words and adds one number to the model's attention: *look at the word one beat before the one about to come*. The model then keeps beats of 2 to 97 words on word pairs it was never tuned on, 96.7% of whole cycles right against 4.1% alone.

The same organ saying only *when* ("now!"), as a push on the model's inner state, fails: a perfect "now" gets 15.6% of cycles.

| what is grafted | size | whole cycles right (540 fresh streams) |
|---|---|---|
| nothing | 0 | 4.1% (24% at beats 2-4, 0 beyond) |
| "now" × one shared direction, perfect timing (value port) | 768 measured numbers | 15.6% |
| **ring organ → "look one beat back" (index port)** | **20 cells + 2 hand choices** | **96.7%** (94% at beats 2-4, 100% at 64-97) |
| plain counter → the same port | 101 cells | 96.7%, identical on 540 of 540 streams |
| rings 4 + 5 → the same port | 9 cells | 95% up to a beat of 16, 0 beyond 20 (their reach) |
| scrambled entries · wrong distance · random place | | 4.1% · 3.8% · 3.7% |
| "now" × the word's own output direction (told which word) | 2 × 768 copied numbers per word | 96.4% (a ceiling, and a leak by design) |
| LoRA trained by gradient, 10 word pairs | 294,912 trained numbers | 1 seed: 62% at beats 2-4, 2% at 5-16, 0 beyond (on its own 10 pairs: 100% up to a beat of 8) |
| LoRA trained by gradient, any two of ~7,000 words | 294,912 trained numbers | 3 seeds: 29-39% at beats 2-4, 6-13% at 5-16, 0 beyond |

Streams: 10 test word pairs × 18 beats (2 to 97) × 3 starting points; scored after the second accent; a cycle counts when the model's top choice is right at every position in it. Layers and strength of the port were chosen on 5 other word pairs. One model, one task family.

## What it shows about the model (and about grafting)

1. **The model had the word and lacked the index.** Every word of the stream is the base word, so "what follows this word" has no single answer; the accent's *place* is what is missing ([did we lose the index to meaning?](../SPECIALIST_COORDINATOR.md#did-we-lose-the-index-to-meaning)). Give the address and the model fetches the value itself. Swap the word at that address for a third word and the model says the third word (114 of 120), never the usual accent (0 of 120). The organ knows *when*, the model knows *what*; neither holds the other's part.
2. **"When" × "which word" is a product, and an added number cannot make a product** (L98, the port law of [tensorvol](../tensorvol/README.md)). A push on the stream is added; the word has to be multiplied in. Attention is the model's multiplier: where to look × what is there. The graft works where it enters that product and fails where it only adds.
3. **The model's own copying heads do the work.** Given the look-back to one head at a time, the heads that lower the accent's surprise most are 9.9, 7.2, 8.11, 6.9, 7.10 and 10.0 (beat 8: 6.7 bits bare, 3.6 with head 9.9 alone, 0.28 with blocks 8-11). These are heads other people already named in this model: induction heads (5.1, 6.9, 7.2, 7.10) and name movers (9.9, 10.0), found for copying a repeated pattern and a name. Blocks 0-3 do nothing with the address (0% of cycles on the development pairs), blocks 4-7 little (4-12%), and giving it to all twelve blocks breaks it (4-25%): the early blocks need to keep reading the words. A pointer to read: "A Mathematical Framework for Transformer Circuits" (induction heads) and "Interpretability in the Wild" (name movers).
4. **A mean cannot change its mind, in a transformer too** (L124, the [hybrid brain](../hybrid/README.md)). When the beat changes mid-stream, pointing at the newest match is right from the second new cycle (95-98%); pointing at every earlier match is slightly better on a steady beat (98.9% against 96.7%) and stays stuck after the change (5-13% even five cycles later).
5. **The organ carries what the window forgets.** With the model's window cut to one beat (d + 1 words), the organ still holds the period: 30 of 30 cycles right, bare 0 of 30. The organ's state lives outside the model's memory; that is attachment, not replacement (L36).
6. **The rings equal a counter, tick for tick** (L142 again): 563 of 563 streams in the organ check, 540 of 540 in the model. The rings win only on cells: 20 for beats to 99, where a one-cell-per-tick counter needs 99. A binary counter would need 7 bits; the rings are not the smallest clock, they are the one the genome can already grow.
7. **Training tied the skill to the words.** A LoRA (rank 8, 294,912 trained numbers, 1,200 steps, beats 2-16) trained on 10 word pairs kept the beat on those pairs (every cycle right up to a beat of 8, 63% at 16, 1% at 40) and lost it on new words (2% at beats 5-16): it learned *these words*, not *a beat*. Trained on any two of about 7,000 words, 3 seeds barely learned to count in the same budget (6-13% at beats 5-16) and nothing beyond the trained range. Gradient had to find both the clock and the address inside the model; the graft brings the clock and hands over the address. More training may close part of this; it was not tried.

## Information

- **What the organ sends:** one address per word, log2(T) bits at most (which of T earlier places), and nothing about content. In "only at the now position" form it sends one address per cycle and still gets 96.1%.
- **What the organ keeps:** two entries, log2(9 · 11) = 6.6 bits, and it forgets everything else about the stream at each accent (the forgetting arithmetic of the vernier rings: a beat d out of p·q states).
- **In free writing** (the model continues the stream and the organ hears the model's own words, the round trip of L140): 43 of 45 cycles on the beat with the organ, 0 of 45 without, 0 of 45 with scrambled entries (3 word pairs × 5 beats × 3 cycles, the toy's recorded runs).
- **What the model saves:** its surprise over one whole cycle falls from about log2(d) + 10 bits to about 1-3 bits for beats up to 16 ([table](results/summary.md)). Alone, the model pays the full price of a word it did not expect, every cycle. Beyond a beat of 20 the graft's cost per cycle grows again (9.3 bits at 97), all of it at the base positions: about 0.1 bit of doubt on each of 96 quiet words. The port is not perfectly quiet.
- **Gain needs a floor and a ceiling.** Strength 6 is too weak for long beats (30% of cycles at 97 on the development pairs), 10 is right, 14-20 starts to hurt (75-80%): at high strength the heads look *only* there and lose what else they were reading.

## What is hand, what is grown, what is the model's

| piece | made of | status |
|---|---|---|
| two rings, sparks, entries | the genome's beat (pitches + entries, vernier/) | hand-written here in Python and JavaScript; not yet grown through `volumes/genome.py` (its fold cannot close odd rings) |
| "event" sense: this word differs from the first word heard | hand rule | named scaffold; a real sense would read the model's own stream |
| lag from the two entries | walk back to the first place where both rings agree | hand operation (the moiré door read as a distance) |
| port: blocks 8-11, strength 10, every head | two hand choices, picked on 5 development word pairs | not trained |
| which word to say | GPT-2's own heads | the model's |

## Not shown

- One model. GPT-2 small was the only pretrained model reachable from the cloud container; Qwen3 and SmolLM2 are untested, and their copying heads will sit in other blocks.
- One skill. Counting, adding as a rotation on the model's own number code, and the memory strip are not tried. The value port may be the right door for those; it was the wrong one here.
- The organ's sense is a hand rule on token ids, outside the model. Reading the event from the model's stream is the next join to test.
- Ordinary text: the organ is silent until it has heard two events, so it changes nothing there by construction; it has not been tried on text where the "event" is fuzzy.
- LoRA: rank 8, 1,200 steps, one learning rate. A longer or wider adapter may do better; this is a lower bound on what training can do.

## The browser runtime

`docs/graft/gpt2.js` is GPT-2 small in plain JavaScript (no dependencies, typed arrays, a key-value cache so each new word costs one pass). It has the same two graft points as the Python model: `add` (a vector into the stream entering any block) and `look` (a number on the attention score for any earlier position, per block). `bpe.js` is the tokenizer, `organ.js` the rings, `worker.js` runs them off the main thread.

- Checked against Python: `node graft/check_js.mjs` (4 cases, largest logit difference 7e-5, the same top word at every position; tokenizer 58 of 58 texts).
- Speed: about 0.2 s per word in Node and 0.26 s in headless Chromium on 4 cloud CPU cores.
- Weights: the page fetches `model.safetensors` (about 550 MB), `vocab.json` and `merges.txt` from `huggingface.co/openai-community/gpt2`, or takes the three files from disk. The fetch from Hugging Face could not be tested from the cloud container (the host is blocked there); the page was tested with the same files served locally.
- Not done: WebGPU, half-precision weights, and other architectures (SmolLM2 and Qwen3 need rotary positions, RMS norm, SwiGLU and grouped attention; the graft points would be the same two).

## Rerun

```
# GPT-2 small: config.json, pytorch_model.bin, vocab.json, merges.txt into $GPT2_DIR (default ~/models/gpt2)
#   https://huggingface.co/openai-community/gpt2  (in the cloud container: s3.amazonaws.com/models.huggingface.co/bert/gpt2-*)
pip install torch transformers
python graft/scout.py base; python graft/scout.py value; python graft/scout.py index     # development pairs
VALUE='{"layer": 1, "scale": 16}' TOKEN_SCALE=80 PERIODS=2,3,4,5,6,7,8,10,12,16,20,24,32 TAG=_a python graft/beat.py   # then _b 40,50,64 and _c 81,97
python graft/probes.py substitute|switch|heads|window
SEED=0 STEPS=1200 RANK=8 WORDS=pool TAG=_pool python graft/lora.py                        # seeds 0-2; WORDS=calib TAG=_calib for the 10-pair run
python graft/summary.py > graft/results/summary.md
python graft/js_reference.py && node graft/check_js.mjs
python graft/export_toy.py                                                               # docs/graft/recorded.json
```
