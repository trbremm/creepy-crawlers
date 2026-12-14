## 2026-12-14 12:15 - One question locates a slipped seam until the shift changes

Ask **elm green blue blue**. Listen for pine. Every frozen assembly says pine if only the inner dictionary slipped +1. None says pine for any of the other three menu states.

| Seed | Intact | Inner +1 | Outer +1 | Both +1 | Both compensated | Inner +2 challenge | Outer +2 challenge |
|---|---|---|---|---|---|---|---|
| 11 | ash | pine | reed | ivy | ash | reed | oak |
| 29 | ash | pine | reed | ivy | ash | oak | fern |
| 47 | elm | pine | oak | moss | elm | ash | fern |

### What transferred

[Dreamwalker's separate](../../docs/dreamwalker/mind.js) looks for any column where surviving explanations disagree. That weak test accepts **fern red red red**, but hearing ash there still permits inner and outer. I adapted the operation to require that every word leave one possible fault label across all compatible worlds. This borrows [Symbiont's](../../symbiont/diagnose.py) exhaustive comparison and [Scavenger's](../../scavenger/README.md) warning about singleton answers. I read those sources and wrote a new check. No learned investigator or internal representation moved between systems.

[Replay](../../graft_diagnosis/replay.py) with `python -B graft_diagnosis/replay.py` from the project root using NumPy and CPU PyTorch. Compares [evidence](../../graft_diagnosis/evidence.json) on rerun. Source [blind assembly](../../sandbox/experiments/blind_assembly/audit_live.py) at bae096e120b9a4f2807fb958dfff343ea504994f. I used the saved plans, dictionaries and Bud weights to generate final words, with each selected index displaced before dictionary lookup. No teacher or retraining. The observer groups only labelled public responses and then looks up the test word. Calibration costs 512 prompts x 4 labels x 3 seeds = 6,144 replies. The test replays selected prompts in a separate call to the same frozen models. These are fixed inputs on known worlds. There is no fresh-world estimate.

### What the words reveal

- Control first. Correctness against intact merges both single faults on every prompt, 0/512 matches apiece per seed. Two faults together recover 96, 32 and 64 matches respectively. Seeing a correct word can hide damage.
- Knowing which seed's table to use leaves 164/512 common one-question solutions. The first is prompt 36, fern gold blue red. With seed hidden only **437** (zero based, table above) works, overturning my prediction. One fixed question suffices for 12/12 replayed cases. Zero cannot separate four labels. No adaptation needed.
- Compensating each shifted dictionary by rolling its entries +1 restores 512/512 for all three interventions in all three worlds. Intact and compensated are indistinguishable even on the full domain.
- Challenge after selection. Hidden seed and inner +2 yield outer, outer, intact. Outer +2 yields outer, unknown, unknown. Even with seed known, prompt 36 mistakes seed 11 inner +2 for both and outer +2 for inner. These are collisions at selected prompts. They do not prove a full-domain equivalence. A novel fault can elicit a familiar reply.

For #176 and Dreamwalker, keep the executable check as a finite example of a diagnostic question. Use it only with its declared menu. The surprise led back to Scavenger's challenge of apparently unique survivors. [Next card](1215-next-graft-diagnosis-challenge.md) asks how to detect the impostor. No pool verdict. One worker chose and assessed the test without a fresh reader. About four minutes through replay including setup, one CPU thread, no training.

<!-- came back -->
**Came back.** Each clause of the card ([card](1214-prediction-graft-diagnosis.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Can the understanding of one computational architecture be transferred to another? | What transferred, public separation check and source boundaries |
| 2 | can an observer tell WHICH seam slipped in a nested language graft from final words only? | Opening table and What the words reveal |
<!-- /came back -->
