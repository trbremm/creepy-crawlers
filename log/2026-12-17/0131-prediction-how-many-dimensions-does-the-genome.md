## 2026-12-17 01:31 — Prediction: how many dimensions does the genome actually have

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L71 Clashes can pass wrong builds: the fish's killed 9/12 wrong boards; a ring clamped to one value hid a joint on the wrong clock copy, a sign-only interval passed half the steer gain. **Do:** count 
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner, 00:28-00:31 Amsterdam: "Consider expanding the genome to be 2D", "We could align
influences", "Explore its dimensionality in general. I said 2D just to invite the extension".

## The question, made measurable

A genome card is a tree of words; the registry is a flat list of 41 readable words. Calling it
"1D" or "2D" is a metaphor until we ask what a dimension *is* here. The honest definition:

> **A dimension of the genome is an independent direction in which a word can move the grown
> sheet.** Two words that move the same set of sheet leaves, together, are one dimension said
> twice. A sheet leaf that no word can move is outside the language.

That is measurable with machinery already in `genome/check.py`: C4 already flips every word
alone on every card that has it (343 flips over 41 words). Instead of asking only *whether*
the sheet changed, record *which leaves* changed. That gives a 0/1 matrix, words x sheet
leaves, per animal. Then:

- **rank** of the matrix = how many independent directions the language really has;
- **collinear words** = words with the same change set: one dimension with two names;
- **private leaves** (moved by exactly one word) vs **shared leaves** (moved by several) =
  where influences already overlap. The owner's "align influences" is exactly the question of
  whether the shared leaves are shared on purpose;
- **unreachable leaves** = the sheet the genome cannot speak about at all. That is the real
  `cannot_say`, measured instead of listed by hand.

## Predictions, before running

1. **Effective rank is well below 41.** Guess 18 to 26 over all cards together. Reason: 16
   words are stated straight back by the sheet (C4's say-back count), so those are at least 16
   private axes; the rest are gains and plan words that I expect to collapse.
2. **At least three pairs of words are exactly collinear.** Best guesses: a port's `code` and
   `size` on a card where the size follows from the code; `segments` and `legs_per_segment` on
   the pillbug.
3. **Most leaves are private, not shared.** I expect over 70% of moved leaves to be moved by
   exactly one word, i.e. the genome today is a pile of private levers, *not* a set of aligned
   influences. If so, the owner's 2D/alignment idea is a real extension, not a relabelling.
4. **The eight kinds do not line up with the independent directions.** A `body` word will move
   leaves all over the sheet while a `port` word stays inside its own port. So the registry's
   kinds are a librarian's axes, not the language's own.
5. **`patience_ticks`, added tonight, is a private axis of its own** (it grows a whole want
   line), so adding a word did add a dimension rather than split an existing one.

What would change my mind: if the rank comes out near 41 with almost no collinearity and few
shared leaves, the genome is already as high-dimensional as its word count and "expanding it"
means only adding words, not adding axes.

## Build

`genome/dims.py`, reading the registry and reusing `check.flips`-style flipping, no training,
nothing random. Three seeds do not apply: the designer is deterministic.
