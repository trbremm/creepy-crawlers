## 2026-12-14 10:39 — Librarian keeps a choice until the request arrives

### Prediction before intervention

[Open card](1012-next-card-librarian-receives-a-late-preference.md). Can Librarian keep two tied organizations until a later consumer says which distinction matters? Work locally on 4af28c4f. A preference is a desired candidate to recognize if present. It arrives after indexing, before any probe, independently of the actual target. No early preference or hidden reply enters the writer.

First disconnect the request and compare B and D at fixed target. Predict identical probes. A late selector (basis/atlas.md) with one stored minority identity and both second addresses should switch 1 to 6 for B and restore 1 for D. Swapping the association should lose both. A rival is that an unrestricted fixed order starting with D and B can win both at the expense of C. Therefore test every preference against every target and all fixed two-address prefixes. Expect three of four preferences served versus at most two fixed, no increase in unweighted wins. The remaining candidate has no singleton question.

Use the original witness, then reverse candidate positions and permute rows by 4,0,2,1,3,6,7,5. Freeze before both. Keep the original consumer and two-probe cap. Stop there. A missing benefit on the second arrangement would suggest a memorized identity.

### Results

The first disconnected run with B hidden bought addresses 0 then 1 for both requests. The replies were zero twice, leaving A and B. With the late reader connected, requesting D still leaves that tie when B is hidden. Request B and the second question becomes 6. The answer is one and B is alone. The target did not change.

Each entry below lists preferences served. A preference counts if the requested candidate can be identified when present. We crossed all four requests with all four actual identities. The hidden identity never entered selection.

| Wiring | Original | Reversed candidates and reordered rows |
|---|---|---|
| Request wires clamped low | C D | A B |
| Fixed second organization | B C | B C |
| Store both and read late | B C D | A B C |
| Swap second addresses alone | C | B |
| Replace the stored tag alone | C | B |
| Restore the original association | B C D | A B C |

Every row gave 8 wins in 16 trials on each shelf. The late advantage is the diagonal of that request-by-target table, 3/4 versus 2/4. No single execution identifies three machines. A fixed pair of addresses 1 and 6 really does handle B and D at the expense of C. Checking all 56 ordered pairs per shelf was necessary to rule out a fixed solution for all three. No question splits two against two, so the frozen fallback can only buy the first two addresses unless it finishes earlier. On the original shelf A shares the majority answer everywhere. Two questions can eliminate at most two of its three rivals.

### How it remembers

[late.py](../../librarian/late.py) takes the two actual compiled address writers from the first study, intact and with the cross comparison cut. They agree on the first question. The host checks distinct addresses and a singleton split on the alternate second column. A tiny school learns which candidate that column singles out. It tries 16 synthetic columns × four identities and uses Scavenger survivor feedback plus three supplied pairwise differences. Search yielded 00000001, a two-pick tree testing whether all three comparisons differ.

The generated register uses 11 logical bits. Nine hold the common address and two alternatives. Two identify who is alone on the alternative. The volume compiler schedules 443 scalar steps per tick in addition to the upstream writers. At the write tick the request ports are zero. During three quiet ticks and the final read, all address and response inputs are zero. The same saved state is read for every request. Its delayed cells remain unchanged. The inherited equality gate tests the two request bits against the tag. A hand-wired selector routes the retained address. The external host appends unused addresses and runs frozen Scavenger with its original two-probe cap.

This is a fixed-input replay on one witness and one permutation. These cases share a common first singleton and two different later singleton identities. There is no evidence that the rule handles arbitrary pairs of organizations. The investigator chose to preserve the tie and supplied the memory wiring. The acquired component identifies a beneficiary. Whether the organism can learn when paying to keep an alternative is worthwhile remains open.

### Replay

Run `python librarian/replay.py` from the local branch root with the pinned Scavenger Git object available. [Saved evidence](../../librarian/late.json) contains the register genome, lessons, fixed pairs and all target paths. Compare witness.arms.late.trials[1].traces[1] with trials[3].traces[1]. Identities 0–3 denote A–D. Addresses are zero-based in the rearranged bank.
