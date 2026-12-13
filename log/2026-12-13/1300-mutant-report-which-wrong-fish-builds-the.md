## 2026-12-13 13:00 — Mutant report: which wrong fish builds the clashes cannot see

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L71 Clashes can pass wrong builds: the fish's killed 9/12 wrong boards; a ring clamped to one value hid a joint on the wrong clock copy, a sign-only interval passed half the steer gain. **Do:** count 
  lesson L60 A clash that the right build and a merging control both pass cannot choose (the fish's decode clash passed with both wants on one carrier). **Do:** run every sheet's clashes on the board AND on it
  reflex L02 (you changed added line matches ~gains?_) A board's gains are tuned around one part's quirks. **Do:** re-school the gains with the new part in the loop before judging a swap (field adders in the biped: ½x fixed, 1x worse u
  reflex L98 (you changed added line matches ~product|mult_|correlat) A cell that hears and speaks only through arrow ports cannot make a·b or a²: with a round base its map is odd (miss 1.00, 3 seeds). A read-out of harmonics 0-2 on 4 ring slices mak
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Suggestion (1) of the hive-for-IR thread (volumes/RESEARCH_hive_for_ir.md, PR 309): judge a clash suite by the wrong builds it kills, generated from the board, report-only.

**Lookup and reuse.** L71 (hand mutants: 9 of 12 killed) and L56 (equal inputs hide swaps) are the lessons; reused their mutant ideas as generic rules instead of hand edits.

**Prediction.** The generic mutants will kill most of the 12 hand mutants' kinds; survivors will cluster in demodulator timing and in joints that see shared values.

**What was run.** `python -m volumes.clash volumes/ladder/twowant2.sheet.json volumes/held/fish_twowant2.json --mutants` (sheet 8130aba457a0). Mutants from structure: per node group (want__label__tag) the first literal negated and doubled and the first delayed link set to 0 and +1; for each family of indexed uses (joint0..11, decode0..11) the middle member's same-typed inputs swapped and its indexed inputs read from the next index. 67 generated, 3 refused by the compiler, 64 run. Output: results/compiler/clash_mutants_twowant2_sheet8130aba457a0.txt. Tests test_clash.Mutants (2).

**Numbers (one fixed board, a wiring check).** Killed 48 of 64. Kills by want: carry_vigour 29, carry_steer 20, bend 6 (clock and wave kill none of these: no generated mutant touches their single delays except the two killed by others). 16 survivors:
- moving-mean tap delays 1 -> 0 or 2 (window 15 or 17 instead of 16), 7 survivors: the decoders read within their bands.
- divide floors 1/1000 doubled (2): near-equivalent, the floor never binds.
- clamp limits doubled (sc_k 3/2, vc_k 3/4) (2): no situation drives the decoder past the clamp.
- vigour quarter-turn delay 4 -> 5 (1): a real timing error the bands do not see.
- joint6 v and y swapped (1): equivalent mutant, bend uses v·y.
- joint6 reads joint 7's s, v or y (3): every joint gets the same value; the IR thread's ramp (sheet c6e1b76acbd5) covers y, not s and v.

**Compared with the prediction.** Held: survivors are timing in the demodulator and shared-value joints. New: two clamps are never exercised, so the sheet cannot tell if the range guard is right.

**Next.** Survivors went to the IR thread as questions (ramp s_k and v_k too; a decoder case past the clamp; a tighter vigour band or an arrival row for the quarter-turn). Rerun on the next sheet.
