## 2026-12-13 16:32 — Between worlds: superposition, localisation and scrambling in the 16 reversible rings

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L102 A volume can recall in context like a transformer (a strip carries the past one slice per tick; a content-weighted mean reads it), but only while its links are wider than the gaps between points:
  lesson L141 In the XOR exchange universe, losing history is arithmetic: a ring of N keeps 2^(N-2^v) states for ever (N = odd*2^v); only rings of 4, 8, 16 forget everything, and 768/843 three-contact worlds l
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Results for [16:30](1630-prediction-for-probing-the-patterns-between.md) (owner RESEARCH 16:30). Manager, coordinator and treasurer were one agent, sequentially; effort about 35 minutes wall, under 10 s of compute in total. Everything exhaustive over all worlds; no seeds.

Replay: `python volumes/between_worlds_probe.py --sizes 4 5 6 7 8 9 --depth 64 --cycles --json volumes/results/between_worlds_probe.json` (2 s; [table](../../volumes/results/between_worlds_probe.txt)) and `python volumes/between_worlds_cone.py` (2 s; [reach](../../volumes/results/between_worlds_cone.txt)).

### 1. Three classes, set by the rule's algebra (prediction 1 half right)

Number of different one-bit difference patterns across all worlds (max over depth 0-64), rings 5 → 9:

| class | rules | ring 5, 6, 7, 8, 9 | grows with ring size | world periods (ring 9, lcm) |
|---|---|---|---|---|
| superposition | the 8 affine rules (0, 1, a, b, ¬a, ¬b, XOR, XNOR) | 1, 1, 1, 1, 1 | not at all | 2 to 315 |
| localised | AND, a∧¬b, ¬a∧b (one 1 in the truth table, quiet vacuum f(0,0)=0) | AND 7, 8, 11, 14, 17 | about linearly (≈ 2N) | AND 192, ¬a∧b 32, a∧¬b 13,122 |
| scrambling | OR, NAND, NOR, a∨¬b, ¬a∨b | OR 15, 28, 56, 105, 206 | doubles per cell (≈ 0.4 · 2^N) | OR 3.5·10^48, NOR 1.7·10^14 |

I predicted the affine class exactly but lumped the rest into "AND-like" and "OR-like" by name. The split is by algebra: the three localised rules are the single-term products with a quiet vacuum; every scrambling rule is an affine rule plus one of them (OR = a ⊕ b ⊕ AND), or NOR, whose vacuum is not quiet. Linear spreading plus a nonlinear meeting makes chaos; a nonlinear meeting alone does not.

### 2. How far a difference travels (ring 16, all 65,536 worlds, mean over worlds)

- **Affine (XOR):** at the speed of light, 1 cell per step, then the difference refocuses onto the single starting bit at t = 32 (ring 16): a perfect echo.
- **Localised (AND, a∧¬b):** mean reach stays below 1 cell for 64 steps (AND 0.5-0.9, falling to 0.08 at t = 63). A lone 1 under AND blinks in place with period 2, two neighbours make a period-4 pair, a∧¬b blinks with period 3: excitations do not move, so a change stays where it was made. Worst case over worlds still spreads (dense worlds carry it), so this is typical-world localisation, not a hard wall.
- **Scrambling (OR, NAND):** reach grows at about 0.4-0.5 cells per step (OR: 2.0 at t = 4, 3.4 at t = 8, 5.9 at t = 16), slower than light, and saturates at 7.5 of a possible 8. In quantum chaos this slower front is called the butterfly velocity.
- **¬a∧b** is chiral: it sends a wave one way (leaving a Pascal-like trail), reaches about 2.8 cells and refocuses at t = 32 like the affine rules.

### 3. The AND realignment is a recurrence (prediction 2 held, 127 of 128)

On ring 7 under AND, 127 of 128 worlds are back at their start at t = 16 (periods 1, 2, 4, 8, 16); the all-ones world has period 3 and differs only in the previous row. So the "worlds falling back into step" is almost every world returning, because isolated excitations are small clocks with power-of-two periods.

### 4. Not done
Conserved quantities (prediction 4) and full cycle tables beyond the JSON were not analysed. Localisation is shown on one ring size for the reach measure.

### Reading

Three ways for worlds to relate: in an affine universe every pair of worlds differs by a world (superposition), and differences travel at light speed and echo. In a localised universe each world keeps a difference where it was made, as a little clock: memory without movement. In a scrambling universe differences spread at a slower front until every world tells its own story, and periods become astronomically long. For the creatures this is the old split between a relay (carries a distinction intact), a memory ring (keeps it in place) and a mixer (spends it); the localised rules are a memory medium that needs no gate.

Decision (manager): consolidate and stop here, as the 16-rule map is complete and the realignment explained. Next open question: does localisation need the quiet vacuum? (One more probe: AND in worlds with a dense background.)
