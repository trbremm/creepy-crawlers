## 2026-12-14 03:29 — Genome organ grafted into a frozen small LLM: results


Results for the [prediction entry](../2026-12-13/2231-genome-organ-grafted-into-a-frozen-small-llm.md). Write-up: [graft/README.md](../../graft/README.md). Tables: [graft/results/summary.md](../../graft/results/summary.md). Toy: docs/graft/. Evidence level: one frozen model (GPT-2 small), fixed-input replays plus a small closed loop where the model's own words feed the organ.

**Commands** (CPU, cloud container, GPT-2 from the old Hugging Face S3 bucket): `graft/scout.py base|value|index|index2` (development pairs), `graft/beat.py` in three parts (`TAG=_a/_b/_c`, `VALUE='{"layer": 1, "scale": 16}' TOKEN_SCALE=80`), `graft/probes.py substitute|switch|heads|window`, `graft/lora.py` (`STEPS=1200 RANK=8`, `WORDS=pool` seeds 0-2, `WORDS=calib` seed 0, and one 300-step rank-4 run kept as `lora_300steps_seed0.json`), `graft/export_toy.py`, `graft/js_reference.py` + `node graft/check_js.mjs`.

**Numbers** (540 test streams per arm: 10 word pairs × 18 beats from 2 to 97 × 3 starts; whole cycles right).
- No graft 4.1% (24% at beats 2-4, 0 beyond). Accent surprise 7.1 bits.
- Value port, perfect "now" × shared direction (best development setting: block 1, 16×): 15.6%. At every layer and four scales on the development pairs it never passed 30% of cycles.
- Index port, rings 9 + 11: 96.7%. Counter with 101 cells: identical on 540/540 streams. True period: identical. Rings 4 + 5: same up to 16, 0 beyond 20.
- Controls: scrambled entries 4.1%, wrong distance 3.8%, random place 3.7%.
- Value port told the word (last layer): 96.4%.
- LoRA, any words, 3 seeds: 29-39% at beats 2-4, 6-13% at 5-16, 0 beyond. LoRA on 10 pairs: 100% on its own pairs up to a beat of 8, 2% on new words at 5-16.
- Swapped word: said by the grafted model 114/120, the usual accent 0/120 (bare: base word 114/120).
- Beat change: newest match 0.98, 0.96, 0.95, 0.96, 0.96 from the 2nd cycle; every match 0.05-0.13; bare 0.
- Window of one beat: graft 30/30 cycles, bare 0/30.
- Heads, look-back given to one head: best 9.9, 7.2, 8.11, 6.9, 7.10, 10.0.
- Free writing (the toy's recorded runs): 43/45 cycles with the organ, 0/45 without, 0/45 scrambled.
- JavaScript model: 4/4 cases within 7e-5 of Python, tokenizer 58/58; page tested in headless Chromium with the weights served locally (the Hugging Face fetch itself could not be tested from here).

**Against the predictions.**
1. Bare model keeps short beats only: right (accent surprise 5.4 bits at 8, 12.8 at 97).
2. A "now" bit through a shared direction removes half the surprise at layers 5-9: **wrong.** It removed about half the bits only at block 1 with a 16× push and got few cycles right. Both advisers and I expected the middle layers to turn "now" into the word. The domain adviser's mechanism (the copying heads supply the word) was right; the door to it was not a direction but the address.
3. Rings = counter, scrambled and shuffled fail: right. Random direction was not run as a separate arm (the layer-0 direction is positional noise and behaved like the others).
4. LoRA fits its periods and fails beyond: half right. On its own words yes; on new words it did not even fit the trained periods. I did not predict that.
5. Information: the organ sends an address (up to log2 T bits), not 1 bit; the model's saving per cycle is about log2(d) + 10 bits down to 1-3 bits for beats to 16. The base positions leak about 0.1 bit each at long beats, which I did not predict.

**Odd or weak.**
- The index port came from a pivot after the Treasurer's stop condition was met for the value port (oracle under 25% of cycles). Layers 8-11 and strength 10 were picked on the 5 development pairs; the finer sweep (`scout_index2_partial.txt`) was cut short and is only a partial printout.
- The first full run was killed when the machine paused; rerun in three parts. `scout.json` from the first scout (HF hooks) was replaced by `scout_value.json` from the plain forward pass.
- The LoRA budget is small. The claim is "in this budget", not "training cannot".
- Adviser exchange after the result was not run (usage limit); the comparison of their predictions is above, by me.

**Effort.** About 3 h of wall time across two pauses of the machine, CPU only, two adviser agents once (about 150k tokens, estimate). Treasurer's allocation was 5 h gated on the oracle probe; the gate fired and the pivot used the remainder. The second skill (adding as a rotation on the model's own number code) was not started: debt item.

**Next.** (1) The same graft in a model the browser can hold more cheaply (SmolLM2 or Qwen3: find its copying heads with the one-head probe). (2) A sense read from the model's stream instead of token ids. (3) The second skill, where the value port may be the right door: numbers as rotations on the model's own number code. (4) Grow the two rings through `volumes/genome.py` once it can close an odd ring.
