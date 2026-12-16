## 2026-12-16 22:02 — Hive 3.0: a menu from the hive, the choice from the life

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L208 A walking toddler bypassed its intended brain. **Do:** swap the hive choice, cut communication in the developed genome and disconnect the field. Check delivered motor forces and pose before credi
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 21:58: "try to apply all the recent learnings of the project to come up with a break through for a hive 3.0".

**The learnings combined.**
- L223 (choosing law): the hive's judge cannot separate finalists closer than its noise, so a single pick throws away what search found.
- Memory individuality (choosing/README): each life has its own best recipe. The own-life judge was nearly perfect (0.001–0.010 mm/s²); judges from other lives were not.
- L225: breed designers on reliable fitness.
- The foundational rule (AGENTS.md): the live volume owns choice and learning; the hive contributes only through a validated genome.
- L110 (growing brains): growth, then pruning, then sleep toward its own past keeps skills.
- L218 (plastic seams latch a contrast with neighbours) and L72 (choice needs a ring-wide mean): mechanisms a tissue could use to keep one of several alternatives.

**Hive 3.0 in one sentence.** The hive stops choosing. It hands down a short menu (its finalists, the ones it cannot tell apart) as alternatives in the genome. The creature grows them all, lives, and keeps the one that best predicts its own life. Choice moves from the offline judge into the body, as the foundational rule asks, and the hive does what it is good at: finding.

**Test (memory, the task where the gap is individuality).** Data: the 3 fine lives (11, 29, 47) × 20 recipes. Recall outputs come from `neighbour-responses.npz` and targets are rebuilt with Mendel (`episode`); the stored table replays exactly (max diff 0.0). Each life's 15 eligible samples are split in time:
- The creature's **own judge** is recall of its own first 8 samples (queries 0–15) with full and oldest-missing cues. It uses only what it sensed; there are no labels.
- The **exam** is the second half of the same life (queries 16–29) with the five exam masks (one position missing).
- The **hive judge** (Hive 2.0) is the published one: another whole life, full and oldest-missing cues.
- The 6 (design life, own life) orders are run over the whole 20-recipe menu and over the 384 frozen recursive sets (13 candidates each).

Arms: hive pick (H2); hive top-m menu with own choice (H3, m = 2, 3, 5); own choice over everything (m = 20 or the whole set); random menu of m with own choice; hive menu with a random pick inside it.

Predictions:
1. Own choice over everything has a small regret (< 0.3 mm/s² on the whole menu).
2. H3 with m = 3 removes at least 2/3 of H2's regret in both the whole-menu and recursive-set tests.
3. The hive's ranking matters: the hive top-3 menu beats a random 3-menu (both with own choice).
4. The creature's choice matters: a random pick inside the hive's top 3 does no better than H2.
Would change my mind: H3(3) removes less than 1/3 of H2's regret. That would mean the first half of a life does not predict its second half, and individuality is not stable within a life.

Scaffold named: the "keep the lowest own error" step is an argmin in the script. In Hive 3.0 it belongs to the tissue (a chooser ring, L72, or plastic seams, L218). That is the next supplier to build. Motion is not tested here: its gap is noise (fixed by L225 and re-judging). [Correction 22:42: an earlier remark here that motion tables no longer replay was wrong; it compared against the wrong archive.]
