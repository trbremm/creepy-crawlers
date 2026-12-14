# What did the language training buy?

[Goal alone](CLEAN_BRIEF.md) ? [Astra's findings](astra_7bd319.md) ? [Original results](astra_7bd319.json) ? [Host check](audit.txt)

From this directory run `node astra_7bd319.cjs` for the experiment or `node audit.cjs` for the exact replay and paired control. Node 22.17.1, no packages. The check compares all 32 seeds with the saved results before repeating with zero language training steps.

| Language training | Game nouns | Alternate nouns |
|---|---:|---:|
| 12,000 updates per model | 127/128 | 127/128 |
| None | 121/128 | 34/128 |

Each model learns to predict a verb from a noun. Dog and hound usually precede barks. The game uses dog, bird, fish and cow on one side and chien, oiseau, poisson and vache on the other. The transfer test replaces both lists with alternate nouns that shared the same local verbs during language training. Finches and birds are grouped by the synthetic task. There are four categories across 32 pairs, never 128 different animals.

Try seed 29. Read held.enc in animal order and held.dec in symbol order, starting at zero. Dog and cow both send 2. Symbol 2 selects dog, so cow loses. The private code lives in two new linear heads. Language training helped the code work on other words. A referee supplies cross-language category agreement through success feedback.

The first launch received project instructions automatically and was stopped. The replacement ran in an empty directory outside the project. It reported incidental metadata including unrelated command approvals, no lab guide or previous experiments. Its editor failed, so the host recovered the source and results from its attempted write and verified them locally.
