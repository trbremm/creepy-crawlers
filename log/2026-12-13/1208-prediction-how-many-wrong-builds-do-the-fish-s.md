## 2026-12-13 12:08 — Prediction: how many wrong builds do the fish's clashes catch

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L60 A clash that the right build and a merging control both pass cannot choose (the fish's decode clash passed with both wants on one carrier). **Do:** run every sheet's clashes on the board AND on it
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Thread "Apply hive research to the compiler" (owner 12-13 12:06 Amsterdam: `RESEARCH: how can the IR and compiler benefit from the llm hive research (and the workflow research)`). Research manager, working alone (no advisers started: the check is cheap and deterministic; judgments below are all mine).

**Question.** The hive found that a test both candidates pass cannot select (L56, L60), and that agreement is not correctness (L55). The ladder now carries clashes for that reason. But nobody has measured how many *wrong* builds the clash suite rejects. Software testing has a standard measure for this, the mutation score: make small plausible wrong builds and count how many the tests kill. If the fish's clashes kill few, the ladder's contract is weaker than it looks.

**Lookup.** `python lookup.py mutation clash suite wrong read`: nothing. Title reflexes: L60 (run clashes on board and merging control), which is a mutation test with one mutant; this extends it.

**Design.** Board `volumes/held/fish_twowant2.json`, sheet `volumes/ladder/twowant2.sheet.json`, `volumes.clash.clashes()` unchanged. Thirteen hand-made mutants of the board, each a plausible error with a named origin, plus one no-op control:
- M1 swap s and v at the cord input (role swap, L56). M2 swap s and v at one joint (joint5).
- M3 modulate's quarter-turn delay 4→0; M4 demodulate's vigour quarter-turn 4→0 (L43's real missing delay).
- M5 steer gain at the joints sign-flipped (turn away). M6 decode5 reads joint 0's clock copy (wrong index). M7 joint5 bends on joint 6's clock copy (off by one phase).
- M8 decoded steer gain 2→1. M9 vigour offset −3/4→0. M10 modulate gain 1/2→1 (range adapter dropped, L61). M11 bend amplitude gain 2/5→1/5. M12 joint5 hears joint 0's decoded vigour (near-equal).
- M13 clock part ring7_wave_invert_s3 → s2 if a d1 strip export exists (L43's real wrong checkpoint).
- C0 control: an identity scale_dip ×1 inserted (equivalent; must survive).
Second arm, same mutants: replay of the correct board's own output trace (s, v step inputs, 200 ticks, tolerance 1e-9) as the reference. It should kill everything that changes behaviour at all, including harmless ones, and cannot tell a legitimate alternative build from a wrong one.

**Predictions (before running).** Clash suite kills 8 to 10 of the 12-13 real mutants. Likely survivors: M7 (one joint one tick off), M11 (amplitude halves but bend clash may still hold sign), M12 (vigour 0 vs 5 joints differ little in steady state). Control survives both arms. Trace replay kills every real mutant. Would change my mind: suite kills ≤ 6 (the contract is weak; a mutation score must gate) or 13/13 (the suite is already adequate; recommend it as a regression check only).

### 12:16 result (written into this entry; the follow-up prediction is below it)
`python results/ir_hive/clash_mutants.py` (results/ir_hive/clash_mutants.json; ~5 min, deterministic, one board). Clash suite killed **9 of 12** mutants; the identity control survived both arms; the board's own trace killed all 12 (max diff .049 to .998).

| Mutant | Clash suite | Row that killed it |
|---|---|---|
| M1 swap s/v at cord, M3 modulate delay 0, M6 decode5 wrong clock copy, M10 range adapter dropped | killed | carry_steer + carry_vigour |
| M4 demod vigour delay 0, M9 vigour offset dropped | killed | carry_vigour |
| M2 swap s/v at joint5, M5 steer sign flipped, M11 bend amplitude halved | killed | bend |
| **M7 joint5 bends on clock copy 6** | survived | |
| **M8 decoded steer gain 2→1** (steer arrives .20-.25 instead of .41-.49) | survived | |
| **M12 joint5 hears joint 0's vigour** | survived | |

Prediction 8-10: hit (9). Predicted survivors M7, M11, M12; actual M7, M8, M12 (M11 was caught, M8 was not: one miss).

**Why they survived (read off the rows, not guessed):**
- M8: carry_steer's interval is [.2, .6] for s = .4. It checks the sign, not the size: any steer gain from about ½ to 1½ passes. A clash interval accepts a family of readings.
- M7: the bend clash clamps `y`, `s_k` and `v_k` to **the same value on every joint**. A joint wired to the wrong clock copy reads the same .5. This is L56 again inside the clash tool: equal inputs never expose a swap. The sheet format cannot say otherwise: `_sits` takes `v[0]` of a list, so a ring situation is one number for all elements.
- M12: at tick 40 the vigour has settled to the same value on every joint, so hearing joint 0's copy only differs in transit (arrival tick). No row reads when each joint receives the change.

**Follow-up prediction (12:16, before running).** Two sharper rows, checked by a small probe in the same script (clash.py unchanged): (a) bend with a ramp clock, y_i = (i − 5.5)/10, v_k 1, s_k 0, expect each bend_i in 0.4·y_i ± .01; (b) carry_steer at s = ±.4 with interval ±[.3, .5]. Predict (a) kills M7 and nothing that the suite passed before on the true board; (b) kills M8; M12 still survives (needs an arrival-time row). True board and C0 pass both.

### 12:22 follow-up result
`python results/ir_hive/clash_sharper.py` (results/ir_hive/clash_sharper.json). True board and C0 pass both rows. Ramp-clock bend kills M2, M7, M11 (M7 newly). Tight steer kills M1, M3, M6, M8, M10 (M8 newly). M12 survives both, as predicted. Suite plus the two rows: **11 of 12**. All three follow-up predictions held.

**What it says.** The clash rows were built from the hive lessons, yet the clash tool's own inputs repeat one of them (L56: equal inputs never expose a swap) and its intervals accept a family of gains (the arithmetic agreement trap of L55 in miniature: a loose test agrees with wrong builds). A suite is judged by the wrong builds it kills, not by the right build passing. The last survivor (a joint hearing another joint's copy) differs only in when a change arrives, so it needs a row that reads arrival time.

**Limits.** One board, one sheet, 12 hand-picked mutants (I wrote both the mutants and the sharper rows, after seeing which survived: the 11/12 is development evidence, not a fresh test). The trace arm's 12/12 is by construction. M13 (wrong clock checkpoint s2) was not run: no d1 strip export of ring7_wave_invert_s2 exists.

**Next.** Recommendations to the IR and compiler threads (volumes/RESEARCH_hive_for_ir.md): automatic standard mutants per board (`clash --mutants`), per-element ring situations, magnitude-pinning rows, arrival-time rows. Fresh test of the idea: generate mutants automatically on a second sheet the rows were not tuned on.
