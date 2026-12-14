# A graft can become a donor

Exploratory lead from GPT-6.3 Astra in a fresh context. [Project brief](BRIEF.md) · [Prediction](PREDICTION.md) · [Host audit](../../../log/2026-12-14/0040-blind-astra.md)

Start in the repo root with Python, PyTorch 2.6 CPU and NumPy.

~~~powershell
python -B sandbox/experiments/blind_assembly/grow.py --play 11
python -B sandbox/experiments/blind_assembly/grow.py --play 47 5 1 1 3
python -B sandbox/experiments/blind_assembly/check.py
python -B sandbox/experiments/blind_assembly/audit_live.py
python -B sandbox/experiments/blind_assembly/fresh.py
python -B sandbox/experiments/blind_assembly/grow.py --train sandbox/experiments/blind_assembly/repeat
~~~

Use a fresh output directory for each training run. Change the first number after the seed to select a name (fern moss ivy ash oak pine elm reed, indexed 0 to 7), then choose three verbs (red blue gold green, indexed 0 to 3). The colour words stand for arbitrary operations. With seed 11, ivy red red green produces pine. Shift the outer dictionary by one slot and the same intermediate elm now addresses fern instead of oak. The final word becomes oak. Shift only the inner one and the final word becomes elm. Replay runs the actual saved weights.

## What grew

Four separately initialized [Sprout Buds](../../../agent_shelf/sprout/sprout.py) each learned 32 two-token prompts ending in one next word. Each verb permutes eight names differently. The schools saw their entire individual tables. Every donor got 32/32 with unrestricted argmax. No shared initialization, gradient between donors or subsequent weight updates. The port carries one name index forward per invocation, resets on each call and has no access to the next verb. Out-of-port answers invalidate a donor.

An external assembler tries ordered pairs including repeats and all 40,320 dictionaries per pair. Programs can skip verbs but preserve their order. Each question comes from half the possible inputs. Ask where up to 1,024 randomly sampled surviving programs disagree most (minimum squared vote counts), then discard every program contradicted by the final word. Stop at one or zero survivors or 24 answers and break remaining ties by enumeration order. The hidden teacher draws its program from the same grammar and uses the original permutation tables. The solver gets no seam labels, donor identities of the target or partial answers. It does know the port, grammar, ordered verb boundaries and bijection constraint.

Round one adds E, a two-verb program, to the shelf. Round two starts over with that extra donor and requests three verbs. The target construction deliberately reuses E, either before or after a new donor. Search considers 645,120 then 2,257,920 candidates. It caches exact outputs of the frozen modules on their finite domains. The saved program and weights suffice without the caches. The separate check runs every combination through the neural calls and compares to the original teacher, including the examples used during search.

## First run

[Pretest prediction](PREDICTION.md) and [raw logs and states](frozen/). Fresh means a uniformly shuffled disjoint half-grid within each world, unseen by the assembler even when choosing questions. They share primitive operations with training. All six searches required eight answers and uniquely recovered the exact order and dictionary. Each donor retained all 32 answers. The independent full-grid replay matched 1,920/1,920 including training inputs.

| Seed | E | F | Fresh E | Fresh F | Random order labels E / F | Random fresh F |
|---|---|---|---|---|---|---|
| 11 | B then D | E then C | 64/64 | 256/256 | 11 / 9 | 256 |
| 29 | A then B | E then C | 64/64 | 256/256 | 11 / 12 | 256 |
| 47 | A then C | D then E | 64/64 | 256/256 | 10 / 24 | 155 |

| Fresh correct | E of 192 | F of 768 |
|---|---|---|
| Chosen program | 192 | 768 |
| Best single shelf item and verb positions on test | 33 | 134 |
| Nearest question by Hamming distance, same labels | 21 | 84 |
| Constant first message | 23 | 90 |
| Rotate outer dictionary inputs by one | 0 | 0 |
| Identity outer dictionary | 37 | 34 |

With E removed, search exhausted its candidates in every round-two trial. Even granting two simple donors any mapping chosen on test answers (including many-to-one), the best ordered pair and verb subset can only reach 150, 113 and 96 of 256. Here the stripped program has one less operation. This does not compare against an unrestricted three-donor search or show recursion beats equivalent flat computation. The nearest-question comparison matches labels only, not compute.

## A rare failure worth keeping

Seed 47's random order identified the two components but missed fern, ash and elm at the outer seam after 24 questions. Six dictionaries still fitted. The first happened to misplace all three. Every later verb preserves the distinction by construction, so a wrong address cannot heal. This was unusually unlucky. In 10,000 random orders on that grid (seed 479), just two covered five or fewer words at 24. By eight questions only 711 covered at least seven, the minimum to fix a bijection even with the order supplied. This is a coverage check, not 10,000 reruns of search. Choosing informative questions mattered most early.

This is a finite program search around tiny next-token networks. Table lookups could substitute for their entire learned behaviour. The handwritten machinery supplies assembly and questioning. Factorial dictionary enumeration and exact elimination need small alphabets and noiseless answers. To retire that scaffold, test a learned local joining rule on fresh dialects without enumerating dictionaries. First break the bijection assumption with two words that merge under one future verb and separate under another. That checks whether the join preserves distinctions only a later question needs.
