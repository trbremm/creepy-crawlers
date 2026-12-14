## 2026-12-14 03:25 — Prediction: an ironclad genome language, one registry and a growth rule


Owner, 03:22: `RESEARCH: How to grow the genome language in a scalable robust and consistent way. It must be iron clad language`. Session claude:9un2ls, Research Manager. Roles: one blind domain adviser (language design, fresh agent, saw only a self-contained brief with the six known failures and no repository); project reading, Treasurer and coordinator by the same agent as the manager (disclosed: three judgments from one head).

**Lookup** (`python lookup.py genome language schema vet card word`): L140 (a checker and a builder judge form, not meaning; confirm meaning by a round trip) is the lesson this work must turn into a mechanism. Open asks it has to serve: `debt/research/2026-12-13-body-card-needs-that-are-kept-states-order.md`, pool lead "six creatures written truthfully". No shelf part applies (nothing is trained here).

**State found.** Seven dialects, each with its own reader and no shared definition: body card (`autobrain/dna/schema.cue` `#Body`, read by `autobrain/design.py` + `gaits.py`), body shape (`bodygen/shapes`, read by `docs/bodygen/grow.js`, in no schema), pulse gene (`#Genome`, `volumes/genome.py`), vernier gene (`#VernierGene`, `vernier/grow.py`), lived genome (`pillbug/genome.json`, no schema), creature genome (`bestiary/genomes`, generated), and Codex's bud genomes (`volumes/*.cjs`, written by the hive). `cue` is not installed in CI, so the one schema that exists is checked on no machine but its author's. The designer also branches on prose: `"mirror" in layout`, `"direction" in layout`, `"distance" in sign`.

**Uncertainty worth resolving.** Is the drift a matter of missing discipline (one registry would fix it), or do the animals not share a vocabulary at this grain (then a registry only blocks truthful cards)?

**Two readings.**
- Adviser (blind), favourite A: a closed core with one word registry that everything else is derived from or checked against; dialects are views with a total translator. Rival B: tiny frozen kernel plus per-animal extension blocks, promoted after two animals use a word. Predicts B decays into private dialects. Would abandon A if truthful blind cards are refused more than a third of the time after two rounds, or if admitted words stay single-witness.
- Project reading: the repository already ran both by accident. Strict A is the bestiary's "bend" arm (89 forced changes, 0 lines regrown, 15 organs no animal has). B is today's cards: extra keys and a `cannot_say` list nobody reads. So the design to test is A with one honest hole: a `trial` tier with an owner and an expiry, and `cannot_say` kept as the place where a card says what it could not say, which no program may read.

**Design (before running).** `genome/words.json` is the one place a word exists (dialect, path, kind, type, meaning as "what it changes downstream", readers, witness, status, since). `genome/check.py` judges, in seconds, with no cue and no training: (1) closed world: every key in every genome file is a registered word or sits under `cannot_say`/`note`; (2) every word has a reader (its name occurs in a declared reader file); (3) observable: a minimal pair differing only in that word changes the designer's or grower's output; (4) golden outputs: old genomes grow byte-identical lines; (5) phantoms: lines no hand reference has do not rise; (6) say-back: the genome can be read back from what it grew, for the words where that is arithmetic. The growth rule is those checks plus two that need people: a blind witness and a second animal.

**Predictions.**
1. Census of the eleven body cards: at least 40% of distinct key paths are read by no program (they are comments in a formal coat).
2. Fewer than 30% of the keys outside `#Body` are used by two or more animals (the adviser's sign that B has already become private dialects).
3. Of the words `#Body` does declare, at least two are unobservable: flipping them changes no want line (my guesses: `head`, `tick_ms`).
4. Pending words: `gaits` and `arrive` (read by `gaits.py`, refused by the schema) pass reader and observable, fail second witness: admitted as `trial`, not core. `moved_by`/`keep` (PR 393, open): by that PR's own table they pass observable and blind, and fail the phantom check (37 false lines on six animals): `trial`, scoped.
5. The front door's "every 100 ticks became 10" is caught by say-back and by nothing else.

**What would change my mind.** Dead keys under 10% and shared keys above half: then the cards are already a shared language and a registry is overhead. Or the observable test passes every declared word: then form and meaning are closer than L140 says.

**Treasurer (same agent).** Cheapest credible step first: the census is a 30-line script on files that exist. If it contradicts prediction 1 and 2, stop and write that up instead of a spec. Budget: about two hours, no training, one adviser call used (56k tokens), no further agents planned.
