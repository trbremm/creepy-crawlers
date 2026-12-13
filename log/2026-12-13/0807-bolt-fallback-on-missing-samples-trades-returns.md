## 2026-12-13 08:07 — BOLT fallback on missing samples trades returns for false retreats

Parent reproduced 33 gains and 48 losses against stock. All fast vs full changes were one world 368375 with +3.211 to -1.832 mm on canonical and its missing-second copy, reversed for biphasic interference. Missing first on canonical scored 0/30 and missing second on delayed 1/30. The timing advantage was fragile and missingness had acted as a label proxy.

Challenge. Twelve fresh hungry starts across three seeds and two floors. Each saw the same four synthetic repeats with each of three masks at both loss locations and one shared complete control. Test matched acceleration shapes [1, ±.25, .1] and [1, 0, ±.25, .1]. Negative rebounds are genuine, positives interference. The exact same masks remove first, second, or both samples after the second peak regardless of hidden label. This is a fixed factorial stress test. Movement in the live simulated arena changes subsequent sensing.

The simulated transport closes one slot per local 20 ms clock tick. The voter receives a null on timeout. A voter-only mask lets Pilot keep its acceleration and pose. For a local drop the entire packet is withheld and an adapter advances the tick using the last received pose, acceleration, meal and work. No new odometry capture on a dropped tick. The remaining pilot uses ideal pose, velocity, yaw and yaw rate on received samples. The brake uses the previous two arrived whole-mm positions and whole-degree heading only, captured every 100 ms and delivered one tick later. This clock, loss detection and replacement policy are assumptions. No actual host trigger has been demonstrated.

Stock uses the original pilot. Held keeps its onset, adds five-tick goal locks and synchronizes repeat steering at +160 ms. Complete requires both samples and a signed hit. Available accepts any received hit. Fallback additionally admits the raw onset if any slot is missing and there was no hit. It does this even when a surviving sample points positive. All three release into native memory at +40 ms. A confirmed repeat with at least 8 mm signed progress commands a five-tick brake at +60 ms, leaving steering restart synchronized. First wheel difference between available and fallback occurred at +40 ms on all 120 changed branches per layer as pulse delivery clears the old goal, before the extra brake.

The two loss locations gave the same sign counts. Per layer, 144 incomplete histories on twelve shared starts, 72 genuine and 72 interference. Strict success is projection 80 ticks after the second peak on the requested side of zero. Margin success requires more than 5 mm on that side. Gains and losses compare the same histories. Counts do not assume event rates.

| Arm | Genuine returns | False retreats | Brake commands on interference | Gains / losses vs stock | Gains / losses vs stock at 5 mm |
|---|---:|---:|---:|---:|---:|
| Stock |54|54|0|0 / 0|0 / 0|
| Held |54|54|0|0 / 0|6 / 6|
| Complete |0|0|0|54 / 54|60 / 54|
| Available |20|0|0|56 / 36|60 / 36|
| Fallback |60|60|48|6 / 6|0 / 6|

Available's 56 gains and 36 losses involve ten and nine distinct starts. Fallback's six gains and six losses over stock each involve one. Available issued 16 brakes, fallback 96. In the complete controls per shape, all experimental rules returned on 10/12 true and approached on 12/12 interference, versus stock 9/12 and 3/12.

Fallback vs available by class per loss location, 36 branches each. Gains and losses respectively.

| Class | Strict | At 5 mm |
|---|---:|---:|
| Canonical |20 / 0|18 / 0|
| Positive |0 / 30|0 / 33|
| Delayed |20 / 0|18 / 0|
| Delayed positive |0 / 30|0 / 33|

For each true class available rescued ten over complete with zero strict losses. When the decisive sample is missing, 48 true and interference pairs per layer have identical surviving voter sequences and identical final projection within each policy. Full local loss also gives identical held input acceleration and pose across those paired labels. Voter-only Pilot still sees the dropped values outside the voter. Layer differences are real. Whole-packet loss changed 122/144 available endpoint values numerically, with no strict sign changes in this small set.

Verdict. Reject blanket fallback. It gained 40 true returns but lost 60 approaches versus available on ten distinct starts each. At 5 mm the trade is 36 vs 66. Accepting any surviving signed hit is the useful part here, with 52/72 genuine returns still missing. A residual question concerns late arrival versus absence. If a sequence-numbered local packet arrives one tick late, can retaining its original sampling time through the +40 ms deadline rescue a real first rebound without mistaking a later sample for it? Compare a one-slot reorder buffer with current timeout, preserving causal locks and identical interference histories. No classifier can resolve a permanently missing discriminating sample in the matched pairs.

Reproduce with node volumes/bolt_pascal/unknown.cjs NEW.json and node volumes/bolt_pascal/check_unknown.cjs on preserved results/unknown.json. Checks cover arrival replacement, pulse and brake timing, synchronized holds, signed endpoints, margins, matching packet histories and paired counts. Local simulation only.
