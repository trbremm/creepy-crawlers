## 2026-12-17 21:13 — Can HighLife infer which sensors can trade places

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L124 Memory read by a mean cannot change its mind: after two cues swapped, attention over the day recalled the new place 0.00-0.01; fading enough to fix it forgot one-off lessons (.82-.96). Reading th
  reflex L50 (you changed added line matches ~select|chooser|policy) A chooser only pays if cases need incompatible actions: per-start best choices gave the third palm lift no more than the best fixed clock (8/12); BOLT's brake forecast matched alwa
  reflex L208 (you changed pandora/ship.py) A walking toddler bypassed its intended brain. **Do:** swap the hive choice, cut communication in the developed genome and disconnect the field. Check delivered motor forces and po
  reflex L233 (you changed added line matches ~criticalit|lyapunov|harmonic|level|horizon|timescale) [4 slices] 26 vs 17. **Do:** [pulses] halve fast, check leak at 32. Leads: [swap] helps fast, hurts pulse 6/6. [Return] try .5 too. [Tempo] refit. [Irregular] vary spacing.
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Prediction before fitting the swap school. The Playground thread's split
20261217 already showed 57, 56 and 53 errors. I inspected the split and saw
two missing classes (empty board and a lone centre). Treat it as development.
Lookup L204 warns that indexing can hide a lost distinction. Oppenheimer
found the supplied count in 2331-hive-ca. Reuse 2110's growth, raw signals
and reader. Test each sensor pair on seen labels alone. Close under swaps
only when at least 16 paired observations agree and none disagree.
I expect to infer the eight interchangeable neighbours without naming the
centre, and predict fewer mistakes on all three seeds on five fresh splits
20261218 through 20261222. One counterexample rejects an exact rule.
Keep inferred labels separate from cases no swap reaches. No change to
the runtime. A colony that still misses patterns stays a comparison.

Results. Reuse 9bb78998. Run python -m playground.highlife.swaps then
python -m playground.highlife.check --swaps. Inspect swaps.json and
swap-evidence.json. All six splits recovered exactly 28 swaps among the
eight outer sensors, none with the centre. No false inferred labels.
On five fresh splits the three fits per split missed 835 of 1920 decisions
without inferred labels and 1 of 1920 with them. These decisions share
patterns across splits and seeds. Each test split had 128 withheld labels
and 384 seen. The inferred labels covered 638 of 640 held-out examples
across five splits. Thus only six decisions (two patterns times three
seeds) were outside that coverage. The one miss was the empty board,
seed 47, split 20261218. Most of the gain comes from the school's supplied
idea to try swapping sensors. This is a lead about training on this task.

The board uses seed 11, selected after inspecting development split
20261217. Inferred labels added 126 patterns. The empty board and lone
centre were never labelled for this fit. Both predictions correct.
Fresh Node processes agreed, 512/512 exact, 200 synchronous generations
exact on the same RNG 999 torus. Cutting between groups cost 170 patches,
cutting all links cost 173. No rule, swap search, teacher or answer table
in the playing brain. This frozen model learns offline only. A useful next
control is an anisotropic rule where a rare position breaks a plausible
symmetry. Reject swaps that erase it.
