## 2026-12-13 21:40 — Fish head pinned by numeric clashes

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L153 Only a parity replay against the hand creature validates a lowering: it caught 2/9 wrong fish plan lines, then showed the whole fish (head via a ribbon kernel) equal to 2e-15. **Do:** match the h
  lesson L60 A clash that the right build and a merging control both pass cannot choose (the fish's decode clash passed with both wants on one carrier). **Do:** run every sheet's clashes on the board AND on it
  lesson L71 Clashes can pass wrong builds: the fish's killed 9/12 wrong boards; a ring clamped to one value hid a joint on the wrong clock copy, a sign-only interval passed half the steer gain. **Do:** count 
  reflex L161 (you changed added line matches ~fram|deadline) What a sense did not cover is unknown: not a knock, not a silence. A forecast window counted as a knock gave 27% wrong commands. Beat plus words on one floor: ignore the ring's for
  reflex L55 (you changed volumes/ladder/twowant2.plan.json) Paraphrase agreement is not correctness: longer definitions raised agreement 15→19/24 as correct agreement fell 15→12; editing only MAX broke 4/4 sums. **Do:** score interpretation
  reflex L56 (you changed volumes/ladder/twowant2.plan.json) A build checked against cases generated from itself passes with two inputs swapped, and equal-input cases never expose a swap (antenna override: same .4751 both ways; .2255 vs .388
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Lookup: L56 (one value per element), L60 (a clash both builds pass cannot choose), L100 (deadlines, not a build's timing) apply.

**What changed** (on top of the compiler thread's PR 357, which lowers the whole head: eye0..eye11 inputs, bearing and steer from a ribbon kernel, max and threshold ops). The changes are in `volumes/ladder/twowant2.sheet.json`:
- bearing is now an arrow port (x is food ahead, y is the side).
- locate: eye3 = .3 gives bearing.y > 0, eye9 gives < 0, and eye0 gives x > 0 with |y| < .05.
- turn: bearing [0, ±.5] gives the matching sign of s, plus a deadline: |s| > .05 by tick 2.
- vigour: all .3 gives 1, all 0 gives .4, one blob gives 1 (the peak, not the mean), a peak of .07 gives 1 and a peak of .03 gives .4 (the sight level lies between .03 and .07; the hand fish uses 1/20).

`volumes/ladder.py`: an arrive row needs an element only on a ring port. Sheet 49d0028097d4; plans re-hashed; held board regenerated (description only).

**Numbers (whole fish, deterministic replay).** Every row passes. locate y ±.103, x .103 with y 0; s ±1.10, first above .05 at tick 0; vigour 1.0 / .4 / 1.0 / 1.0 / .4. Round trip: 8 lowered, 0 gaps, 0 differences. `clash --mutants` was cut off by my 15-minute limit after 30 mutants: 24 killed, 6 survived. The doubled sight threshold, which survived before, is now killed by the faint-food cases. The survivors are the steer delay 1→0 and 1→2 and the moving-mean tap delays (sp_a1, sq_a1) 1→0 and 1→2. These are one-tick timing changes that the sheet chooses not to pin.
