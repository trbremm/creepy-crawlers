## 2026-12-17 00:43 — Prediction: how many streams fit in one volume

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L233 Being at the edge did not keep information: in a quiet/loud world one steady gain beat 12 harmonic and homeostatic gain schemes at 1k-16k points; moving moiré removed the switch dip but each band
  lesson L71 Clashes can pass wrong builds: the fish's killed 9/12 wrong boards; a ring clamped to one value hid a joint on the wrong clock copy, a sign-only interval passed half the steer gain. **Do:** count 
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 2026-12-17 00:33 Amsterdam: "We could create overlapping streams. My dream of
packing harmonics might be something else", then "yes" to running it.

## The question

The harmonics run said one steady gain beats twelve harmonic schemes, and the volume's
memory horizon was about 9 bits at 1k, 4k and 16k points. If that horizon is a property
of the volume's forgetting and not of its input, then feeding it more streams cannot
add capacity: the streams must share one budget. If instead the horizon is per stream,
packing is real and the dream has a mechanism.

So: drive one cloud with K independent bit streams at once and ask what a reader can
recover of each.

- **overlap**: each stream gets its own random input vector over *every* point, so the
  streams are superposed in the same tissue. Loudness is divided by sqrt(K) so the
  total drive variance is the same at every K.
- **segregated**: the points are split into K regions and each stream drives one, so
  the streams share the tissue's wiring but not its input. Same total drive.
- **grown**: the segregated world on a volume grown by its own echo (the `directed`
  rule of chorus-valve), to see whether self-grown wiring packs better than a fixed one.

K = 1, 2, 3, 4, 6. 600 points, gain 1.5, 3 seeds an arm and K, 9,000 ticks, a fresh
stream for the reader. Capacity is the sum of r^2 over delays 1 to 30, per stream, so
one stream alone can score at most 30.

## Predictions

- **P1** Total capacity, summed over the K streams, is roughly flat in K for `overlap`:
  one budget, divided. Confidence: high. This is the claim the 9-bit horizon implies and
  the reason to run it.
- **P2** Per-stream capacity in `overlap` falls about as 1/K. Confidence: high, same
  claim from the other side.
- **P3** `segregated` is *worse* than `overlap` at K = 2, because each stream reaches
  fewer points, and better at K = 6, because superposition is what destroys a stream.
  Confidence: low. If the crossing is real, "keep them apart in space" beats "pack them
  in one state" somewhere between 2 and 6, and that number is the useful one.
- **P4** `grown` does not beat `segregated`. Confidence: medium-high; the growth rule
  has no sense of the input at all, so there is no reason it should arrange for it.
- **P5** Total capacity exceeds one stream's own capacity at K = 1, i.e. the budget is
  not literally one stream's worth. Confidence: medium. If this fails, the volume holds
  exactly one stream's past and nothing else, which would be the strongest form of the
  horizon claim.

What would change my mind: P1 failing upward, total capacity growing with K, means the
streams are not sharing a budget and packing is a real mechanism. That is the outcome
worth hoping for and I do not expect it.

## How to replay

    python -m pandora grow "yes" --body Frankenbolt --test chorus_pack --out chorus-pack
    python -m pandora verify chorus-pack

## Amendment, 00:44, before the full run

A 300-point pilot at 3,000 ticks already contradicts P1 upward: total capacity 10.8 at
K=1, 16.2 at K=2 (8.3 + 7.9) and 24.4 at K=4 (about 6.1 each), with `overlap` ahead of
`segregated` at every K (10.4, 15.2, 21.0). So the horizon is not a budget the streams
divide, and superposition beats separation. P3's crossing may not exist at all.

The owner then asked to go deep, because "the brain thinking at different levels is my
philosopher's stone". So the full run keeps K = 1..6 as planned and a second route adds
**levels**: one volume driven at several rates at once, a bit every 1, 2, 4, 8 and 16
ticks, asking whether a slow level costs less than a fast one and whether carrying a
slow level helps or hurts the fast ones above it. Predictions for that go in their own
entry before it runs.
