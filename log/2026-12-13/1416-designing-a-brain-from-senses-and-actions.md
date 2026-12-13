## 2026-12-13 14:16 — Designing a brain from senses and actions: prediction

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L70 Doubting the teacher whenever the body moves made the toddler's sense worse than never doubting, even in a seed that never fell; its own surprise helped most. **Do:** doubt what is wrong (surprise
  lesson L55 Paraphrase agreement is not correctness: longer definitions raised agreement 15→19/24 as correct agreement fell 15→12; editing only MAX broke 4/4 sums. **Do:** score interpretation apart from exec
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner (13:13 UTC): `RESEARCH: how our latest findings on information propagation and fundamental of cognition can be applied to the compiler with the goal of autonomous design of a brain given the set of inputs (senses) and capabilities (actions)`. Thread "Design brains automatically from senses and actions" (claude:e7zbqv). Research only: the compiler (thread "Direct the volume compiler") and the ladder formats (thread "Direct the IR improvements") are owned elsewhere; this work reads them and proposes, it does not change them.

**Roles.** Manager, coordinator and treasurer judgments are made by one agent in sequence (no sub-agents; disclosed as RESEARCH_MANAGER.md allows). Treasurer's allocation: one cheap demonstration that could change the recommendation (about an hour), no training runs; stop after the fish comparison.

**Uncertainty worth resolving.** Can today's lessons be written as rules a program applies, with no hand choices, and do they land on the design people built by hand? Rival: the hand fish design encodes choices no rule in LESSONS.md can derive (the rules are too vague to execute), so an automatic designer would need a person at every layer.

**Design.** A prototype `autobrain/design.py` reads a *body card* (senses, actions, needs, body facts; no want lines, no part names) and writes, by named rules only:
1. layer 2: a wants sheet (want lines from need + sense + action shapes; clash rows from templates per function and the body's left/right mirror);
2. layer 3: a capability plan for the hand-judged fish sheet `volumes/ladder/twowant2.sheet.json` (part choice by the door's own conditions, range adapters L03/L61, the hormones-vs-nerves sharing rule L97, multiply L98, choose L50/L72, lag budget L08/L100, efference L101).
Checks: `python -m volumes.ladder check` on both; the generated plan lowered with the compiler's own `volumes.lower.lower_twowant` and every fish clash rerun with `volumes.clash` (+ mutants if cheap). Compared line by line with the hand sheet and the two hand plans.

**Predictions.**
- P1: the sheet generator recovers all 8 hand want lines (same function, same sense->act wiring up to port names) from the body card. Would change my mind: it needs a hand rule for one of them (likely the per-joint mix or vigour).
- P2: the plan generator picks **two cords**, not the shared cord, because 12 readers is many (L97: merge only slow wants with few readers); it inserts gain 1/2 in and 2 out from the relay's schooled |x| <= 1 against the ports' 1.5 (L61), matching the hand two-cords plan.
- P3: the lowered generated plan passes the same 5 runnable clashes as the hand plans; the 3 head lines stay not runnable (prose situations), as today.
- P4: part choice by door conditions picks a different checkpoint than the hand plan for at least one line (the hand plans copied `water/twowant.py`'s choices); if so, the clash result says whether that matters.
- Lessons fired/used: L03, L08, L50, L61, L72, L80, L97, L98, L100, L101, L102 (the rules), L43 and L56 (check by lowering and replay, not by reading).
