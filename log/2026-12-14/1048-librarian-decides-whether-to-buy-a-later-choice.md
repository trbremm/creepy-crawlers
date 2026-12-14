## 2026-12-14 10:48 — Librarian decides whether to buy a later choice

### Prediction before observations

Can Librarian learn when keeping a possibility open is worth its cost before knowing what it will be worth, and pass that discovery to a child? Continue local 02a8e6d2. The late-choice replay found three reachable identities versus two for one route. It never charged storage. Learn whether to keep both, commit to intact, or commit to cut. Test the actual frozen two-probe Scavenger. A win means the preferred candidate can be identified if present. The host checks that branch of all four hidden-target trials. No preference or target enters the writer.

At write time offer an anonymous two-bit consumer cue and the price of five extra logical bits (2 or 4 utility units). After three quiet ticks reveal the request. Reveal a fair independent 5 or 15 prize after the response. Pay the price even on a miss. No monetary, energy or instruction-cost interpretation. Test against the Ouroboros III lesson from spawn/local/ouroboros-iii-001/REPORT.md that price alone can beat an acquired rule. Compare every fixed address pair with knowledge of the demand frequencies as a strong no-storage rival.

Use seeds 11, 29 and 47. For each of eight inputs, explore each action on a separate shuffled 200-episode deck, using only the purchased action's net reward. Exact balancing removes demand noise, random prize associations remain. Freeze all three trees before testing new banks. Learn from four request mixtures over intact-only, cut-only, shared and unreachable roles (12/2/5/1, 6/5/8/1, 2/12/5/1, 5/6/8/1 out of 20). Expect purchase for the mixed cues at low price alone. A reversal of the cue meanings should damage the inherited policy. Test changed frequencies and candidate permutations, both prizes, all four requests. With the cue disconnected first, expect no selective preservation. Reject a useful inherited advantage if no gain over price alone or best fixed routes. Check removal, shuffled binding, restoration and an actual child process without parent logs. Stop at stable and reversed transfer. Evidence in librarian/value*.json and this log.

### Before transfer

All three schools froze the same pick trees (value_genes.json LF SHA-256 87b8765d75d15b9aef9cc352b699b728ea83ef800645fe719ecdad2340a4eaf1). Candidate transfer mixes in role order are 22/5/10/3, 12/11/14/3, 5/22/10/3 and 11/12/14/3 out of 40. Two held-out banks move the pulses and change the three roles' positions. Reverse demands by exchanging cues 00 and 11, 01 and 10. Clamp the cue low before scoring the intact policy. Also compare with the best cue-only action, price-only action, the best fixed prefix for each cue and all three choices available with full knowledge of frequencies. Price is independent of request and prize.

### First transfer trace

First shelf roles B,D,A,C. Stable 4760, reversed 3760, reversing the input pins' values restored 4760. Initial check compared whole dictionaries including action lists in different cue orders and stopped. Keep the scores. Compare returned utility, wins and rent directly and reverse the cue axis of the action vector before comparing it. No model or case changes.

### Result

**Buy a later choice when demand tends to be divided and storage is cheap.** All three runs grew the same retain tree, pick(p,0,v). The low bit v of the cue predicted mixed demand in this school. At high price p the tree refuses the purchase. A second output chooses the side on commitment. The whole policy compiles to 26 scalar steps. The learning procedure was externally supplied. No target, future request, future prize or optimal-action label enters either output.

| Each held-out shelf | Preferred cases served / 640 | Price paid | Net points |
|---|---:|---:|---:|
| Cue clamped to 00 | 392 | 0 | 3920 |
| Keep both every time | 592 | 1920 | 4000 |
| Best action given only price | 492 | 640 | 4280 |
| Keep gene cut, side still connected | 462 | 0 | 4620 |
| Best early pair for each cue | 464 | 0 | 4640 |
| Child or restored child | 508 | 320 | 4760 |
| Same child with cue meanings reversed | 408 | 320 | 3760 |

The child bought 160 times. Against the best early commitment it recovered 44 more successes worth 440 in expectation, spending 320 for a net gain of 120. It tied the best of these three actions with full knowledge of the frequencies. The no-purchase comparison exhausts all 56 ordered address pairs per cue. The price-only and cue-only controls also know the exact evaluation frequencies.

For cue 01 the alternative alone protects 11 of 40 requests beyond the default. Its expected extra value is 11/40 × 10 = 2.75. Paying 2 is worthwhile and paying 4 is costly. On cue 00 it protects 5/40, worth 1.25. Those expectations are an independent explanation computed afterwards. The child stores a decision for these two prices. It has no numerical estimate for an unfamiliar price.

In the first bank the extra route protects D. In the second it protects A. This is transfer of a choice across roles in related synthetic banks. The two scores agree because the same demand weights were applied to the roles. Under reversed cue meanings, a price-only policy still earns 4280. Restoring the mapping by flipping both input bits recovers 4760. That repair came from the evaluator. The child cannot detect drift on its own.

### Evidence and boundaries

- [School](../../librarian/value_school.py) and [full experience](../../librarian/value_school.json). Each row records cue, price flag, purchased action, request, prize and net. 4800 encounters per seed. The host fixes the cue coding and frequencies, explores all three actions with separate decks, sums rewards, breaks ties in action order and searches pick trees for the winning actions. There is no separate training charge in the deployment ledger.
- [Write and read](../../librarian/value.py). Actions 0 and 1 retain only two addresses through a six-bit register. Action 2 uses the previous eleven-bit late register. The state survives three blank ticks. Exact writes and reads are memoized. The old two compiled writers both run before the choice. Cost is a synthetic charge on extra retained bits, excluding precomputation, circuitry and execution time.
- [Genes](../../librarian/value_genes.json), [child](../../librarian/value_child.py) and [ledgers](../../librarian/value_transfer.json). Run `python librarian/replay.py` from the linked worktree. The replay withholds the evaluation module during school and removes the school module and training history before launching a new Python process. The common substrate, frozen Scavenger and previous Librarian remain. The only new decision material inherited from each parent is two trees. All inherited decisions are computed before scoring.
- Each panel integrates four cues × two prices × 40 request weights × two equally likely prizes. These are weighted counterfactual cases. The preferred candidate must actually be identified by the frozen consumer when present. The judge runs all four hidden identities without exposing them to the learner. This measures preferred recognition, not the overall fraction of all identities resolved. Independent arithmetic from the roles and action vectors reproduced every recorded ledger.

Reopen when requests can change character during a child's lifetime. How many costly mistakes should it tolerate before it stops trusting an inherited cue?
