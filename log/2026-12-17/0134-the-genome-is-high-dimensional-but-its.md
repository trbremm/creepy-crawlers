## 2026-12-17 01:34 — The genome is high dimensional but its influences cross

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L140 (you changed genome/dims.json) A checker and a builder judge form, not meaning: a trained door's "every 100 ticks" became a 10-tick genome that CUE and the grower passed (7-9 of 50); six animals bent into the bo
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Predictions: `log/2026-12-17/0131-prediction-how-many-dimensions-does-the-genome.md`.
Code: `genome/dims.py` (reuses `genome/check.py`'s flipper; nothing trained, nothing random).
Full matrix: `genome/dims.json`.

## What was run

```
python genome/dims.py --json genome/dims.json
python genome/dims.py --word approach        # the leaves one word moves
```

Every readable body-card word is flipped alone on every card that has it, and the leaves of
the grown sheet that changed are recorded. 38 words move something; 4 animals (fish, hopper,
libbug, pillbug).

## The numbers

| scope | words | rank | distinct change sets | leaves reached | unreachable | private | shared | crossing pairs | nested pairs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fish | 22 | 21 | 21 | 325 | 183 | 136 | 189 | 19 | 10 |
| hopper | 22 | 21 | 21 | 401 | 0 | 92 | 309 | 38 | 40 |
| libbug | 17 | 16 | 16 | 237 | 0 | 96 | 141 | 19 | 18 |
| pillbug | 26 | 25 | 26 | 695 | 0 | 237 | 458 | 69 | 28 |
| **all** | **38** | **37** | **38** | **1658** | **189** | **561** | **1097** | **134** | **25** |

- 37 independent directions over GF(2) from 38 words, and 38 distinct change sets: **the
  language is at very nearly full rank.** Every word moves the sheet its own way.
- A reached leaf is moved by **2.84 words** on average. Only 34% of reached leaves are private
  to one word.
- Of the 703 word pairs, 544 touch nothing in common. Of the 159 that do overlap, **134 cross
  (84%) and only 25 nest (16%)**, and none are equal.
- 378 leaves exist only in a flipped sheet: a word that grows a whole want line (`gaits`,
  `economy`, `patience_ticks`).
- The fish cannot move 183 leaves of its own sheet. The other three animals: 0.

The widest words are not containers either:

| leaves moved | word | contains | crosses | disjoint from |
| --- | --- | --- | --- | --- |
| 988 | `actions.*.at` | 8 | 22 | 7 |
| 850 | `needs[].approach` | 2 | 24 | 11 |
| 693 | `needs[].sensed_by` | 0 | 22 | 15 |
| 638 | `senses.*.layout` | 1 | 24 | 12 |
| 362 | `body.gaits` | 4 | 16 | 17 |

Only two words touch nothing any other word touches: `numbers.steer_gain` and
`numbers.wave_amp`, the fish's hand gains.

## Against the predictions

| # | Predicted | Found |
| --- | --- | --- |
| 1 | effective rank 18-26 of 41 | **wrong**: 37 of 38. Nearly full rank. |
| 2 | at least three exactly collinear pairs | **wrong**: zero. 38 words, 38 distinct change sets. |
| 3 | over 70% of moved leaves private | **wrong, and backwards**: 34% private, 66% shared, 2.84 words a leaf. |
| 4 | the eight kinds do not line up with the directions | **held**: `body.gaits` and `actions.*.at` reach across the whole sheet while port words stay local, and the kinds predict neither width nor overlap. |
| 5 | `patience_ticks` is a private axis of its own | **held**: it grows a line nothing else grows. |

Three of five wrong, and wrong in a way that changes the design question. I expected a short
language saying the same few things many times. It is the opposite: a language of 38 almost
independent levers whose *effects* pile up on the same leaves.

## What it means for "expanding the genome"

The owner's words were "consider expanding the genome to be 2D", "we could align influences",
"explore its dimensionality in general".

The genome does not need more dimensions. It has 37 and uses 38 words to get them. What it
lacks is **alignment**: when two words do touch the same leaf, they almost always *cross*
(84%) rather than nest. Crossing means no one can say which word owns that leaf, so a
designer cannot compose two words without reading the whole sheet to see what the other did.
Nesting would mean a coarse word setting a region and a fine word refining inside it - exactly
the hierarchy that, in the volume, was worth 1.6 of the 3.6-point lift tonight
(`chorus-levels/README.md`: the scramble control keeps per-level statistics and loses the
alignment).

So the extension is not a second axis of *words*. It is a second axis of *scope*: every word
should name the region of the sheet it owns, and a word's region must be inside its parent's
or disjoint from every other. That is testable with the number above: a 2D genome is one where
the crossing count goes to zero and the nested count carries the overlap.

A cheaper intermediate reading of "2D", worth trying first: today a word states one value per
slot (`patience_ticks: 30` says how long, never how slow, which is why tonight it had to fold
into two ring pitches). A **2D word** would state a value *over an axis* - over body position,
over level, over time. That adds no rank; it moves the fold out of the designer and into the
card, where it can be said back.

## Next

1. Give each word an `owns` field in the registry naming the sheet region it may write, and
   let `dims.py` fail when a word writes outside it. Measured target: crossing 134 -> 0.
2. Check whether the 183 leaves the fish cannot reach are hand numbers the card never admitted
   (likely the ladder's) - the real `cannot_say`, measured.
3. The one rank deficiency: 38 change sets, rank 37, so one word is the XOR of others. Find it.

## Addendum, 01:40: why the influences cross

Option A's diagnostic, run before building anything: for each crossing pair, is the shared
part inside one coarse region of the sheet (a shared slot) or spread across several (two jobs)?

**Of the 134 crossing pairs, 48 overlap inside one region and 86 across several.** The words in
the most across-region crossings:

| crossings | regions written | word |
| --- | --- | --- |
| 21 | 101 | `actions.*.at` |
| 16 | 28 | `body.locomotion` |
| 13 | 27 | `needs[].approach` |
| 13 | 20 | `needs[].sensed_by` |
| 12 | 37 | `body.gaits` |
| 12 | 16 | `senses.*.layout` |
| 9 | 53 | `tick_ms` |

Sorting every word by its registered **type** finds the law:

| type | words | median leaves moved |
| --- | --- | --- |
| `sense` (a name pointing at a port) | 2 | 693 |
| `list of names` | 1 | 362 |
| `one of undulate \| walk` | 1 | 269 |
| `bool` | 4 | 140 |
| `one of ring \| pair \| dip \| arrow` | 2 | 111 |
| `prose` | 8 | 29 (max **988**) |
| `int >= 1` | 4 | 36 |
| `number > 0` | 7 | 27 |
| `number` | 3 | 3 |

**Width follows the kind of distinction, not the kind of word.** A word that *names* something -
a port, a gait, an enum case, a place written as prose - selects which code path the designer
runs, so it writes everywhere that path writes. A word that gives a *quantity* lands in one
slot. Numbers have a median of 3 to 27 leaves; pointers and enums 111 to 693; and the single
widest word in the language, at 988 leaves, is `actions.*.at`, one of the two words SPEC.md
rule 4 already calls out for being branched on as prose. The other, `senses.*.layout`, is
fourth widest at 638.

This changes what option A can promise. Declaring an `owns` region cannot fix a pointer: a
pointer's region *is* the union of every path it can select, so it will keep crossing whatever
is written down. What a pointer needs is to be a **reference with a declared target**, so the
branch lives in the language and not in `design.py`. Regions would discipline the 48
same-region crossings (shared slots, honest bookkeeping); the 86 across-region crossings are
the pointers, and they need the other fix.

So the ranking for the next step is now:

1. **A 2D word** (a value over an axis) - a behavioural prediction that can fail, and it closes
   `patience_ticks`' say-back hole.
2. **References with declared targets** for the seven pointer and enum words above - this is
   what "align influences" actually requires, and rule 4 already wants it for two of them.
3. **`owns` regions** - worth having, but it now only addresses 48 of 134 crossings, and it is
   bookkeeping with no prediction attached.
