# Which way does a word reach?

[Filter the word map](word_map.csv) by candidates. Try branch, association,
modifier or connector. Keep several readings when a word points both ways.
In "strong enough" the modifier looks back. In "enough supplies" it
looks ahead. In "warm or cold" the connector can relate both sides.

Run locally in this worktree. No external model or account needed.

~~~powershell
python -B -m ouroboros.wordmap --details never enough if or
python -B -m ouroboros.wordmap --phrase "either choose red or choose blue"
python -B -m ouroboros.wordmap --phrase "not only red but also blue"
python -B -m ouroboros.reflex
~~~

## Reading the map

Each row aggregates a case-folded form. Previous and following count
whether its syntactic head lies earlier or later, at any distance.
Root has no head. Modifier columns restrict these counts to amod, advmod,
advcl, acl, aux, det, nummod, cop and discourse, including their subtypes.
These broad candidates include determiners and auxiliaries. Outer columns
follow a connector's head up one more attachment for cc, mark and case.
Bridges count instances where the two heads straddle the word. Compare
[coordination](https://universaldependencies.org/u/dep/cc.html) and
[clause markers](https://universaldependencies.org/u/dep/mark.html).

The compressed table keeps joint counts by form, lemma, part of speech,
relation and directions. The summary uses observed syntactic groups and
handwritten candidate meanings from the form and most frequent lemmas.
A rare use can add a syntactic group. Filter on counts before generalizing.
No semantic gold, measured effect size, logical scope or learned gain is
implied. Unresolved means no candidate here. New words remain open.
The phrase search separately suggests 36 contiguous expressions and seven
paired constructions. Positions are zero-based, end exclusive. Pairs
are possibilities and may overlap. No nesting or scope resolution.
The atlas supplies no inputs to the animal.

## Data credit and reproduction

word_roles.tsv.gz and word_map.csv are derived from the
[Universal Dependencies English Web Treebank, r2.15](https://github.com/UniversalDependencies/UD_English-EWT/tree/4dc8e10cf32352e11ab2c46e024b19853b91546e)
by the [UD English EWT contributors](https://github.com/UniversalDependencies/UD_English-EWT/blob/4dc8e10cf32352e11ab2c46e024b19853b91546e/README.md).
The source and these two derived data files use
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Changes include filtering, lowercasing, counting, directions and proposed
roles. No endorsement implied. Only aggregates ship here.

Place the three original en_ewt-ud-{train,dev,test}.conllu files from
that revision together in a folder. To rebuild with SHA-256 checks run

~~~powershell
python -B -m ouroboros.wordmap --build FOLDER --export ouroboros/word_map.csv
~~~

Only integer-ID tokens with alphabetic ASCII spellings and lemmas
(including internal apostrophes, hyphens and simple clitics) survive.
Exclude proper nouns, X, symbols and punctuation. This omits many forms.
The test-only direction check uses training counts for the same spelling
on modifier and link relations. It abstains for ties and absent forms.
The published descriptive map pools all splits and must stay outside
blind evaluations. See the [experiment](../log/2026-12-19/0056-ouro-reflex.md).
